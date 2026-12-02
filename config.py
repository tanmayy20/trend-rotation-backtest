"""
All settings for the multi-stock test. The strategy rules are FROZEN here before running
on any new stock, so every result is out of sample relative to the Corning study.
"""

# ---------------------------------------------------------------------------
# Strategy rules (identical to the Corning backtest)
# ---------------------------------------------------------------------------
STRATEGY = dict(
    fast=5,               # 5-week EMA
    slow=20,              # 20-week EMA
    exit_line="slow_w",   # exit on a close below the 20-week EMA
    exit_check="daily",   # checked on every daily close
    trim_z=3.0,           # sell half when stretch above the 10-day EMA is >= 3 standard deviations
    reentry=True,         # re-enter on a weekly close back above the 20-week EMA while 5w > 20w
)

# Trading cost per unit traded (commission + slippage), by market
COSTS = {"US": 0.0010, "IN": 0.0025, "OTHER": 0.0015}

# ---------------------------------------------------------------------------
# Test period
# ---------------------------------------------------------------------------
DATA_START = "2008-01-01"     # extra history to warm up the 20-week EMA and 252-day z-score
TEST_START = "2010-01-01"     # results are measured from here
MIN_YEARS = 5                 # a stock needs at least this many years inside the test window

# ---------------------------------------------------------------------------
# Portfolio rotation
# ---------------------------------------------------------------------------
PORTFOLIO = dict(
    max_positions=10,         # 10 slots of 10% each
    fresh_days=5,             # only take signals that fired in the last 5 trading days
    rank_lookback=126,        # if more signals than free slots: rank by 6-month momentum
)

# Cash yield when not invested. US uses the 13-week T-bill (^IRX) from Yahoo;
# other markets use a flat annual rate.
CASH_RATE_FLAT = {"IN": 0.065, "OTHER": 0.03}

# ---------------------------------------------------------------------------
# Pre-registered pass criteria (written BEFORE seeing any multi-stock result)
# ---------------------------------------------------------------------------
PASS_CRITERIA = {
    "share of stocks with higher Sharpe than buy & hold": 0.60,
    "share of stocks with smaller max drawdown than buy & hold": 0.80,
    "portfolio Sharpe above benchmark": True,
    "portfolio max drawdown smaller than benchmark": True,
}

# ---------------------------------------------------------------------------
# Universes
# ---------------------------------------------------------------------------
SECTOR_CASE = {
    # Optical fibre, cable and connectivity across geographies (case study, not proof)
    "GLW": "Corning (US)",
    "PRY.MI": "Prysmian (Italy)",
    "COMM": "CommScope (US)",
    "5803.T": "Fujikura (Japan)",
    "5801.T": "Furukawa Electric (Japan)",
    "STLTECH.NS": "Sterlite Technologies (India)",
    "HFCL.NS": "HFCL (India)",
}

BENCHMARKS = {"US": ["SPY", "RSP"], "IN": ["^NSEI"]}   # RSP = equal-weight S&P 500 ETF

# ---------------------------------------------------------------------------
# Improvement round (improve.py) - PRE-REGISTERED before running
# ---------------------------------------------------------------------------
# Target: whipsaws (~40% of trades lasted <= 10 days and lost ~3.6% on average).
# Each variant changes the frozen STRATEGY above as shown. No variant is added later.
VARIANTS = {
    "V0 baseline (5/20w, daily exit)": {},
    "V1 weekly-close exit": dict(exit_check="weekly"),
    "V2 slower 10/30w": dict(fast=10, slow=30),
    "V3 market filter": dict(regime=True),          # enter only if the index is above its 40-week EMA
    "V4 rising 20w EMA": dict(slope_weeks=4),        # enter only if the slow EMA is higher than 4 weeks ago
    "V5 10/30w + weekly exit": dict(fast=10, slow=30, exit_check="weekly"),
    "V6 10/30w + market filter": dict(fast=10, slow=30, regime=True),
}
TRAIN = ("2010-01-01", "2017-12-31")
TEST = ("2018-01-01", None)                          # None = latest data
SELECTION_RULE = "highest average rotation-portfolio Sharpe across US and India in the TRAIN period"
TEST_PASS_RULE = ("in BOTH markets during TEST: portfolio Sharpe > equal-weight buy & hold of the same "
                  "stocks AND portfolio max drawdown smaller than that buy & hold")
REGIME_INDEX = {"US": "SPY", "IN": "^NSEI"}

# ---------------------------------------------------------------------------
# Stock-selection round (selection.py) - PRE-REGISTERED before running
# ---------------------------------------------------------------------------
# Filters are checked on the day of an entry / re-entry signal. Exits are unchanged.
SELECTION = dict(
    near_high=0.15,       # close within 15% of its 252-day closing high
    high_window=252,
    rs_window=126,        # 6-month return must beat the S&P 500's (SPY) 6-month return
    sector_ema_weeks=20,  # equal-weight sector index above its 20-week EMA
)
SELECTION_BASE = dict(regime=True)          # V3 market filter (winner of the improvement round)
SELECTION_PRIMARY = ("high", "rs", "sector")  # the hypothesis being tested: all three together
SELECTION_SETS = {
    "dev_sp500_2010": ("sp500", "2010-01-01", None),          # already-seen data: development only
    "val_sp400_2010": ("sp400", "2010-01-01", None),          # unseen universe (mid caps)
    "val_sp500_2000": ("sp500", "2000-01-01", "2009-12-31"),  # unseen period (dot-com crash, 2008)
}
SELECTION_PASS_RULE = ("in BOTH validation sets: portfolio Sharpe > equal-weight buy & hold of the same "
                       "stocks AND portfolio max drawdown smaller than that buy & hold")
