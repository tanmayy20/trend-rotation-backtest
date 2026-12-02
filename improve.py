"""
Improvement round with a walk-forward test:  python improve.py

  1. TRAIN (2010-2017): run each pre-registered variant (config.VARIANTS) as a rotation
     portfolio in the US (S&P 500) and India (Nifty 100).
  2. SELECT one variant using the pre-registered rule (config.SELECTION_RULE).
  3. TEST (2018-latest): run the selected variant ONCE, alongside the baseline, and compare
     with an equal-weight buy & hold of the same stocks and the index.
  4. Write results/improvement/SUMMARY.md with pass / fail (config.TEST_PASS_RULE).

Uses prices already downloaded by run_all.py (data/prices/).
"""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pandas as pd

import portfolio as pf
from config import (STRATEGY, VARIANTS, TRAIN, TEST, SELECTION_RULE, TEST_PASS_RULE,
                    REGIME_INDEX, BENCHMARKS, COSTS, CASH_RATE_FLAT)
from data import load, tbill_rate, ROOT
from strategy import market_regime, metrics, single_stock

OUT = ROOT / "results" / "improvement"


def universe_list(market: str) -> list[str]:
    f = ROOT / "data" / ("sp500_constituents.csv" if market == "US" else "nifty_constituents.csv")
    if not f.exists():
        raise SystemExit(f"{f} not found - run `python run_all.py` first.")
    df = pd.read_csv(f)
    if market == "US":
        return sorted(df["Symbol"].astype(str).str.replace(".", "-", regex=False))
    return sorted(df["ticker"].astype(str))


def regime_fn(market: str):
    idx = load(REGIME_INDEX[market])
    if idx is None:
        raise SystemExit(f"Missing {REGIME_INDEX[market]} prices - run `python run_all.py` first.")
    return lambda dates: market_regime(idx, dates)


def run_window(uni, params, market, start, end, regime):
    cal, names, O, C, C_raw, T, last = pf.build_panel(uni, params, start, end, regime)
    r = pf.simulate(cal, names, O, C, T, last, market)
    ew = pf.equal_weight_buy_hold(C, C_raw)
    return cal, r, ew


def stock_level(uni, params, market, start, regime) -> dict:
    """Share of stocks where the variant beats its own buy & hold during the window."""
    wins_sh, wins_dd, n = 0, 0, 0
    for t, (df, D) in uni.items():
        D["regime"] = regime(df.index)
        lo = df.index.searchsorted(pd.Timestamp(start))
        if lo < 260 or len(df) - lo < 252 * 3:
            continue
        r = single_stock(D, params, COSTS[market], lo)
        s = metrics(r["equity"], r["index"], r["held"])
        c = D["Close"][lo:]
        b = metrics(c / c[0], r["index"])
        n += 1
        wins_sh += s["sharpe"] > b["sharpe"]
        wins_dd += s["max_drawdown"] > b["max_drawdown"]
    return {"stocks": n, "higher Sharpe": wins_sh / n, "smaller drawdown": wins_dd / n}


