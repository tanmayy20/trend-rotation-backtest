"""
Full system:  python full_system.py

The trader's complete rules, run as a 10-slot rotation portfolio:
  Stock rules     5/20-week EMA entry, daily close below 20-week EMA exit, re-entry,
                  trim half at z >= 3 and add back (unchanged)
  Stock selection near 52-week high, relative strength vs S&P 500, sector uptrend
  Position cap    no stock above 20% of the portfolio
  Index exposure  S&P 500 below its 21-day EMA -> max 50% invested
                  S&P 500 below its 50-day EMA -> 100% cash

Data sets (config.FULL_SETS). The verdict uses only S&P 600 small caps, which no earlier
round has touched. Prices are cached in data/prices_long/ (only new tickers download).
"""
from __future__ import annotations

import argparse
import time

import numpy as np
import pandas as pd

import portfolio as pf
from config import STRATEGY, FULL_SYSTEM, FULL_SETS, FULL_VERDICT_SET, FULL_PASS_RULE, LONG_DATA_START
from data import download, load, sectors, sp500_tickers, sp400_tickers, sp600_tickers, tbill_rate
from selection import LONG, attach_filters
from data import ROOT

OUT = ROOT / "results" / "full_system"

VARIANTS = {
    "Full system (primary)": dict(filters=FULL_SYSTEM["filters"], risk=True, regime=False),
    "Full system without stock filters": dict(filters=(), risk=True, regime=False),
    "Previous round (40-week filter + stock filters)": dict(filters=FULL_SYSTEM["filters"], risk=False, regime=True),
}
SLUG = dict(zip(VARIANTS, ["full", "no_filters", "previous"]))


def exposure(spy: pd.DataFrame, cal: pd.DatetimeIndex) -> np.ndarray:
    """1.0 normally, 0.5 below the 21-day EMA, 0.0 below the 50-day EMA (S&P 500 close)."""
    c = spy["Close"]
    e_half = c.ewm(span=FULL_SYSTEM["half_ema"], adjust=False).mean()
    e_cash = c.ewm(span=FULL_SYSTEM["cash_ema"], adjust=False).mean()
    x = pd.Series(1.0, index=c.index)
    x[c < e_half] = 0.5
    x[c < e_cash] = 0.0
    return x.reindex(cal.union(x.index)).ffill().reindex(cal).fillna(0.0).values


def run_set(key, uni, start, end, spy):
    stats, curves = {}, {}
    for name, v in VARIANTS.items():
        params = dict(STRATEGY, filters=v["filters"], regime=v["regime"])
        cal, names, O, C, C_raw, T, last = pf.build_panel(uni, params, start, end)
        rf = tbill_rate(cal, LONG).values
        r = pf.simulate(cal, names, O, C, T, last, "US", rf=rf,
                        expo=exposure(spy, cal) if v["risk"] else None,
                        cap=FULL_SYSTEM["position_cap"] if v["risk"] else None)
        m = metrics_plus(r, cal)
        stats[name] = m
        curves[name] = pd.Series(r["equity"], index=cal)
        r["trades"].to_csv(OUT / key / f"trades_{SLUG[name]}.csv", index=False)
        pd.DataFrame({"equity": r["equity"], "invested_share": r["invested"], "positions": r["positions"]},
                     index=cal).to_csv(OUT / key / f"equity_{SLUG[name]}.csv")
        print(f"  {key:<11} {name:<46} CAGR {m['cagr']:6.1%}  Sharpe {m['sharpe']:.2f}  "
              f"MaxDD {m['max_drawdown']:6.1%}  invested {m['avg_share_invested']:.0%}")
    ew = pf.equal_weight_buy_hold(C, C_raw)
    stats["Equal-weight buy & hold (same stocks)"] = metrics_plus({"equity": ew}, cal)
    curves["Equal-weight buy & hold (same stocks)"] = pd.Series(ew, index=cal)
    s = pf.benchmark_curve("SPY", cal, LONG)
    if s is not None:
        stats["SPY"] = metrics_plus({"equity": s.values}, s.index)
        curves["SPY"] = s
    tbl = pd.DataFrame(stats)
    tbl.to_csv(OUT / key / "results.csv")
    pf.plot({k: curves[k] for k in ["Full system (primary)", "Equal-weight buy & hold (same stocks)", "SPY"]
             if k in curves}, OUT / key / "equity.png", f"{key}: full system vs benchmarks")
    return tbl


