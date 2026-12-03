"""
Tight-base breakout round:  python vcp.py --skip-download

A price-only version of Minervini's SEPA entry (rules in config.VCP, written before running):
  Trend Template  close > 50 > 150 > 200-day SMA, 200-day SMA rising for a month,
                  >= 30% above the 52-week low, within 25% of the 52-week high,
                  6-month return beats the S&P 500 (RS proxy)
  Tight base      previous 15 days: high-to-low range <= 10%, daily ranges contracting
                  (< 75% of the prior 50-day average) and volume drying up
  Breakout        close above the base high on >= 1.4x average volume
  Exits           8% trailing stop from the highest close, or a close below the 50-day SMA
  Portfolio       10 slots, 20% cap per stock, your S&P 500 21/50-day EMA exposure rules

Variants isolate what each part adds: the same breakout with a 40-week market filter instead
of the 21/50-day index rules, and the breakout without the tightness conditions.
No earnings data, so this is not the full SEPA method. Results go to results/vcp/.
"""
from __future__ import annotations

import argparse
import time

import numpy as np
import pandas as pd

import portfolio as pf
from config import FULL_SYSTEM, LONG_DATA_START, STOP_SETS, VCP, VCP_PASS_RULE
from data import ROOT, download, load, sectors, sp500_tickers, sp400_tickers, sp600_tickers, tbill_rate
from full_system import exposure, metrics_plus, fmt
from selection import LONG, attach_filters

OUT = ROOT / "results" / "vcp"
PRIMARY = "Tight-base breakout + your index rules (primary)"
EW = "Equal-weight buy & hold (same stocks)"
VARIANTS = {
    PRIMARY: dict(tight=True, risk=True, regime=False),
    "Tight-base breakout + 40-week market filter": dict(tight=True, risk=False, regime=True),
    "Breakout without tightness + your index rules": dict(tight=False, risk=True, regime=False),
}
SLUG = dict(zip(VARIANTS, ["tight", "tight_40w", "loose"]))


def attach_vcp(universe: dict):
    """Adds entry flags (tight / loose breakout) and the 50-day SMA to each stock's arrays."""
    v = VCP
    for t, (df, D) in universe.items():
        c, h, l = df["Close"], df["High"], df["Low"]
        vol = df["Volume"].replace(0, np.nan) if "Volume" in df else pd.Series(np.nan, index=df.index)
        s50, s150, s200 = (c.rolling(n).mean() for n in (v["sma_fast"], v["sma_mid"], v["sma_slow"]))
        template = ((c > s150) & (c > s200) & (s150 > s200) & (s200 > s200.shift(v["slow_rising_days"]))
                    & (s50 > s150) & (c > s50)
                    & (c >= (1 + v["above_low"]) * c.rolling(252).min())
                    & (c >= (1 - v["near_high"]) * c.rolling(252).max())
                    & pd.Series(D["f_rs"], index=df.index))
        n = v["base_days"]
        base_hi = h.shift(1).rolling(n).max()
        base_lo = l.shift(1).rolling(n).min()
        rng = (h - l) / c
        vol50 = vol.rolling(50).mean().shift(1)
        tight = (((base_hi - base_lo) / base_hi <= v["max_depth"])
                 & (rng.shift(1).rolling(n).mean() < v["contraction"] * rng.rolling(50).mean().shift(n + 1))
                 & (vol.shift(1).rolling(n).mean() < v["volume_dryup"] * vol50))
        breakout = (c > base_hi) & (vol >= v["breakout_volume"] * vol50)
        D["vcp_loose"] = (template & breakout).fillna(False).values
        D["vcp_tight"] = (template & breakout & tight).fillna(False).values
        D["sma50"] = s50.values
        D["ema10"] = c.ewm(span=10, adjust=False).mean().values
        D["ema21"] = c.ewm(span=21, adjust=False).mean().values