LONG_DATA_START = "1998-01-01"

# ---------------------------------------------------------------------------
# Full system (full_system.py) - the trader's complete rules
# ---------------------------------------------------------------------------
FULL_SYSTEM = dict(
    position_cap=0.20,     # no stock above 20% of portfolio value (excess sold at next open)
    half_ema=21,           # S&P 500 close below its 21-day EMA -> max 50% invested
    cash_ema=50,           # S&P 500 close below its 50-day EMA -> 100% cash
    filters=("high", "rs", "sector"),
)
FULL_SETS = {
    "sp500_2010": ("sp500", "2010-01-01", None),
    "sp400_2010": ("sp400", "2010-01-01", None),
    "sp500_2000": ("sp500", "2000-01-01", "2009-12-31"),
    "sp600_2010": ("sp600", "2010-01-01", None),   # never used before: decides the verdict
}
FULL_VERDICT_SET = "sp600_2010"
FULL_PASS_RULE = ("on S&P 600 (never-seen data): full-system portfolio Sharpe > equal-weight buy & hold "
                  "of the same stocks AND max drawdown smaller than that buy & hold")

# ---------------------------------------------------------------------------
# Trailing stop round (stop_loss.py) - PRE-REGISTERED before running
# ---------------------------------------------------------------------------
# Minervini-style loss limit: sell when the close falls 8% below the highest close since the
# portfolio bought (the stop starts at entry price - 8% and only moves up). Checked on each
# daily close, sold at the next open. All other full-system rules are unchanged; the stop is
# added on top of the 20-week EMA exit (whichever comes first). After a stop, the stock needs
# a new entry signal before it can be bought again.
STOP = dict(primary=0.08, sensitivity=0.07)
STOP_SETS = dict(FULL_SETS, sp600_2000=("sp600", "2000-01-01", "2009-12-31"))
STOP_VERDICT_SET = "sp600_2000"   # small caps 2000-2009: the only US set no round has used
STOP_PASS_RULE = ("on S&P 600, 2000-2009 (never-seen data): full system + 8% trailing stop has portfolio "
                  "Sharpe > equal-weight buy & hold of the same stocks AND a smaller max drawdown")

# ---------------------------------------------------------------------------
# Tight-base breakout round (vcp.py) - rules written BEFORE running
# ---------------------------------------------------------------------------
# Price-only version of Minervini's SEPA entry. No earnings data (not available free).
VCP = dict(
    # Trend Template (all must hold on the breakout day)
    sma_fast=50, sma_mid=150, sma_slow=200,
    slow_rising_days=21,      # 200-day SMA higher than 1 month ago
    above_low=0.30,           # close at least 30% above its 52-week low
    near_high=0.25,           # close within 25% of its 52-week high
    # RS: 6-month return beats SPY (same proxy as before, for IBD's RS rating)
    # Tightness (the base before the breakout)
    base_days=15,             # base = the previous 15 trading days (3 weeks)
    max_depth=0.10,           # base high-to-low range no more than 10%
    contraction=0.75,         # avg daily range in base < 75% of the 50-day avg daily range
    volume_dryup=1.0,         # avg volume in base below its 50-day avg
    # Breakout
    breakout_volume=1.4,      # breakout-day volume at least 1.4x the 50-day avg
    # Exits (whichever first; sold at next open)
    stop=0.08,                # 8% trailing stop from the highest close since entry
    exit_sma=50,              # close below the 50-day SMA
)
VCP_PASS_RULE = ("exploratory (every US set has been seen before): primary beats equal-weight buy & hold of "
                 "the same stocks on BOTH Sharpe and max drawdown in at least 4 of the 5 sets")

# ---------------------------------------------------------------------------
# Two-stage exit round (exit_trail.py) - set before running
# ---------------------------------------------------------------------------
# Stage 1: 8% trailing stop / close below 50-day SMA (as in vcp.py).
# Stage 2: once the best close is this far above entry, exit on a close below the 10-day EMA.
# Primary uses the 40-week market filter, which beat the 21/50-day index rules in every round;
# the index-rules version is shown alongside.
EXIT_TRAIL = dict(primary=0.10, sensitivity=0.08)

# ---------------------------------------------------------------------------
# 21-day EMA trail + scale-out round (trim_trail.py) - set before running
# ---------------------------------------------------------------------------
# Stage 1 as before (8% trailing stop / 50-day SMA) until the best close is 10% above entry;
# then exit on a close below the 21-day EMA. Independently, sell a third of the remaining
# position each time the close reaches a new +15% step above entry (+15%, +30%, +45%, ...).
TRIM_TRAIL = dict(trail_after=0.10, trail_ema=21, trim_step=0.15, trim_frac=1 / 3)
