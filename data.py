"""
Universe lists and price downloads (Yahoo Finance via yfinance), cached to data/prices/.

Prices are split- and dividend-adjusted (auto_adjust=True), so buy & hold and the
strategy are both measured on a total-return basis.
"""
from __future__ import annotations

import io
import time
from pathlib import Path

import pandas as pd

from config import DATA_START

ROOT = Path(__file__).parent
PRICES = ROOT / "data" / "prices"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/120 Safari/537.36"}


# ---------------------------------------------------------------------------
# Universes
# ---------------------------------------------------------------------------
(ROOT / "data").mkdir(exist_ok=True)


def _get(url: str) -> str:
    import requests
    r = requests.get(url, headers=UA, timeout=30)
    r.raise_for_status()
    return r.text


def sp500_tickers() -> list[str]:
    """Current S&P 500 members from Wikipedia (note: survivorship bias, see README)."""
    cache = ROOT / "data" / "sp500_constituents.csv"
    try:
        html = _get("https://en.wikipedia.org/wiki/List_of_S%26P_500_companies")
        tbl = pd.read_html(io.StringIO(html))[0]
        tbl.to_csv(cache, index=False)
    except Exception as e:  # fall back to the last saved list
        if not cache.exists():
            raise SystemExit(f"Could not download the S&P 500 list ({e}). Save it as {cache}.")
        tbl = pd.read_csv(cache)
    return sorted(tbl["Symbol"].astype(str).str.replace(".", "-", regex=False).tolist())


def nifty_tickers() -> list[str]:
    """Nifty 100 from NSE; falls back to the Nifty 50 table on Wikipedia."""
    cache = ROOT / "data" / "nifty_constituents.csv"
    try:
        csv = _get("https://archives.nseindia.com/content/indices/ind_nifty100list.csv")
        tbl = pd.read_csv(io.StringIO(csv))
        syms = tbl["Symbol"]
    except Exception:
        try:
            html = _get("https://en.wikipedia.org/wiki/NIFTY_50")
            tables = pd.read_html(io.StringIO(html))
            tbl = next(t for t in tables if "Symbol" in t.columns)
            syms = tbl["Symbol"]
        except Exception as e:
            if not cache.exists():
                raise SystemExit(f"Could not download the Nifty list ({e}). Save it as {cache}.")
            return pd.read_csv(cache)["ticker"].tolist()
    out = sorted(s.strip() + ".NS" for s in syms.astype(str))
    pd.DataFrame({"ticker": out}).to_csv(cache, index=False)
    return out


def market_of(ticker: str) -> str:
    if ticker.endswith((".NS", ".BO")) or ticker == "^NSEI":
        return "IN"
    if ticker.startswith("^") or "." not in ticker:
        return "US"
    return "OTHER"


def sp400_tickers() -> list[str]:
    return _wiki_index("400")


def sp600_tickers() -> list[str]:
    return _wiki_index("600")


def _wiki_index(n: str) -> list[str]:
    """Current S&P 400 / 600 members from Wikipedia, with GICS sectors cached."""
    cache = ROOT / "data" / f"sp{n}_constituents.csv"
    try:
        html = _get(f"https://en.wikipedia.org/wiki/List_of_S%26P_{n}_companies")
        tables = pd.read_html(io.StringIO(html))
        tbl = next(t for t in tables if any("Symbol" in str(c) for c in t.columns)
                   and any("Sector" in str(c) for c in t.columns))
        tbl.to_csv(cache, index=False)
    except Exception as e:
        if not cache.exists():
            raise SystemExit(f"Could not download the S&P {n} list ({e}). Save it as {cache}.")
        tbl = pd.read_csv(cache)
    sym = next(c for c in tbl.columns if "Symbol" in str(c))
    return sorted(tbl[sym].astype(str).str.replace(".", "-", regex=False).tolist())


def sectors(universe: str) -> dict[str, str]:
    """ticker -> GICS sector from the cached constituents file."""
    f = ROOT / "data" / f"{universe}_constituents.csv"
    tbl = pd.read_csv(f)
    sym = next(c for c in tbl.columns if "Symbol" in str(c))
    sec = next(c for c in tbl.columns if "Sector" in str(c))
    return dict(zip(tbl[sym].astype(str).str.replace(".", "-", regex=False), tbl[sec].astype(str)))


# ---------------------------------------------------------------------------
# Prices
# ---------------------------------------------------------------------------
def _path(t: str, folder: Path = PRICES) -> Path:
    return folder / f"{t.replace('^', '_')}.csv"


def download(tickers: list[str], refresh: bool = False, batch: int = 50,
             start: str = DATA_START, folder: Path = PRICES) -> None:
    import yfinance as yf
    folder.mkdir(parents=True, exist_ok=True)
    todo = [t for t in tickers if refresh or not _path(t, folder).exists()]
    if not todo:
        return
    print(f"Downloading {len(todo)} tickers from Yahoo Finance...")
    for i in range(0, len(todo), batch):
        chunk = todo[i:i + batch]
        for attempt in range(3):
            try:
                df = yf.download(chunk, start=start, auto_adjust=True, group_by="ticker",
                                 progress=False, threads=True)
                break
            except Exception as e:
                print(f"  retry {attempt + 1} after error: {e}")
                time.sleep(10)
        else:
            continue
        for t in chunk:
            try:
                sub = df[t] if isinstance(df.columns, pd.MultiIndex) else df
                sub = sub[["Open", "High", "Low", "Close", "Volume"]].dropna(subset=["Open", "Close"])
                if len(sub):
                    sub.to_csv(_path(t, folder))
            except KeyError:
                pass
        print(f"  {min(i + batch, len(todo))}/{len(todo)}")
        time.sleep(1)


def load(ticker: str, folder: Path = PRICES) -> pd.DataFrame | None:
    p = _path(ticker, folder)
    if not p.exists():
        return None
    df = pd.read_csv(p, index_col=0, parse_dates=True)
    df = df[(df["Open"] > 0) & (df["Close"] > 0)]
    return df if len(df) > 300 else None


def tbill_rate(index: pd.DatetimeIndex, folder: Path = PRICES) -> pd.Series:
    """Daily 13-week T-bill yield (annual, decimal), aligned to index."""
    df = load("^IRX", folder)
    if df is None:
        return pd.Series(0.0, index=index)
    r = (df["Close"] / 100).reindex(index.union(df.index)).ffill().reindex(index)
    return r.fillna(0.0)