def vcp_signals(D: dict, p: dict):
    """Target 0/1 at each close: enter on a breakout, exit on the trailing stop or 50-day SMA."""
    C, s50 = D["Close"], D["sma50"]
    e_trail = D[f"ema{p.get('trail_ema', 10)}"]          # trailing EMA used in stage 2
    step, keep = p.get("trim_step"), 1 - p.get("trim_frac", 0.0)   # e.g. sell 1/3 at every +15%
    trail_after = p.get("trail_after")   # e.g. 0.10: once the best close is 10% above entry, trail with the 10-day EMA
    entry = D["vcp_tight"] if p["tight"] else D["vcp_loose"]
    regime = D["regime"] if p["regime"] else None
    stop = VCP["stop"]
    target, events = np.zeros(len(C)), [""] * len(C)
    pos, peak, entry_px, steps = 0.0, 0.0, 0.0, 0
    for t in range(len(C)):
        if pos > 0:
            peak = max(peak, C[t])
            if trail_after is not None and peak >= entry_px * (1 + trail_after):
                if C[t] < e_trail[t]:
                    pos, events[t] = 0.0, "exit trail EMA"
            elif C[t] < peak * (1 - stop):
                pos, events[t] = 0.0, "stop"
            elif not np.isnan(s50[t]) and C[t] < s50[t]:
                pos, events[t] = 0.0, "exit 50d"
        elif entry[t] and (regime is None or regime[t]):
            pos, peak, entry_px, steps, events[t] = 1.0, C[t], C[t], 0, "enter"
        if pos > 0 and step:
            level = int((C[t] / entry_px - 1) // step)       # +15% -> 1, +30% -> 2, ...
            if level > steps:                                 # a new level: sell a third of what is left
                steps, pos = level, keep ** level
                events[t] = "sell 1/3"
        target[t] = pos
    return target, events


def run_set(key, uni, start, end, spy):
    stats, curves = {}, {}
    for name, v in VARIANTS.items():
        cal, names, O, C, C_raw, T, last = pf.build_panel(uni, v, start, end, sig=vcp_signals)
        rf = tbill_rate(cal, LONG).values
        r = pf.simulate(cal, names, O, C, T, last, "US", rf=rf,
                        expo=exposure(spy, cal) if v["risk"] else None,
                        cap=FULL_SYSTEM["position_cap"], stop=VCP["stop"])
        m = metrics_plus(r, cal)
        tr = r["trades"]
        m["avg_trade_return"] = tr.return_pct.mean() / 100 if len(tr) else np.nan
        if len(tr):
            w, lo = tr.return_pct[tr.return_pct > 0], tr.return_pct[tr.return_pct <= 0]
            m["avg_win"], m["avg_loss"] = w.mean() / 100, lo.mean() / 100
        stats[name] = m
        curves[name] = pd.Series(r["equity"], index=cal)
        tr.to_csv(OUT / key / f"trades_{SLUG[name]}.csv", index=False)
        print(f"  {key:<11} {name:<46} CAGR {m['cagr']:6.1%}  Sharpe {m['sharpe']:.2f}  "
              f"MaxDD {m['max_drawdown']:6.1%}  trades {m['trades']}")
    ew = pf.equal_weight_buy_hold(C, C_raw)
    stats[EW] = metrics_plus({"equity": ew}, cal)
    curves[EW] = pd.Series(ew, index=cal)
    s = pf.benchmark_curve("SPY", cal, LONG)
    if s is not None:
        stats["SPY"] = metrics_plus({"equity": s.values}, s.index)
        curves["SPY"] = s
    tbl = pd.DataFrame(stats)
    tbl.to_csv(OUT / key / "results.csv")
    pf.plot({k: curves[k] for k in [PRIMARY, "Tight-base breakout + 40-week market filter", EW, "SPY"]
             if k in curves}, OUT / key / "equity.png", f"{key}: tight-base breakout vs benchmarks")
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
            "win_rate", "avg_win", "avg_loss", "avg_trade_return", "share_trades_le_10d"]
    md = ["# Tight-base breakout round", "", f"- Rules: {VCP}", f"- Pass rule: {VCP_PASS_RULE}", ""]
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
