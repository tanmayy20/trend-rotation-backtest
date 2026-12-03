"""
21-day EMA trail + scale-out round:  python trim_trail.py --skip-download

Same tight-base breakout entry as vcp.py. Exit in two stages (config.EXIT_TRAIL, set before running):
  Stage 1  until the best close is 10% above entry: 8% trailing stop or close below the 50-day SMA
  Stage 2  after that: exit on the first close below the 10-day EMA
A version that switches at +8% runs as a sensitivity check, and last round's exit is shown
for comparison. Results go to results/trim_trail/.
"""
from __future__ import annotations

import argparse
import time

import numpy as np
import pandas as pd

import portfolio as pf
from config import EXIT_TRAIL, TRIM_TRAIL, FULL_SYSTEM, LONG_DATA_START, STOP_SETS, VCP, VCP_PASS_RULE
from data import ROOT, download, load, sectors, sp500_tickers, sp400_tickers, sp600_tickers, tbill_rate
from full_system import exposure, metrics_plus, fmt
from selection import LONG, attach_filters
from vcp import attach_vcp, vcp_signals

OUT = ROOT / "results" / "trim_trail"
PRIMARY = "21-day EMA trail + sell 1/3 every +15% (primary)"
EW = "Equal-weight buy & hold (same stocks)"
BASE = dict(tight=True, risk=False, regime=True)
VARIANTS = {
    PRIMARY: dict(BASE, **TRIM_TRAIL),
    "21-day EMA trail, no selling": dict(BASE, trail_after=TRIM_TRAIL["trail_after"], trail_ema=21),
    "Your index rules, 21-day EMA trail + sell 1/3": dict(BASE, risk=True, regime=False, **TRIM_TRAIL),
    "10-day EMA trail (last round)": dict(BASE, trail_after=EXIT_TRAIL["primary"], trail_ema=10),
}
SLUG = dict(zip(VARIANTS, ["ema21_sell_thirds", "ema21_no_selling", "index_rules_ema21_sell_thirds", "ema10"]))


def run_set(key, uni, start, end, spy):
    stats, curves = {}, {}
    for name, v in VARIANTS.items():
        cal, names, O, C, C_raw, T, last = pf.build_panel(uni, v, start, end, sig=vcp_signals)
        rf = tbill_rate(cal, LONG).values
        # the stop lives in the stock signals here, so the portfolio-level stop is off
        r = pf.simulate(cal, names, O, C, T, last, "US", rf=rf,
                        expo=exposure(spy, cal) if v["risk"] else None,
                        cap=FULL_SYSTEM["position_cap"], stop=None)
        m = metrics_plus(r, cal)
        tr = r["trades"]
        if len(tr):
            w, lo = tr.return_pct[tr.return_pct > 0], tr.return_pct[tr.return_pct <= 0]
            m.update(avg_win=w.mean() / 100, avg_loss=lo.mean() / 100,
                     best_trade=tr.return_pct.max() / 100,
                     share_trades_over_20pct=(tr.return_pct > 20).mean())
        stats[name] = m
        curves[name] = pd.Series(r["equity"], index=cal)
        tr.to_csv(OUT / key / f"trades_{SLUG[name]}.csv", index=False)
        print(f"  {key:<11} {name:<52} CAGR {m['cagr']:6.1%}  Sharpe {m['sharpe']:.2f}  "
              f"MaxDD {m['max_drawdown']:6.1%}  avg win {m.get('avg_win', np.nan):.1%}")
    ew = pf.equal_weight_buy_hold(C, C_raw)
    stats[EW] = metrics_plus({"equity": ew}, cal)
    curves[EW] = pd.Series(ew, index=cal)
    s = pf.benchmark_curve("SPY", cal, LONG)
    if s is not None:
        stats["SPY"] = metrics_plus({"equity": s.values}, s.index)
        curves["SPY"] = s
    tbl = pd.DataFrame(stats)
    tbl.to_csv(OUT / key / "results.csv")
    pf.plot({k: curves[k] for k in [PRIMARY, "10-day EMA trail (last round)", EW, "SPY"] if k in curves},
            OUT / key / "equity.png", f"{key}: 21-day EMA trail + scale-out")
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
        attach_vcp(unis[u])
    tables = {}
    for key, (u, start, end) in STOP_SETS.items():
        (OUT / key).mkdir(parents=True, exist_ok=True)
        print(f"\n=== {key} ===")
        tables[key] = run_set(key, unis[u], start, end, spy)

    rows = ["total_return", "cagr", "volatility", "sharpe", "max_drawdown", "avg_share_invested", "trades",
            "win_rate", "avg_win", "avg_loss", "best_trade", "share_trades_over_20pct"]
    md = ["# 21-day EMA trail + scale-out round", "", f"- Exit: {TRIM_TRAIL}", f"- Entry: {VCP}", f"- Pass rule: {VCP_PASS_RULE}", ""]
    wins = 0
    for key, tbl in tables.items():
        md += [f"## {key}", "", "| | " + " | ".join(tbl.columns) + " |", "|---|" + "---|" * len(tbl.columns)]
        for k in rows:
            if k in tbl.index:
                md.append(f"| {k} | " + " | ".join(fmt(v, k) for v in tbl.loc[k]) + " |")
        p, b = tbl[PRIMARY], tbl[EW]
        ok = p["sharpe"] > b["sharpe"] and p["max_drawdown"] > b["max_drawdown"]
        wins += ok
        md += ["", f"- Beats equal-weight buy & hold on Sharpe AND drawdown: **{ok}**", ""]
    passed = wins >= 4
    md += [f"## Verdict: {'PASS' if passed else 'FAIL'} ({wins} of {len(tables)} sets)", ""]
    (OUT / "SUMMARY.md").write_text("\n".join(md))
    print(f"\nVerdict: {'PASS' if passed else 'FAIL'} ({wins}/{len(tables)})  ({(time.time() - t0) / 60:.1f} min)")


if __name__ == "__main__":
    main()