def fmt(x, k):
    return f"{x:.2f}" if k == "sharpe" else f"{x * 100:.1f}%"


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    markets = {"US": "S&P 500", "IN": "Nifty 100"}
    unis, regimes = {}, {}
    for m in markets:
        print(f"Loading {markets[m]}...")
        unis[m] = pf.load_universe(universe_list(m))
        regimes[m] = regime_fn(m)

    # ---------------- TRAIN ----------------
    rows = []
    for name, change in VARIANTS.items():
        params = dict(STRATEGY, **change)
        row = {"variant": name}
        for m in markets:
            cal, r, ew = run_window(unis[m], params, m, TRAIN[0], TRAIN[1], regimes[m])
            s, b = metrics(r["equity"], cal), metrics(ew, cal)
            tr = r["trades"]
            short = (pd.to_datetime(tr.exit_date.replace("open", np.nan)) - pd.to_datetime(tr.entry_date)).dt.days <= 10
            row.update({f"{m} Sharpe": s["sharpe"], f"{m} CAGR": s["cagr"], f"{m} max DD": s["max_drawdown"],
                        f"{m} EW B&H Sharpe": b["sharpe"], f"{m} trades": len(tr),
                        f"{m} share of trades <= 10 days": short.mean()})
        row["avg Sharpe (selection score)"] = np.mean([row[f"{m} Sharpe"] for m in markets])
        rows.append(row)
        print(f"  train  {name:<32} US Sharpe {row['US Sharpe']:.2f}  IN Sharpe {row['IN Sharpe']:.2f}")
    train = pd.DataFrame(rows).set_index("variant")
    train.to_csv(OUT / "train_results.csv")
    chosen = train["avg Sharpe (selection score)"].idxmax()
    print(f"\nSelected on TRAIN: {chosen}")

    # ---------------- TEST (run once) ----------------
    test_tables, verdict = {}, {}
    baseline = list(VARIANTS)[0]
    for m in markets:
        stats, curves = {}, {}
        for name in dict.fromkeys([chosen, baseline]):
            params = dict(STRATEGY, **VARIANTS[name])
            cal, r, ew = run_window(unis[m], params, m, TEST[0], TEST[1], regimes[m])
            stats[name] = metrics(r["equity"], cal)
            curves[name] = pd.Series(r["equity"], index=cal)
            r["trades"].to_csv(OUT / f"test_trades_{m}_{name.split()[0]}.csv", index=False)
        stats["Equal-weight buy & hold (same stocks)"] = metrics(ew, cal)
        curves["Equal-weight buy & hold (same stocks)"] = pd.Series(ew, index=cal)
        for bm in BENCHMARKS[m]:
            s = pf.benchmark_curve(bm, cal)
            if s is not None:
                stats[bm] = metrics(s.values, s.index)
                curves[bm] = s
        tbl = pd.DataFrame(stats).loc[["total_return", "cagr", "volatility", "sharpe", "max_drawdown"]]
        tbl.to_csv(OUT / f"test_results_{m}.csv")
        test_tables[m] = tbl
        pf.plot(curves, OUT / f"test_equity_{m}.png", f"{markets[m]}, test period {TEST[0][:4]}-latest")
        sel, ewb = stats[chosen], stats["Equal-weight buy & hold (same stocks)"]
        verdict[m] = (sel["sharpe"] > ewb["sharpe"], sel["max_drawdown"] > ewb["max_drawdown"])
        print(f"\nTEST {markets[m]}:\n{tbl.round(3).to_string()}")

    stock = {m: stock_level(unis[m], dict(STRATEGY, **VARIANTS[chosen]), m, TEST[0], regimes[m]) for m in markets}
    passed = all(a and b for a, b in verdict.values())

    # ---------------- SUMMARY ----------------
    md = ["# Improvement round: walk-forward test", "",
          f"- Train: {TRAIN[0]} to {TRAIN[1]}  |  Test: {TEST[0]} to latest",
          f"- Selection rule (pre-registered): {SELECTION_RULE}",
          f"- Pass rule (pre-registered): {TEST_PASS_RULE}", "",
          "## Train period: all variants", "",
          "| Variant | US Sharpe | US EW B&H Sharpe | US trades ≤10d | IN Sharpe | IN EW B&H Sharpe | IN trades ≤10d | Score |",
          "|---|---|---|---|---|---|---|---|"]
    for v, r in train.iterrows():
        md.append(f"| {v}{' **(selected)**' if v == chosen else ''} | {r['US Sharpe']:.2f} | {r['US EW B&H Sharpe']:.2f} | "
                  f"{r['US share of trades <= 10 days']:.0%} | {r['IN Sharpe']:.2f} | {r['IN EW B&H Sharpe']:.2f} | "
                  f"{r['IN share of trades <= 10 days']:.0%} | {r['avg Sharpe (selection score)']:.2f} |")
    for m in markets:
        tbl = test_tables[m]
        md += ["", f"## Test period: {markets[m]}", "", "| | " + " | ".join(tbl.columns) + " |",
               "|---|" + "---|" * len(tbl.columns)]
        for k in tbl.index:
            md.append(f"| {k} | " + " | ".join(fmt(v, k) for v in tbl.loc[k]) + " |")
        md += ["", f"- Sharpe above equal-weight buy & hold: **{verdict[m][0]}**",
               f"- Max drawdown smaller than equal-weight buy & hold: **{verdict[m][1]}**",
               f"- Stock by stock ({stock[m]['stocks']} stocks): higher Sharpe in {stock[m]['higher Sharpe']:.0%}, "
               f"smaller drawdown in {stock[m]['smaller drawdown']:.0%}"]
    md += ["", f"## Verdict: {'PASS' if passed else 'FAIL'}", ""]
    (OUT / "SUMMARY.md").write_text("\n".join(md))
    print(f"\nVerdict: {'PASS' if passed else 'FAIL'}   ({(time.time() - t0) / 60:.1f} min)")
    print(f"Results in {OUT}/  (send me this folder)")


if __name__ == "__main__":
    main()
