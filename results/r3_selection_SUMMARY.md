# Stock-selection round

- Filters (pre-registered): {'near_high': 0.15, 'high_window': 252, 'rs_window': 126, 'sector_ema_weeks': 20}
- Primary hypothesis: base strategy + market filter + ('high', 'rs', 'sector')
- Pass rule: in BOTH validation sets: portfolio Sharpe > equal-weight buy & hold of the same stocks AND portfolio max drawdown smaller than that buy & hold

## dev_sp500_2010

| | Base: strategy + market filter | + near 52-week high | + relative strength | + sector uptrend | + all three filters (primary) | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|---|---|
| total_return | 909.7% | 1324.3% | 1928.8% | 1285.9% | 2020.0% | 1296.2% | 776.0% |
| cagr | 14.7% | 17.0% | 19.5% | 16.8% | 19.8% | 16.9% | 13.7% |
| volatility | 20.1% | 19.9% | 21.2% | 20.6% | 20.0% | 17.9% | 17.1% |
| sharpe | 0.78 | 0.89 | 0.95 | 0.86 | 1.00 | 0.96 | 0.84 |
| max_drawdown | -27.7% | -24.6% | -23.1% | -27.2% | -25.4% | -34.5% | -33.7% |
| avg_share_invested | 89.5% | 89.6% | 90.2% | 90.1% | 90.4% | - | - |
| trades | 933 | 833 | 771 | 931 | 685 | - | - |
| win_rate | 32.9% | 34.8% | 37.2% | 33.9% | 38.7% | - | - |
| share_trades_le_10d | 31.0% | 27.3% | 24.0% | 31.6% | 20.3% | - | - |

- Primary Sharpe above equal-weight buy & hold: **True**
- Primary max drawdown smaller than equal-weight buy & hold: **True**

## val_sp400_2010

| | Base: strategy + market filter | + near 52-week high | + relative strength | + sector uptrend | + all three filters (primary) | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|---|---|
| total_return | 1602.1% | 632.7% | 1548.0% | 711.3% | 754.0% | 869.9% | 776.0% |
| cagr | 18.3% | 12.5% | 18.0% | 13.2% | 13.5% | 14.4% | 13.7% |
| volatility | 22.9% | 29.5% | 22.3% | 21.9% | 27.7% | 21.4% | 17.1% |
| sharpe | 0.85 | 0.54 | 0.86 | 0.68 | 0.59 | 0.74 | 0.84 |
| max_drawdown | -33.6% | -55.3% | -37.2% | -33.8% | -57.2% | -41.4% | -33.7% |
| avg_share_invested | 89.7% | 90.0% | 89.5% | 89.6% | 89.3% | - | - |
| trades | 1011 | 942 | 885 | 989 | 795 | - | - |
| win_rate | 32.9% | 33.5% | 34.2% | 31.9% | 35.6% | - | - |
| share_trades_le_10d | 33.5% | 28.9% | 29.0% | 32.8% | 23.4% | - | - |

- Primary Sharpe above equal-weight buy & hold: **False**
- Primary max drawdown smaller than equal-weight buy & hold: **False**

## val_sp500_2000

| | Base: strategy + market filter | + near 52-week high | + relative strength | + sector uptrend | + all three filters (primary) | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|---|---|
| total_return | 363.4% | 460.5% | 316.6% | 382.8% | 295.4% | 213.1% | -8.7% |
| cagr | 16.6% | 18.8% | 15.4% | 17.1% | 14.7% | 12.1% | -0.9% |
| volatility | 19.3% | 18.0% | 19.1% | 19.3% | 17.3% | 21.7% | 22.4% |
| sharpe | 0.89 | 1.05 | 0.85 | 0.91 | 0.88 | 0.64 | 0.07 |
| max_drawdown | -33.5% | -31.5% | -30.5% | -42.0% | -26.9% | -49.7% | -55.2% |
| avg_share_invested | 66.9% | 66.0% | 65.9% | 66.6% | 66.1% | - | - |
| trades | 440 | 355 | 377 | 399 | 319 | - | - |
| win_rate | 31.6% | 30.7% | 31.3% | 30.1% | 34.5% | - | - |
| share_trades_le_10d | 35.5% | 30.1% | 29.7% | 31.6% | 23.2% | - | - |

- Primary Sharpe above equal-weight buy & hold: **True**
- Primary max drawdown smaller than equal-weight buy & hold: **True**

## Verdict (validation sets only): FAIL