def metrics_plus(r, cal):
    from strategy import metrics
    m = metrics(r["equity"], cal)
    if "invested" in r:
        tr = r["trades"]
        days = (pd.to_datetime(tr.exit_date.replace("open", np.nan)) - pd.to_datetime(tr.entry_date)).dt.days
        m.update({"avg_share_invested": r["invested"].mean(), "trades": len(tr),
                  "win_rate": (tr.return_pct > 0).mean() if len(tr) else np.nan,
                  "share_trades_le_10d": (days <= 10).mean() if len(tr) else np.nan})
    return m


def fmt(v, k):
    if pd.isna(v):
        return "-"
    return f"{v:.2f}" if k == "sharpe" else f"{v:.0f}" if k == "trades" else f"{v * 100:.1f}%"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-download", action="store_true")
    args = ap.parse_args()
    t0 = time.time()
    lists = {"sp500": sp500_tickers(), "sp400": sp400_tickers(), "sp600": sp600_tickers()}
    if not args.skip_download:
        allt = sorted(set().union(*lists.values()) | {"SPY", "^IRX"})
        download(allt, start=LONG_DATA_START, folder=LONG)
    spy = load("SPY", LONG)
    if spy is None:
        raise SystemExit("SPY prices missing in data/prices_long - run without --skip-download.")

    unis = {}
    for u in sorted({u for u, _, _ in FULL_SETS.values()}):
        print(f"Preparing {u} ({len(lists[u])} tickers)...")
        unis[u] = pf.load_universe(lists[u], LONG)
        attach_filters(unis[u], spy, sectors(u))

    tables = {}
    for key, (u, start, end) in FULL_SETS.items():
        (OUT / key).mkdir(parents=True, exist_ok=True)
        print(f"\n=== {key} ===")
        tables[key] = run_set(key, unis[u], start, end, spy)

    rows = ["total_return", "cagr", "volatility", "sharpe", "max_drawdown", "avg_share_invested",
            "trades", "win_rate", "share_trades_le_10d"]
    md = ["# Full system", "", f"- Rules: {FULL_SYSTEM}", f"- Pass rule: {FULL_PASS_RULE}", ""]
    for key, tbl in tables.items():
        md += [f"## {key}{' (verdict set)' if key == FULL_VERDICT_SET else ''}", "",
               "| | " + " | ".join(tbl.columns) + " |", "|---|" + "---|" * len(tbl.columns)]
        for k in rows:
            if k in tbl.index:
                md.append(f"| {k} | " + " | ".join(fmt(v, k) for v in tbl.loc[k]) + " |")
        p, b = tbl["Full system (primary)"], tbl["Equal-weight buy & hold (same stocks)"]
        md += ["", f"- Sharpe above equal-weight buy & hold: **{p['sharpe'] > b['sharpe']}**",
               f"- Max drawdown smaller than equal-weight buy & hold: **{p['max_drawdown'] > b['max_drawdown']}**", ""]
    v = tables[FULL_VERDICT_SET]
    passed = (v.loc["sharpe", "Full system (primary)"] > v.loc["sharpe", "Equal-weight buy & hold (same stocks)"]
              and v.loc["max_drawdown", "Full system (primary)"] > v.loc["max_drawdown", "Equal-weight buy & hold (same stocks)"])
    md += [f"## Verdict ({FULL_VERDICT_SET}): {'PASS' if passed else 'FAIL'}", ""]
    (OUT / "SUMMARY.md").write_text("\n".join(md))
    print(f"\nVerdict: {'PASS' if passed else 'FAIL'}  ({(time.time() - t0) / 60:.1f} min)")
    print(f"Results in {OUT}/")


if __name__ == "__main__":
    main()
