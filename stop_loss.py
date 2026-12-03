"""
Trailing stop round:  python stop_loss.py --skip-download

Adds a Minervini-style 8% trailing stop to the full system (config.STOP). The stop sits 8%
below the highest close since entry, so it is both the initial loss limit and a trailing exit.
A 7% version runs as a sensitivity check, and the stop is also added to the previous round's
rules (40-week market filter + stock filters, no index throttle), which did better last time.

Verdict set: S&P 600 small caps, 2000-2009, which no earlier round has used.
Results go to results/stop_loss/.
"""
from __future__ import annotations

import argparse
import time

import numpy as np
import pandas as pd

import portfolio as pf
from config import (STRATEGY, FULL_SYSTEM, LONG_DATA_START, STOP, STOP_SETS, STOP_VERDICT_SET,
                    STOP_PASS_RULE)
from data import ROOT, download, load, sectors, sp500_tickers, sp400_tickers, sp600_tickers, tbill_rate
from full_system import exposure, metrics_plus, fmt
from selection import LONG, attach_filters

OUT = ROOT / "results" / "stop_loss"
PRIMARY = "Full system + 8% trailing stop (primary)"
EW = "Equal-weight buy & hold (same stocks)"

VARIANTS = {
    PRIMARY: dict(filters=FULL_SYSTEM["filters"], risk=True, regime=False, stop=STOP["primary"]),
    "Full system + 7% trailing stop": dict(filters=FULL_SYSTEM["filters"], risk=True, regime=False,
                                           stop=STOP["sensitivity"]),
    "Full system, no stop (last round)": dict(filters=FULL_SYSTEM["filters"], risk=True, regime=False, stop=None),
    "Previous round + 8% trailing stop": dict(filters=FULL_SYSTEM["filters"], risk=False, regime=True,
                                              stop=STOP["primary"]),
}
SLUG = dict(zip(VARIANTS, ["stop8", "stop7", "nostop", "previous_stop8"]))


def run_set(key, uni, start, end, spy):
    stats, curves = {}, {}
    for name, v in VARIANTS.items():
        params = dict(STRATEGY, filters=v["filters"], regime=v["regime"])
        cal, names, O, C, C_raw, T, last = pf.build_panel(uni, params, start, end)
        rf = tbill_rate(cal, LONG).values
        r = pf.simulate(cal, names, O, C, T, last, "US", rf=rf,
                        expo=exposure(spy, cal) if v["risk"] else None,
                        cap=FULL_SYSTEM["position_cap"] if v["risk"] else None,
                        stop=v["stop"])
        m = metrics_plus(r, cal)
        tr = r["trades"]
        m["share_exits_by_stop"] = (tr.reason == "trailing stop").mean() if len(tr) else np.nan
        m["avg_trade_return"] = tr.return_pct.mean() / 100 if len(tr) else np.nan
        stats[name] = m
        curves[name] = pd.Series(r["equity"], index=cal)
        tr.to_csv(OUT / key / f"trades_{SLUG[name]}.csv", index=False)
        print(f"  {key:<11} {name:<42} CAGR {m['cagr']:6.1%}  Sharpe {m['sharpe']:.2f}  "
              f"MaxDD {m['max_drawdown']:6.1%}  stops {m['share_exits_by_stop']:.0%}")
    ew = pf.equal_weight_buy_hold(C, C_raw)
    stats[EW] = metrics_plus({"equity": ew}, cal)
    curves[EW] = pd.Series(ew, index=cal)
    s = pf.benchmark_curve("SPY", cal, LONG)
    if s is not None:
        stats["SPY"] = metrics_plus({"equity": s.values}, s.index)
        curves["SPY"] = s
    tbl = pd.DataFrame(stats)
    tbl.to_csv(OUT / key / "results.csv")
    pf.plot({k: curves[k] for k in [PRIMARY, "Full system, no stop (last round)", EW, "SPY"] if k in curves},
            OUT / key / "equity.png", f"{key}: full system with 8% trailing stop")
    return tbl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-download", action="store_true")
    args = ap.parse_args()
    t0 = time.time()
    lists = {"sp500": sp500_tickers(), "sp400": sp400_tickers(), "sp600": sp600_tickers()}
    if not args.skip_download:
        download(sorted(set().union(*lists.values()) | {"SPY", "^IRX"}), start=LONG_DATA_START, folder=LONG)
    spy = load("SPY", LONG)
    if spy is None:
        raise SystemExit("SPY prices missing in data/prices_long - run without --skip-download.")

    unis = {}
    for u in sorted({u for u, _, _ in STOP_SETS.values()}):
        print(f"Preparing {u} ({len(lists[u])} tickers)...")
        unis[u] = pf.load_universe(lists[u], LONG)
        attach_filters(unis[u], spy, sectors(u))

    tables = {}
    for key, (u, start, end) in STOP_SETS.items():
        (OUT / key).mkdir(parents=True, exist_ok=True)
        print(f"\n=== {key} ===")
        tables[key] = run_set(key, unis[u], start, end, spy)

    rows = ["total_return", "cagr", "volatility", "sharpe", "max_drawdown", "avg_share_invested", "trades",
            "win_rate", "avg_trade_return", "share_exits_by_stop", "share_trades_le_10d"]
    md = ["# Trailing stop round", "", f"- Stop: {STOP}", f"- Pass rule: {STOP_PASS_RULE}", ""]
    for key, tbl in tables.items():
        md += [f"## {key}{' (verdict set)' if key == STOP_VERDICT_SET else ''}", "",
               "| | " + " | ".join(tbl.columns) + " |", "|---|" + "---|" * len(tbl.columns)]
        for k in rows:
            if k in tbl.index:
                md.append(f"| {k} | " + " | ".join(fmt(v, k) for v in tbl.loc[k]) + " |")
        p, b = tbl[PRIMARY], tbl[EW]
        md += ["", f"- Sharpe above equal-weight buy & hold: **{p['sharpe'] > b['sharpe']}**",
               f"- Max drawdown smaller than equal-weight buy & hold: **{p['max_drawdown'] > b['max_drawdown']}**", ""]
    v = tables[STOP_VERDICT_SET]
    passed = v.loc["sharpe", PRIMARY] > v.loc["sharpe", EW] and v.loc["max_drawdown", PRIMARY] > v.loc["max_drawdown", EW]
    md += [f"## Verdict ({STOP_VERDICT_SET}): {'PASS' if passed else 'FAIL'}", ""]
    (OUT / "SUMMARY.md").write_text("\n".join(md))
    print(f"\nVerdict: {'PASS' if passed else 'FAIL'}  ({(time.time() - t0) / 60:.1f} min)")
    print(f"Results in {OUT}/")


if __name__ == "__main__":
    main()
