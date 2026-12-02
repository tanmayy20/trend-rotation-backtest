"""
Test 2 - Portfolio rotation: up to N equal slots. When a position exits, the cash moves to
the next stock with a FRESH entry signal (fired in the last few days). If there are more
signals than free slots, take the strongest 6-month momentum. Idle cash earns T-bills.
Every stock's buy / sell / trim / add-back signals come from exactly the same frozen rules.

Also provides an equal-weight buy & hold of the same stocks: the fair benchmark, because it
shares the same survivorship bias as the strategy.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from config import STRATEGY, COSTS, TEST_START, PORTFOLIO, CASH_RATE_FLAT
from data import load, tbill_rate
from strategy import prepare, signals, metrics

NAVY, GREY, BLUE, GREEN = "#1F3864", "#9E9E9E", "#4A7BD0", "#2E7D32"


# ---------------------------------------------------------------------------
# Panel
# ---------------------------------------------------------------------------
def load_universe(tickers: list[str], folder=None) -> dict:
    """ticker -> (price DataFrame, indicator dict)"""
    out = {}
    for t in tickers:
        df = load(t) if folder is None else load(t, folder)
        if df is not None:
            out[t] = (df, prepare(df))
    return out


def build_panel(universe: dict, params: dict, start: str, end: str | None = None, regime=None, sig=None):
    """Align prices and standalone target positions on one calendar for [start, end]."""
    frames, targets = {}, {}
    for t, (df, D) in universe.items():
        if regime is not None:
            D["regime"] = regime(df.index)
        tgt, _ = (sig or signals)(D, params)
        frames[t] = df[["Open", "Close"]]
        targets[t] = pd.Series(tgt, index=df.index)
    cal = pd.DatetimeIndex(sorted(set().union(*[f.index for f in frames.values()])))
    cal = cal[cal >= pd.Timestamp(start)]
    if end:
        cal = cal[cal <= pd.Timestamp(end)]
    names = list(frames)
    O = pd.DataFrame({t: frames[t]["Open"] for t in names}).reindex(cal)
    C_raw = pd.DataFrame({t: frames[t]["Close"] for t in names}).reindex(cal)
    last_date = {t: frames[t].index[-1] for t in names}
    T = pd.DataFrame({t: targets[t] for t in names}).reindex(cal).ffill().fillna(0.0)
    for t in names:
        T.loc[T.index > last_date[t], t] = 0.0
    return cal, names, O.values, C_raw.ffill().values, C_raw.values, T.values, last_date


# ---------------------------------------------------------------------------
# Rotation simulation
# ---------------------------------------------------------------------------
def simulate(cal, names, O, C, T, last_date, market: str, rf=None, expo=None, cap=None,
             stop=None) -> dict:
    """expo: optional array of max invested share (0, 0.5, 1) decided at each close, applied
    at the next open. cap: optional max weight of one stock (excess trimmed at the next open).
    stop: optional trailing stop, e.g. 0.08. The stop sits `stop` below the highest close since
    the portfolio bought (it starts at entry price x (1 - stop), so it is also the initial loss
    limit). Checked on each daily close; the sale happens at the next open. A stopped-out stock
    needs a brand-new entry signal before it can be bought again."""
    n_days, n_stk = C.shape
    cost = COSTS[market]
    if rf is None:
        rf = tbill_rate(cal).values if market == "US" else np.full(n_days, CASH_RATE_FLAT[market])
    max_pos, fresh, lb = PORTFOLIO["max_positions"], PORTFOLIO["fresh_days"], PORTFOLIO["rank_lookback"]

    fresh_entry = np.zeros_like(T, dtype=bool)
    fresh_entry[1:] = (T[1:] > 0) & (T[:-1] == 0)
    last_sig = np.full(n_stk, -10_000)
    mom = np.full_like(C, np.nan)
    mom[lb:] = C[lb:] / C[:-lb] - 1
    end_idx = np.array([cal.searchsorted(last_date[names[i]], side="right") - 1 for i in range(n_stk)])

    cash, pos, log = 1.0, {}, []
    equity, invested, n_held = np.zeros(n_days), np.zeros(n_days), np.zeros(n_days, dtype=int)

    def px_open(t, i):
        v = O[t, i]
        return v if not np.isnan(v) and v > 0 else C[t - 1, i]

    market_exited = set()

    def close_position(t, i, price, reason):
        nonlocal cash
        p = pos.pop(i)
        if reason == "market exit":
            market_exited.add(i)
        cash += p["shares"] * price * (1 - cost)
        log.append({"ticker": names[i], "entry_date": cal[p["entry_date"]].date(), "exit_date": cal[t].date(),
                    "reason": reason,
                    "return_pct": round((p["realised"] + p["shares"] * price * (1 - cost)) / p["invested"] * 100 - 100, 2)})

    for t in range(n_days):
        if t > 0:
            cash *= 1 + rf[t - 1] / 252
            last_sig[fresh_entry[t - 1]] = t - 1
            for i in list(pos):
                if t > end_idx[i]:
                    close_position(t, i, C[end_idx[i], i], "data ended")
                    continue
                if np.isnan(O[t, i]):
                    continue
                tgt, p, px = T[t - 1, i], pos[i], px_open(t, i)
                if stop is not None:
                    p["peak"] = max(p["peak"], C[t - 1, i])
                    if C[t - 1, i] < p["peak"] * (1 - stop):
                        close_position(t, i, px, "trailing stop")
                        continue
                if tgt == 0:
                    close_position(t, i, px, "exit signal")
                elif tgt < p["frac"] - 1e-9:          # partial sale (trim half, sell a third, ...)
                    sell = p["shares"] * (1 - tgt / p["frac"])
                    cash += sell * px * (1 - cost)
                    p["realised"] += sell * px * (1 - cost)
                    p["shares"] -= sell
                    p["frac"] = tgt
                elif tgt > p["frac"] + 1e-9:          # add back towards the target size
                    buy = min(p["base_shares"] * tgt - p["shares"], cash / (px * (1 + cost)))
                    if buy > 0:
                        cash -= buy * px * (1 + cost)
                        p["invested"] += buy * px * (1 + cost)
                        p["shares"] += buy
                    p["frac"] = tgt
            # portfolio-level risk rules (index exposure, position cap)
            E = 1.0 if expo is None else expo[t - 1]
            if expo is not None or cap is not None:
                if E == 0:
                    for i in list(pos):
                        if not np.isnan(O[t, i]):
                            close_position(t, i, px_open(t, i), "market exit")
                eq_now = cash + sum(p["shares"] * px_open(t, i) for i, p in pos.items())
                inv_now = sum(p["shares"] * px_open(t, i) for i, p in pos.items())
                if inv_now > E * eq_now + 1e-12 and inv_now > 0:
                    f = E * eq_now / inv_now
                    for i, p in pos.items():
                        sell = p["shares"] * (1 - f)
                        px = px_open(t, i)
                        cash += sell * px * (1 - cost)
                        p["realised"] += sell * px * (1 - cost)
                        p["shares"] -= sell
                        p["base_shares"] *= f
                if cap is not None:
                    for i, p in pos.items():
                        px = px_open(t, i)
                        if p["shares"] * px > cap * eq_now:
                            sell = p["shares"] - cap * eq_now / px
                            cash += sell * px * (1 - cost)
                            p["realised"] += sell * px * (1 - cost)
                            p["shares"] -= sell
                            p["base_shares"] = min(p["base_shares"], p["shares"] * 2)
            market_exited.difference_update([i for i in list(market_exited) if T[t - 1, i] == 0])
            free = max_pos - len(pos) if E > 0 else 0
            if free > 0:
                ok = (T[t - 1] > 0) & ((t - 1 - last_sig) < fresh) & ~np.isnan(O[t]) & (t <= end_idx)
                for i in market_exited:
                    if T[t - 1, i] > 0 and not np.isnan(O[t, i]) and t <= end_idx[i]:
                        ok[i] = True
                cand = [i for i in np.where(ok)[0] if i not in pos]
                if cand:
                    cand.sort(key=lambda i: -np.nan_to_num(mom[t - 1, i], nan=-9))
                    eq_open = cash + sum(p["shares"] * px_open(t, i) for i, p in pos.items())
                    room = E * eq_open - sum(p["shares"] * px_open(t, i) for i, p in pos.items())
                    for i in cand[:free]:
                        px = O[t, i]
                        slot = eq_open / max_pos
                        spend = min(slot * T[t - 1, i], cash / (1 + cost), max(room, 0))
                        room -= spend
                        if spend <= 0:
                            break
                        sh = spend / px
                        cash -= sh * px * (1 + cost)
                        pos[i] = {"shares": sh, "base_shares": slot / px, "frac": T[t - 1, i],
                                  "invested": sh * px * (1 + cost), "realised": 0.0, "entry_date": t,
                                  "peak": px}
                        market_exited.discard(i)
        val = sum(p["shares"] * C[t, i] for i, p in pos.items())
        equity[t] = cash + val
        invested[t] = val / equity[t]
        n_held[t] = len(pos)

    for i in list(pos):
        p = pos[i]
        log.append({"ticker": names[i], "entry_date": cal[p["entry_date"]].date(), "exit_date": "open",
                    "reason": "open",
                    "return_pct": round((p["realised"] + p["shares"] * C[-1, i]) / p["invested"] * 100 - 100, 2)})
    return {"equity": equity, "invested": invested, "positions": n_held, "trades": pd.DataFrame(log)}


def equal_weight_buy_hold(C_ffill: np.ndarray, C_raw: np.ndarray) -> np.ndarray:
    """Equal money in every stock that trades on day 0 of the window, then held (no rebalancing)."""
    live = ~np.isnan(C_raw[0])
    rel = C_ffill[:, live] / C_ffill[0, live]
    return np.nanmean(rel, axis=1)


def benchmark_curve(ticker: str, cal, folder=None) -> pd.Series | None:
    df = load(ticker) if folder is None else load(ticker, folder)
    if df is None:
        return None
    s = df["Close"].reindex(cal.union(df.index)).ffill().reindex(cal).dropna()
    return s / s.iloc[0]


# ---------------------------------------------------------------------------
# Full-period run used by run_all.py
# ---------------------------------------------------------------------------
def run(tickers: list[str], market: str, benchmarks: list[str], out: Path, label: str) -> pd.DataFrame:
    out.mkdir(parents=True, exist_ok=True)
    uni = load_universe(tickers)
    cal, names, O, C, C_raw, T, last = build_panel(uni, STRATEGY, TEST_START)
    r = simulate(cal, names, O, C, T, last, market)
    r["trades"].to_csv(out / "portfolio_trades.csv", index=False)
    pd.DataFrame({"equity": r["equity"], "invested_share": r["invested"], "positions": r["positions"]},
                 index=cal).to_csv(out / "portfolio_equity.csv")

    stats = {"Strategy portfolio": metrics(r["equity"], cal)}
    stats["Strategy portfolio"]["avg_share_invested"] = r["invested"].mean()
    stats["Strategy portfolio"]["trades"] = len(r["trades"])
    stats["Strategy portfolio"]["win_rate"] = (r["trades"].return_pct > 0).mean() if len(r["trades"]) else np.nan
    curves = {"Strategy portfolio": pd.Series(r["equity"], index=cal)}
    ew = equal_weight_buy_hold(C, C_raw)
    stats["Equal-weight buy & hold (same stocks)"] = metrics(ew, cal)
    curves["Equal-weight buy & hold (same stocks)"] = pd.Series(ew, index=cal)
    for b in benchmarks:
        s = benchmark_curve(b, cal)
        if s is not None:
            stats[b] = metrics(s.values, s.index)
            curves[b] = s
    table = pd.DataFrame(stats)
    table.to_csv(out / "portfolio_summary.csv")
    plot(curves, out / "portfolio_equity.png", f"{label}: rotation portfolio vs benchmarks")
    return table


def plot(curves: dict, path: Path, title: str):
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 6.5), dpi=140, sharex=True,
                                 gridspec_kw={"height_ratios": [3, 1.3]})
    styles = [dict(color=NAVY, lw=1.9), dict(color=GREEN, lw=1.2), dict(color=GREY, lw=1.2),
              dict(color=BLUE, lw=1.1, ls="--"), dict(color="#C00000", lw=1.1, ls=":")]
    for (name, s), st in zip(curves.items(), styles):
        a1.plot(s.index, s.values, label=name, **st)
        a2.plot(s.index, (s / s.cummax() - 1) * 100, **st)
    a1.set_yscale("log")
    a1.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:g}"))
    a1.set_ylabel("Growth of $1 (log scale)")
    a1.set_title(title, loc="left", fontsize=12)
    a1.legend(frameon=False, fontsize=8.5, loc="upper left")
    a2.set_ylabel("Drawdown (%)")
    for a in (a1, a2):
        for s in ("top", "right"):
            a.spines[s].set_visible(False)
        a.grid(alpha=0.25)
    plt.tight_layout()
    plt.savefig(path)
    plt.close()
