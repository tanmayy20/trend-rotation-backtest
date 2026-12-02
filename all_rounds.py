"""
All rounds on one scoreboard:  python all_rounds.py --skip-download

Re-runs the headline version of every research round on the same five US data sets, plus a
final bull/bear switch, and writes results/summary/:
  scoreboard.csv        CAGR, Sharpe and max drawdown for every round x data set
  scoreboard.md         the same as markdown tables (used in the README)
  sharpe_vs_bh.png      heatmap: each round's Sharpe minus equal-weight buy & hold
  drawdown_vs_bh.png    heatmap: each round's max drawdown vs buy & hold
  equity_<set>.png      growth of $1: base rules, best rules, bull/bear switch, benchmarks

All portfolios: up to 10 positions, 20% cap where the round used it, 0.10% cost per trade,
signals at the close and trades at the next open, idle cash earns 13-week T-bills.
"""
from __future__ import annotations

import argparse
import time

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

import portfolio as pf
from config import (STRATEGY, FULL_SYSTEM, LONG_DATA_START, STOP_SETS, EXIT_TRAIL, TRIM_TRAIL, COSTS)
from data import ROOT, download, load, sectors, sp500_tickers, sp400_tickers, sp600_tickers, tbill_rate
from full_system import exposure
from selection import LONG, attach_filters
from strategy import metrics, market_regime
from vcp import attach_vcp, vcp_signals

OUT = ROOT / "results" / "summary"
SET_LABEL = {"sp500_2010": "S&P 500\n2010-26", "sp400_2010": "S&P 400\n2010-26",
             "sp600_2010": "S&P 600\n2010-26", "sp500_2000": "S&P 500\n2000-09",
             "sp600_2000": "S&P 600\n2000-09"}
SET_ORDER = ["sp500_2010", "sp400_2010", "sp600_2010", "sp500_2000", "sp600_2000"]
CAP = FULL_SYSTEM["position_cap"]
F3 = FULL_SYSTEM["filters"]

# name -> (signal function or None for the EMA rules, signal params, simulate kwargs)
ROUNDS = {
    "1. Base rules (5/20-week EMA)": (None, dict(STRATEGY), dict()),
    "2. + 40-week market filter": (None, dict(STRATEGY, regime=True), dict()),
    "3. + stock filters (52w high, RS, sector)": (None, dict(STRATEGY, regime=True, filters=F3), dict()),
    "4. + 21/50-day index rules, 20% cap": (None, dict(STRATEGY, filters=F3), dict(risk=True, cap=CAP)),
    "5. + 8% trailing stop": (None, dict(STRATEGY, filters=F3), dict(risk=True, cap=CAP, stop=0.08)),
    "6. Tight-base breakout + 8% stop": ("vcp", dict(tight=True, regime=True), dict(cap=CAP, stop=0.08)),
    "7. + 10-day EMA trail after +10%": ("vcp", dict(tight=True, regime=True, trail_after=EXIT_TRAIL["primary"],
                                                     trail_ema=10), dict(cap=CAP)),
    "8. + 21-day EMA trail, sell 1/3 per +15%": ("vcp", dict(tight=True, regime=True, **TRIM_TRAIL), dict(cap=CAP)),
}
SWITCH = ["9. Bull/bear switch: S&P 500 or T-bills", "9b. Bull/bear switch: equal-weight stocks or T-bills"]
EW, SPY = "Equal-weight buy & hold (same stocks)", "S&P 500 buy & hold (SPY)"


def switch_curve(asset: np.ndarray, in_market: np.ndarray, rf: np.ndarray, cost: float) -> np.ndarray:
    """Hold the asset when yesterday's signal says bull, else T-bills. Cost on every switch."""
    r = np.r_[0.0, asset[1:] / asset[:-1] - 1]
    held = np.r_[False, in_market[:-1]]
    ret = np.where(held, r, rf / 252)
    flips = np.r_[False, held[1:] != held[:-1]]
    ret = ret - flips * cost
    return np.cumprod(1 + ret)


def run_set(key, uni, start, end, spy):
    rows, curves = {}, {}
    for name, (sig, params, sim) in ROUNDS.items():
        fn = vcp_signals if sig == "vcp" else None
        cal, names, O, C, C_raw, T, last = pf.build_panel(uni, params, start, end, sig=fn)
        rf = tbill_rate(cal, LONG).values
        r = pf.simulate(cal, names, O, C, T, last, "US", rf=rf,
                        expo=exposure(spy, cal) if sim.get("risk") else None,
                        cap=sim.get("cap"), stop=sim.get("stop"))
        m = metrics(r["equity"], cal)
        m["avg_invested"] = r["invested"].mean()
        rows[name] = m
        curves[name] = pd.Series(r["equity"], index=cal)
        print(f"  {key:<11} {name:<46} CAGR {m['cagr']:6.1%}  Sharpe {m['sharpe']:.2f}  MaxDD {m['max_drawdown']:6.1%}")
    ew = pf.equal_weight_buy_hold(C, C_raw)
    s = pf.benchmark_curve("SPY", cal, LONG).reindex(cal).ffill().values
    bull = market_regime(spy, cal)
    for name, asset in zip(SWITCH, [s, ew]):
        eq = switch_curve(asset, bull, rf, COSTS["US"])
        rows[name] = metrics(eq, cal)
        rows[name]["avg_invested"] = bull.mean()
        curves[name] = pd.Series(eq, index=cal)
        m = rows[name]
        print(f"  {key:<11} {name:<46} CAGR {m['cagr']:6.1%}  Sharpe {m['sharpe']:.2f}  MaxDD {m['max_drawdown']:6.1%}")
    for name, eq in [(EW, ew), (SPY, s)]:
        rows[name] = metrics(eq, cal)
        rows[name]["avg_invested"] = 1.0
        curves[name] = pd.Series(eq, index=cal)
    return pd.DataFrame(rows).T, curves


