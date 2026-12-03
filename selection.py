"""
Stock-selection round:  python selection.py

Adds three pre-registered selection filters to the strategy (on top of the market filter):
  high    close within 15% of its 252-day closing high
  rs      6-month return beats the S&P 500 (SPY)
  sector  equal-weight index of the stock's GICS sector is above its 20-week EMA

Runs the rotation portfolio on three data sets (config.SELECTION_SETS):
  dev_sp500_2010   S&P 500, 2010-latest  (already used: development only)
  val_sp400_2010   S&P 400 mid caps, 2010-latest  (unseen universe)
  val_sp500_2000   S&P 500, 2000-2009  (unseen period)

The verdict uses only the primary rule (all three filters) on the two validation sets.
Each filter on its own is reported as a diagnostic.

Prices are downloaded from 1998 into data/prices_long/ (first run ~10-15 minutes).
"""
from __future__ import annotations

import argparse
import time

import numpy as np
import pandas as pd

import portfolio as pf
from config import (STRATEGY, SELECTION, SELECTION_BASE, SELECTION_PRIMARY, SELECTION_SETS,
                    SELECTION_PASS_RULE, LONG_DATA_START)
from data import ROOT, download, load, sectors, sp500_tickers, sp400_tickers, tbill_rate
from strategy import market_regime, metrics

LONG = ROOT / "data" / "prices_long"
OUT = ROOT / "results" / "selection"

VARIANTS = {
    "Base: strategy + market filter": (),
    "+ near 52-week high": ("high",),
    "+ relative strength": ("rs",),
    "+ sector uptrend": ("sector",),
    "+ all three filters (primary)": SELECTION_PRIMARY,
}
SLUG = dict(zip(VARIANTS, ["base", "high", "rs", "sector", "all3"]))


# ---------------------------------------------------------------------------
# Filters
# ---------------------------------------------------------------------------
def weekly_uptrend(close: pd.Series, span: int) -> pd.Series:
    """True from the last trading day of a week whose close is above the weekly EMA."""
    wk = close.groupby(close.index.to_period("W-FRI"))
    weekly = pd.Series(wk.last().values, index=wk.apply(lambda s: s.index[-1]).values)
    up = (weekly > weekly.ewm(span=span, adjust=False).mean()).astype(float)
    return up.reindex(close.index).ffill().fillna(0).astype(bool)


def sector_trends(universe: dict, sector_of: dict) -> dict[str, pd.Series]:
    """Equal-weight daily sector index from member stocks -> weekly uptrend flag."""
    rets = pd.DataFrame({t: df["Close"].pct_change() for t, (df, _) in universe.items()})
    out = {}
    for sec in sorted(set(sector_of.get(t, "Unknown") for t in universe)):
        members = [t for t in universe if sector_of.get(t, "Unknown") == sec]
        idx = (1 + rets[members].mean(axis=1, skipna=True).fillna(0)).cumprod()
        out[sec] = weekly_uptrend(idx, SELECTION["sector_ema_weeks"])
    return out


def attach_filters(universe: dict, spy: pd.DataFrame, sector_of: dict):
    trends = sector_trends(universe, sector_of)
    n = SELECTION["rs_window"]
    spy_c = spy["Close"]
    for t, (df, D) in universe.items():
        c = df["Close"]
        D["f_high"] = (c >= (1 - SELECTION["near_high"]) * c.rolling(SELECTION["high_window"], min_periods=1).max()).values
        spy_al = spy_c.reindex(c.index.union(spy_c.index)).ffill().reindex(c.index)
        D["f_rs"] = ((c / c.shift(n)) > (spy_al / spy_al.shift(n))).fillna(False).values
        D["f_sector"] = trends[sector_of.get(t, "Unknown")].reindex(c.index).ffill().fillna(False).values
        D["regime"] = market_regime(spy, c.index)


