# Full system

- Rules: {'position_cap': 0.2, 'half_ema': 21, 'cash_ema': 50, 'filters': ('high', 'rs', 'sector')}
- Pass rule: on S&P 600 (never-seen data): full-system portfolio Sharpe > equal-weight buy & hold of the same stocks AND max drawdown smaller than that buy & hold

## sp500_2010

| | Full system (primary) | Full system without stock filters | Previous round (40-week filter + stock filters) | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|
| total_return | 309.8% | 625.1% | 2044.1% | 1298.6% | 776.0% |
| cagr | 8.7% | 12.4% | 19.9% | 16.9% | 13.7% |
| volatility | 13.1% | 14.9% | 20.0% | 17.9% | 17.1% |
| sharpe | 0.70 | 0.86 | 1.01 | 0.96 | 0.84 |
| max_drawdown | -30.7% | -25.4% | -25.4% | -34.5% | -33.7% |
| avg_share_invested | 58.1% | 59.0% | 90.6% | - | - |
| trades | 1774 | 1901 | 684 | - | - |
| win_rate | 40.9% | 40.7% | 38.9% | - | - |
| share_trades_le_10d | 50.5% | 51.9% | 20.5% | - | - |

- Sharpe above equal-weight buy & hold: **False**
- Max drawdown smaller than equal-weight buy & hold: **True**

## sp400_2010

| | Full system (primary) | Full system without stock filters | Previous round (40-week filter + stock filters) | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|
| total_return | 34.2% | 255.7% | 754.0% | 869.9% | 776.0% |
| cagr | 1.8% | 7.8% | 13.5% | 14.4% | 13.7% |
| volatility | 14.6% | 16.1% | 27.7% | 21.4% | 17.1% |
| sharpe | 0.19 | 0.55 | 0.59 | 0.74 | 0.84 |
| max_drawdown | -40.0% | -18.0% | -57.2% | -41.4% | -33.7% |
| avg_share_invested | 58.5% | 59.8% | 89.3% | - | - |
| trades | 1820 | 1983 | 795 | - | - |
| win_rate | 41.1% | 40.0% | 35.6% | - | - |
| share_trades_le_10d | 50.4% | 52.7% | 23.4% | - | - |

- Sharpe above equal-weight buy & hold: **False**
- Max drawdown smaller than equal-weight buy & hold: **True**

## sp500_2000

| | Full system (primary) | Full system without stock filters | Previous round (40-week filter + stock filters) | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|
| total_return | 153.8% | 109.6% | 295.4% | 213.1% | -8.7% |
| cagr | 9.8% | 7.7% | 14.7% | 12.1% | -0.9% |
| volatility | 12.6% | 14.4% | 17.3% | 21.7% | 22.4% |
| sharpe | 0.80 | 0.59 | 0.88 | 0.64 | 0.07 |
| max_drawdown | -26.2% | -28.6% | -26.9% | -49.7% | -55.2% |
| avg_share_invested | 48.4% | 49.1% | 66.1% | - | - |
| trades | 1035 | 1121 | 319 | - | - |
| win_rate | 41.9% | 42.7% | 34.5% | - | - |
| share_trades_le_10d | 54.1% | 56.6% | 23.2% | - | - |

- Sharpe above equal-weight buy & hold: **True**
- Max drawdown smaller than equal-weight buy & hold: **True**

## sp600_2010 (verdict set)

| | Full system (primary) | Full system without stock filters | Previous round (40-week filter + stock filters) | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|
| total_return | 318.2% | 395.4% | 563.2% | 539.2% | 776.0% |
| cagr | 8.8% | 9.9% | 11.8% | 11.6% | 13.7% |
| volatility | 17.0% | 18.7% | 24.5% | 21.9% | 17.1% |
| sharpe | 0.58 | 0.60 | 0.58 | 0.61 | 0.84 |
| max_drawdown | -24.3% | -42.6% | -34.2% | -41.4% | -33.7% |
| avg_share_invested | 58.6% | 59.2% | 89.4% | - | - |
| trades | 1825 | 2034 | 774 | - | - |
| win_rate | 40.4% | 39.8% | 35.1% | - | - |
| share_trades_le_10d | 49.9% | 53.4% | 19.8% | - | - |

- Sharpe above equal-weight buy & hold: **False**
- Max drawdown smaller than equal-weight buy & hold: **True**

## Verdict (sp600_2010): FAIL