def heatmap(df: pd.DataFrame, path, title, fmt, cmap, note):
    fig, ax = plt.subplots(figsize=(9.5, 6.2), dpi=150)
    lim = np.nanmax(np.abs(df.values))
    im = ax.imshow(df.values, cmap=cmap, vmin=-lim, vmax=lim, aspect="auto")
    ax.set_xticks(range(df.shape[1]), [SET_LABEL[c] for c in df.columns], fontsize=9)
    ax.set_yticks(range(df.shape[0]), df.index, fontsize=9)
    for i in range(df.shape[0]):
        for j in range(df.shape[1]):
            v = df.values[i, j]
            ax.text(j, i, fmt(v), ha="center", va="center", fontsize=8.5,
                    color="white" if abs(v) > 0.6 * lim else "#222")
    ax.set_title(title, loc="left", fontsize=12)
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    fig.text(0.01, 0.01, note, fontsize=8, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path)
    plt.close(fig)


def equity_chart(curves, key, path):
    pick = {"1. Base rules (5/20-week EMA)": dict(color="#9E9E9E", lw=1.1),
            "7. + 10-day EMA trail after +10%": dict(color="#1F3864", lw=1.8),
            "9. Bull/bear switch: S&P 500 or T-bills": dict(color="#2E7D32", lw=1.5),
            EW: dict(color="#C55A11", lw=1.2, ls="--"),
            SPY: dict(color="#4A7BD0", lw=1.2, ls=":")}
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 6.5), dpi=140, sharex=True,
                                 gridspec_kw={"height_ratios": [3, 1.3]})
    for name, st in pick.items():
        s = curves[name]
        a1.plot(s.index, s.values, label=name, **st)
        a2.plot(s.index, (s / s.cummax() - 1) * 100, **st)
    a1.set_yscale("log")
    a1.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:g}"))
    a1.set_ylabel("Growth of $1 (log scale)")
    a1.set_title(f"{SET_LABEL[key].replace(chr(10), ' ')}: rules vs buy & hold", loc="left", fontsize=12)
    a1.legend(frameon=False, fontsize=8.5, loc="upper left")
    a2.set_ylabel("Drawdown (%)")
    for a in (a1, a2):
        a.grid(alpha=0.25)
        a.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-download", action="store_true")
    args = ap.parse_args()
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    lists = {"sp500": sp500_tickers(), "sp400": sp400_tickers(), "sp600": sp600_tickers()}
    if not args.skip_download:
        download(sorted(set().union(*lists.values()) | {"SPY", "^IRX"}), start=LONG_DATA_START, folder=LONG)
    spy = load("SPY", LONG)
    unis = {}
    for u in sorted({u for u, _, _ in STOP_SETS.values()}):
        print(f"Preparing {u}...")
        unis[u] = pf.load_universe(lists[u], LONG)
        attach_filters(unis[u], spy, sectors(u))
        attach_vcp(unis[u])

    tabs = {}
    for key in SET_ORDER:
        u, start, end = STOP_SETS[key]
        print(f"\n=== {key} ===")
        tabs[key], curves = run_set(key, unis[u], start, end, spy)
        equity_chart(curves, key, OUT / f"equity_{key}.png")

    long = pd.concat(tabs, names=["set", "rule"]).reset_index()
    long.to_csv(OUT / "scoreboard.csv", index=False)
    piv = lambda col: long.pivot(index="rule", columns="set", values=col).loc[list(tabs[SET_ORDER[0]].index), SET_ORDER]
    sharpe, dd, cagr = piv("sharpe"), piv("max_drawdown"), piv("cagr")
    rules = [r for r in sharpe.index if r not in (EW, SPY)]
    heatmap((sharpe.loc[rules] - sharpe.loc[EW]), OUT / "sharpe_vs_bh.png",
            "Sharpe ratio minus equal-weight buy & hold of the same stocks",
            lambda v: f"{v:+.2f}", "RdBu", "Blue = better than buy & hold, red = worse.")
    heatmap((dd.loc[rules] - dd.loc[EW]) * 100, OUT / "drawdown_vs_bh.png",
            "Max drawdown vs equal-weight buy & hold (percentage points)",
            lambda v: f"{v:+.0f}", "RdBu", "Blue = shallower drawdown than buy & hold, red = deeper.")

    md = []
    for title, tbl, f in [("CAGR", cagr, "{:.1%}"), ("Sharpe ratio", sharpe, "{:.2f}"), ("Max drawdown", dd, "{:.0%}")]:
        md += [f"### {title}", "", "| Rules | " + " | ".join(SET_LABEL[c].replace("\n", " ") for c in SET_ORDER) + " |",
               "|---|" + "---:|" * len(SET_ORDER)]
        for r in tbl.index:
            md.append(f"| {r} | " + " | ".join(f.format(v) for v in tbl.loc[r]) + " |")
        md.append("")
    (OUT / "scoreboard.md").write_text("\n".join(md))
    print(f"\nDone in {(time.time() - t0) / 60:.1f} min. Results in {OUT}/")


if __name__ == "__main__":
    main()
