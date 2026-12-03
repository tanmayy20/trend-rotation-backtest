"""
Run everything:  python run_all.py

  1. downloads prices (S&P 500, Nifty 100, sector stocks, benchmarks, T-bill) into data/prices/
  2. Test 1 - broad test, stock by stock, vs buy & hold
  3. Test 2 - rotation portfolio vs SPY / equal-weight S&P 500 (and vs the Nifty)
  4. Test 3 - optical fibre sector case study
  5. writes results/SUMMARY.md

Options
  --universe sp500 | nifty | both   (default sp500)
  --sector                          also run the optical fibre case study
  --skip-download                   use prices already in data/prices/
  --refresh                         re-download everything
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

import pandas as pd

import broad_test
import portfolio
import sector_case
from config import BENCHMARKS, SECTOR_CASE, PASS_CRITERIA, STRATEGY, TEST_START
from data import download, sp500_tickers, nifty_tickers

RESULTS = Path(__file__).parent / "results"


def pct(x):
    return f"{x * 100:.1f}%"


def to_md(df: pd.DataFrame, index: bool = True) -> str:
    d = df.reset_index() if index else df
    cols = [str(c) for c in d.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in d.iterrows():
        lines.append("| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in r) + " |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--universe", choices=["sp500", "nifty", "both"], default="sp500")
    ap.add_argument("--sector", action="store_true", help="also run the cross-country optical fibre case study")
    ap.add_argument("--skip-download", action="store_true")
    ap.add_argument("--refresh", action="store_true")
    args = ap.parse_args()
    t0 = time.time()

    universes = {}
    if args.universe in ("sp500", "both"):
        universes["sp500"] = ("US", sp500_tickers(), BENCHMARKS["US"], "S&P 500")
    if args.universe in ("nifty", "both"):
        universes["nifty"] = ("IN", nifty_tickers(), BENCHMARKS["IN"], "Nifty 100")

    if not args.skip_download:
        allt = (set(SECTOR_CASE) if args.sector else set()) | {"^IRX"}
        for mkt, tick, bench, _ in universes.values():
            allt |= set(tick) | set(bench)
        download(sorted(allt), refresh=args.refresh)

    md = ["# Multi-stock test results", "",
          f"Rules (frozen): {STRATEGY}", f"Test period: {TEST_START} to latest data", ""]

    for key, (mkt, tick, bench, label) in universes.items():
        out = RESULTS / key
        print(f"\n=== {label}: broad test ({len(tick)} stocks) ===")
        s = broad_test.run(tick, out, label)
        md += [f"## {label}", "", "### Test 1: stock by stock vs buy & hold", "",
               "| Measure | Result |", "|---|---|"]
        for k, v in s.items():
            md.append(f"| {k} | {v if isinstance(v, (bool, int)) else pct(v)} |")
        print(pd.Series(s).to_string())

        print(f"\n=== {label}: rotation portfolio ===")
        tbl = portfolio.run(tick, mkt, bench, out, label)
        print(tbl.round(3).to_string())
        md += ["", "### Test 2: rotation portfolio", "", to_md(tbl), ""]
        if bench and bench[0] in tbl:
            sp = tbl["Strategy portfolio"]
            b = tbl[bench[0]]
            md += [f"- PASS: portfolio Sharpe above {bench[0]}: {sp['sharpe'] > b['sharpe']}",
                   f"- PASS: portfolio max drawdown smaller than {bench[0]}: {sp['max_drawdown'] > b['max_drawdown']}", ""]

    sec = pd.DataFrame()
    if args.sector:
        print("\n=== Sector case study ===")
        sec = sector_case.run(RESULTS / "sector_case")
    if not sec.empty:
        print(sec.round(3).to_string(index=False))
        md += ["## Test 3: optical fibre sector case study", "", to_md(sec, index=False), ""]

    md += ["## Pre-registered pass criteria", ""] + [f"- {k}: {v}" for k, v in PASS_CRITERIA.items()]
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "SUMMARY.md").write_text("\n".join(md))
    print(f"\nDone in {(time.time() - t0) / 60:.1f} min. Results in {RESULTS}/  (send me this folder)")


if __name__ == "__main__":
    main()
