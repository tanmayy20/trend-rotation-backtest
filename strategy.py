"""
Strategy engine: 5/20-week EMA trend following with volatility-scaled profit taking.
Long only. Signals on closing prices; trades at the next day's open.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def prepare(df: pd.DataFrame, weekly_spans=(5, 10, 20, 30, 40)) -> dict:
    """Indicator arrays for one stock. Weekly EMAs are stamped on the last trading
    day of each week and carried forward, so nothing is used before the week closes."""
    ema = lambda s, n: s.ewm(span=n, adjust=False).mean()
    wk = df["Close"].groupby(df.index.to_period("W-FRI"))
    last_day = wk.apply(lambda s: s.index[-1])
    weekly = pd.Series(wk.last().values, index=last_day.values)
    D = {"index": df.index, "Open": df["Open"].values.astype(float),
         "Close": df["Close"].values.astype(float), "wkend": df.index.isin(weekly.index)}
    for n in weekly_spans:
        D[f"w{n}"] = ema(weekly, n).reindex(df.index).ffill().values
    ext = df["Close"] / ema(df["Close"], 10) - 1
    D["z"] = ((ext - ext.rolling(252).mean()) / ext.rolling(252).std()).values
    D["ext"] = ext.values
    return D


def market_regime(index_df: pd.DataFrame, dates: pd.DatetimeIndex, span: int = 40) -> np.ndarray:
    """True on days when the market index's last weekly close was above its 40-week EMA."""
    wk = index_df["Close"].groupby(index_df.index.to_period("W-FRI"))
    weekly = pd.Series(wk.last().values, index=wk.apply(lambda s: s.index[-1]).values)
    up = (weekly > weekly.ewm(span=span, adjust=False).mean()).astype(float)
    return up.reindex(dates.union(up.index)).ffill().reindex(dates).fillna(0).values.astype(bool)


def signals(D: dict, p: dict) -> tuple[np.ndarray, list]:
    """Target position (0, 0.5 or 1) decided at each close, plus an event label per day."""
    C, wkend, z = D["Close"], D["wkend"], D["z"]
    F, S = D[f"w{p['fast']}"], D[f"w{p['slow']}"]
    line = S if p["exit_line"] == "slow_w" else F
    n = len(C)
    regime = D.get("regime") if p.get("regime") else None
    lag = 5 * p.get("slope_weeks", 0)
    filt = [D[f"f_{f}"] for f in p.get("filters", ())]   # stock-selection filters (selection.py)
    target, events = np.zeros(n), [""] * n
    pos, armed, hug, prev_trend = 0.0, False, 0, None
    for t in range(n):
        if np.isnan(z[t]) or np.isnan(S[t]):
            if wkend[t] and not np.isnan(S[t]):
                prev_trend = F[t] > S[t]
            continue
        trend = F[t] > S[t]
        ev = []
        if wkend[t]:
            if prev_trend is not None and trend and not prev_trend:
                armed = True
            if prev_trend is not None and not trend and prev_trend:
                armed = False
                if pos > 0:
                    pos = 0.0
                    ev.append("exit")
            prev_trend = trend
        can_check = wkend[t] if p["exit_check"] == "weekly" else True
        if pos > 0 and can_check and C[t] < line[t]:
            pos = 0.0
            ev.append("exit")
            if not p["reentry"]:
                armed = False
        entry_ok = (regime is None or regime[t]) and (lag == 0 or (t >= lag and S[t] > S[t - lag])) \
            and all(fa[t] for fa in filt)
        if pos == 0 and armed and wkend[t] and C[t] > line[t] and trend and entry_ok:
            pos = 1.0
            ev.append("enter")
        if p["trim_z"] and pos > 0:
            hug = hug + 1 if abs(z[t]) <= 0.5 else 0
            if pos == 1.0 and z[t] >= p["trim_z"]:
                pos = 0.5
                ev.append("trim")
            elif pos == 0.5 and trend and C[t] > line[t] and hug >= 3:
                pos = 1.0
                ev.append("add")
        target[t] = pos
        events[t] = ",".join(ev)
    return target, events


def single_stock(D: dict, p: dict, cost: float, lo: int = 0) -> dict:
    """Run the strategy on one stock with share-based accounting from index lo."""
    target, events = signals(D, p)
    O, C = D["Open"], D["Close"]
    n = len(C) - lo
    cash, sh, hf = 1.0, 0.0, 0.0
    eq, held = np.ones(n), np.zeros(n)
    trades = 0
    for k in range(n):
        t = lo + k
        want = target[t - 1] if k > 0 else 0.0
        if want != hf:
            if hf == 0 and want > 0:
                trades += 1
            e_open = cash + sh * O[t]
            ns = want * e_open / O[t]
            tr = ns - sh
            cash -= tr * O[t] + abs(tr) * O[t] * cost
            sh, hf = ns, want
        eq[k] = cash + sh * C[t]
        held[k] = hf
    return {"equity": eq, "held": held, "trades": trades, "index": D["index"][lo:],
            "target": target, "events": events}


def metrics(eq: np.ndarray, idx, held: np.ndarray | None = None,
            cash_rate: np.ndarray | float = 0.0) -> dict:
    """Performance stats. cash_rate (annual, scalar or daily array) is earned on the
    uninvested share of equity."""
    eq = np.asarray(eq, float)
    ret = np.r_[0.0, np.diff(eq) / eq[:-1]]
    if held is not None:
        cr = np.broadcast_to(np.asarray(cash_rate, float), ret.shape)
        ret = ret + (1 - held) * cr / 252
    e = np.cumprod(1 + ret)
    yrs = (idx[-1] - idx[0]).days / 365.25
    vol = ret.std() * np.sqrt(252)
    dd = (e / np.maximum.accumulate(e) - 1).min()
    total = e[-1] - 1
    cagr = (1 + total) ** (1 / yrs) - 1 if total > -1 else -1
    expo = float(np.mean(held > 0)) if held is not None else 1.0
    inv_yrs = yrs * expo
    return {
        "total_return": total,
        "cagr": cagr,
        "volatility": vol,
        "sharpe": ret.mean() * 252 / vol if vol > 0 else np.nan,
        "max_drawdown": dd,
        "time_in_market": expo,
        "return_while_invested": (1 + total) ** (1 / inv_yrs) - 1 if inv_yrs > 0.25 and total > -1 else np.nan,
    }
