"""
Test 1 - Broad test: run the frozen strategy on every stock in a universe, one stock at a
time, and compare it with buy & hold of the same stock over the same dates.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from config import STRATEGY, COSTS, TEST_START, MIN_YEARS, CASH_RATE_FLAT, PASS_CRITERIA
from data import load, market_of, tbill_rate
from strategy import prepare, single_stock, metrics

NAVY, GREY, GREEN, RED = "#1F3864", "#9E9E9E", "#2E7D32", "#C00000"


def run_stock(ticker: str) -> dict | None:
    df = load(ticker)
    if df is None:
        return None
    D = prepare(df)
    idx = D["index"]
    lo = max(idx.searchsorted(pd.Timestamp(TEST_START)), 260)   # >= 1 year of warm-up
    if lo >= len(idx) or (idx[-1] - idx[lo]).days / 365.25 < MIN_YEARS:
        return None
    mkt = market_of(ticker)
    r = single_stock(D, STRATEGY, COSTS[mkt], lo)
    cr = tbill_rate(r["index"]).values if mkt == "US" else CASH_RATE_FLAT[mkt]
    s0 = metrics(r["equity"], r["index"], r["held"])
    s1 = metrics(r["equity"], r["index"], r["held"], cash_rate=cr)
    c = D["Close"][lo:]
    bh = metrics(c / c[0], r["index"])
    row = {"ticker": ticker, "start": r["index"][0].date(), "end": r["index"][-1].date(),
           "years": round((r["index"][-1] - r["index"][0]).days / 365.25, 1), "trades": r["trades"]}
    row.update({f"strat_{k}": v for k, v in s0.items()})
    row.update({f"stratcash_{k}": v for k, v in s1.items() if k in ("total_return", "cagr", "sharpe", "max_drawdown")})
    row.update({f"bh_{k}": v for k, v in bh.items() if k != "time_in_market"})
    return row


def summarise(res: pd.DataFrame) -> dict:
    n = len(res)
    s = {
        "stocks tested": n,
        "higher Sharpe than buy & hold": (res.strat_sharpe > res.bh_sharpe).mean(),
        "higher Sharpe (with cash interest)": (res.stratcash_sharpe > res.bh_sharpe).mean(),
        "smaller max drawdown": (res.strat_max_drawdown > res.bh_max_drawdown).mean(),
        "higher total return": (res.strat_total_return > res.bh_total_return).mean(),
        "higher total return (with cash interest)": (res.stratcash_total_return > res.bh_total_return).mean(),
        "median strategy CAGR": res.strat_cagr.median(),
        "median buy & hold CAGR": res.bh_cagr.median(),
        "median strategy Sharpe": res.strat_sharpe.median(),
        "median buy & hold Sharpe": res.bh_sharpe.median(),
        "median strategy max drawdown": res.strat_max_drawdown.median(),
        "median buy & hold max drawdown": res.bh_max_drawdown.median(),
        "median time in market": res.strat_time_in_market.median(),
        "median return while invested": res.strat_return_while_invested.median(),
        "stocks where strategy lost money": (res.strat_total_return < 0).mean(),
        "stocks where buy & hold lost money": (res.bh_total_return < 0).mean(),
    }
    s["PASS: Sharpe criterion"] = s["higher Sharpe than buy & hold"] >= \
        PASS_CRITERIA["share of stocks with higher Sharpe than buy & hold"]
    s["PASS: drawdown criterion"] = s["smaller max drawdown"] >= \
        PASS_CRITERIA["share of stocks with smaller max drawdown than buy & hold"]
    return s


def charts(res: pd.DataFrame, out: Path, label: str):
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.2), dpi=130)
    d = res.strat_sharpe - res.bh_sharpe
    axes[0].hist(d.clip(-1.5, 1.5), bins=40, color=NAVY)
    axes[0].axvline(0, color=RED, lw=1)
    axes[0].set_title(f"Sharpe: strategy minus buy & hold\n{(d > 0).mean():.0%} of stocks above 0", fontsize=10)
    axes[1].scatter(res.bh_max_drawdown * 100, res.strat_max_drawdown * 100, s=8, color=NAVY, alpha=0.6)
    axes[1].plot([-100, 0], [-100, 0], color=RED, lw=1)
    axes[1].set_xlabel("Buy & hold max drawdown (%)")
    axes[1].set_ylabel("Strategy max drawdown (%)")
    axes[1].set_title(f"Max drawdown (above red line = strategy smaller)\n"
                      f"{(res.strat_max_drawdown > res.bh_max_drawdown).mean():.0%} of stocks", fontsize=10)
    axes[2].scatter(res.bh_cagr * 100, res.strat_cagr * 100, s=8, color=NAVY, alpha=0.6)
    lim = [min(res.bh_cagr.min(), res.strat_cagr.min()) * 100, max(res.bh_cagr.max(), res.strat_cagr.max()) * 100]
    axes[2].plot(lim, lim, color=RED, lw=1)
    axes[2].set_xlabel("Buy & hold CAGR (%)")
    axes[2].set_ylabel("Strategy CAGR (%)")
    axes[2].set_title(f"Annual return (above red line = strategy higher)\n"
                      f"{(res.strat_cagr > res.bh_cagr).mean():.0%} of stocks", fontsize=10)
    for a in axes:
        for s in ("top", "right"):
            a.spines[s].set_visible(False)
        a.grid(alpha=0.25)
    fig.suptitle(f"{label}: strategy vs buy & hold, stock by stock", x=0.01, ha="left", fontsize=12)
    plt.tight_layout()
    plt.savefig(out / "broad_test.png")
    plt.close()


def run(tickers: list[str], out: Path, label: str) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for i, t in enumerate(tickers, 1):
        try:
            r = run_stock(t)
            if r:
                rows.append(r)
        except Exception as e:
            print(f"  skipped {t}: {e}")
        if i % 50 == 0:
            print(f"  {i}/{len(tickers)} stocks")
    res = pd.DataFrame(rows)
    res.to_csv(out / "broad_test_per_stock.csv", index=False)
    s = summarise(res)
    pd.Series(s).to_csv(out / "broad_test_summary.csv", header=["value"])
    charts(res, out, label)
    return s