# ---------------------------------------------------------------------------
def run_set(key: str, uni_name: str, start: str, end: str | None, unis: dict, spy, sec_maps) -> pd.DataFrame:
    uni = unis[uni_name]
    stats, curves, trade_stats = {}, {}, {}
    for name, filters in VARIANTS.items():
        params = dict(STRATEGY, **SELECTION_BASE, filters=filters)
        cal, names, O, C, C_raw, T, last = pf.build_panel(uni, params, start, end)
        rf = tbill_rate(cal, LONG).values
        r = pf.simulate(cal, names, O, C, T, last, "US", rf=rf)
        stats[name] = metrics(r["equity"], cal)
        stats[name]["avg_share_invested"] = r["invested"].mean()
        tr = r["trades"]
        days = (pd.to_datetime(tr.exit_date.replace("open", np.nan)) - pd.to_datetime(tr.entry_date)).dt.days
        stats[name]["trades"] = len(tr)
        stats[name]["win_rate"] = (tr.return_pct > 0).mean() if len(tr) else np.nan
        stats[name]["share_trades_le_10d"] = (days <= 10).mean() if len(tr) else np.nan
        curves[name] = pd.Series(r["equity"], index=cal)
        tr.to_csv(OUT / key / f"trades_{SLUG[name]}.csv", index=False)
        print(f"  {key:<16} {name:<34} CAGR {stats[name]['cagr']:6.1%}  Sharpe {stats[name]['sharpe']:.2f}  "
              f"MaxDD {stats[name]['max_drawdown']:6.1%}  invested {stats[name]['avg_share_invested']:.0%}")
    ew = pf.equal_weight_buy_hold(C, C_raw)
    stats["Equal-weight buy & hold (same stocks)"] = metrics(ew, cal)
    curves["Equal-weight buy & hold (same stocks)"] = pd.Series(ew, index=cal)
    s = pf.benchmark_curve("SPY", cal, LONG)
    if s is not None:
        stats["SPY"] = metrics(s.values, s.index)
        curves["SPY"] = s
    tbl = pd.DataFrame(stats)
    tbl.to_csv(OUT / key / "results.csv")
    show = {k: curves[k] for k in ["+ all three filters (primary)", "Base: strategy + market filter",
                                   "Equal-weight buy & hold (same stocks)", "SPY"] if k in curves}
    pf.plot(show, OUT / key / "equity.png", f"{key}: selection filters vs benchmarks")
    return tbl


def fmt(v, k):
    if pd.isna(v):
        return "-"
    if k in ("sharpe",):
        return f"{v:.2f}"
    if k == "trades":
        return f"{v:.0f}"
    return f"{v * 100:.1f}%"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-download", action="store_true")
    args = ap.parse_args()
    t0 = time.time()
    lists = {"sp500": sp500_tickers(), "sp400": sp400_tickers()}
    if not args.skip_download:
        allt = sorted(set(lists["sp500"]) | set(lists["sp400"]) | {"SPY", "^IRX"})
        download(allt, start=LONG_DATA_START, folder=LONG)
    spy = load("SPY", LONG)
    if spy is None:
        raise SystemExit("SPY prices missing in data/prices_long - run without --skip-download.")

    unis, sec_maps = {}, {}
    for u, tick in lists.items():
        print(f"Preparing {u} ({len(tick)} tickers)...")
        unis[u] = pf.load_universe(tick, LONG)
        sec_maps[u] = sectors(u)
        attach_filters(unis[u], spy, sec_maps[u])

    tables = {}
    for key, (u, start, end) in SELECTION_SETS.items():
        (OUT / key).mkdir(parents=True, exist_ok=True)
        print(f"\n=== {key} ===")
        tables[key] = run_set(key, u, start, end, unis, spy, sec_maps)

    rows = ["total_return", "cagr", "volatility", "sharpe", "max_drawdown", "avg_share_invested",
            "trades", "win_rate", "share_trades_le_10d"]
    md = ["# Stock-selection round", "",
          f"- Filters (pre-registered): {SELECTION}",
          f"- Primary hypothesis: base strategy + market filter + {SELECTION_PRIMARY}",
          f"- Pass rule: {SELECTION_PASS_RULE}", ""]
    verdict = {}
    for key, tbl in tables.items():
        md += [f"## {key}", "", "| | " + " | ".join(tbl.columns) + " |", "|---|" + "---|" * len(tbl.columns)]
        for k in rows:
            if k in tbl.index:
                md.append(f"| {k} | " + " | ".join(fmt(v, k) for v in tbl.loc[k]) + " |")
        p, b = tbl["+ all three filters (primary)"], tbl["Equal-weight buy & hold (same stocks)"]
        ok = (p["sharpe"] > b["sharpe"], p["max_drawdown"] > b["max_drawdown"])
        md += ["", f"- Primary Sharpe above equal-weight buy & hold: **{ok[0]}**",
               f"- Primary max drawdown smaller than equal-weight buy & hold: **{ok[1]}**", ""]
        if key.startswith("val"):
            verdict[key] = all(ok)
    passed = all(verdict.values())
    md += [f"## Verdict (validation sets only): {'PASS' if passed else 'FAIL'}", ""]
    (OUT / "SUMMARY.md").write_text("\n".join(md))
    print(f"\nVerdict: {'PASS' if passed else 'FAIL'}  ({(time.time() - t0) / 60:.1f} min)")
    print(f"Results in {OUT}/  (send me this folder)")


if __name__ == "__main__":
    main()
