# Trailing stop round

- Stop: {'primary': 0.08, 'sensitivity': 0.07}
- Pass rule: on S&P 600, 2000-2009 (never-seen data): full system + 8% trailing stop has portfolio Sharpe > equal-weight buy & hold of the same stocks AND a smaller max drawdown

## sp500_2010

| | Full system + 8% trailing stop (primary) | Full system + 7% trailing stop | Full system, no stop (last round) | Previous round + 8% trailing stop | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|---|
| total_return | 198.0% | 298.3% | 308.8% | 948.2% | 1298.6% | 776.0% |
| cagr | 6.7% | 8.5% | 8.7% | 14.9% | 16.9% | 13.7% |
| volatility | 12.1% | 12.0% | 13.1% | 15.7% | 17.9% | 17.1% |
| sharpe | 0.59 | 0.74 | 0.70 | 0.96 | 0.96 | 0.84 |
| max_drawdown | -21.4% | -22.0% | -30.7% | -21.3% | -34.5% | -33.7% |
| avg_share_invested | 59.8% | 60.2% | 58.1% | 88.8% | - | - |
| trades | 2021 | 2133 | 1774 | 1150 | - | - |
| win_rate | 40.8% | 41.5% | 40.8% | 38.1% | - | - |
| avg_trade_return | 0.4% | 0.6% | 0.7% | 1.9% | - | - |
| share_exits_by_stop | 24.8% | 30.3% | 0.0% | 65.1% | - | - |
| share_trades_le_10d | 49.9% | 49.9% | 50.6% | 25.7% | - | - |

- Sharpe above equal-weight buy & hold: **False**
- Max drawdown smaller than equal-weight buy & hold: **True**

## sp400_2010

| | Full system + 8% trailing stop (primary) | Full system + 7% trailing stop | Full system, no stop (last round) | Previous round + 8% trailing stop | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|---|
| total_return | 149.1% | 80.6% | 23.9% | 285.8% | 869.9% | 776.0% |
| cagr | 5.5% | 3.6% | 1.3% | 8.3% | 14.4% | 13.7% |
| volatility | 13.6% | 13.7% | 14.5% | 16.8% | 21.4% | 17.1% |
| sharpe | 0.47 | 0.32 | 0.16 | 0.56 | 0.74 | 0.84 |
| max_drawdown | -25.3% | -28.3% | -40.1% | -38.8% | -41.4% | -33.7% |
| avg_share_invested | 59.8% | 60.6% | 58.4% | 86.6% | - | - |
| trades | 2118 | 2281 | 1830 | 1325 | - | - |
| win_rate | 40.9% | 40.1% | 40.7% | 37.5% | - | - |
| avg_trade_return | 0.3% | 0.2% | -0.0% | 0.9% | - | - |
| share_exits_by_stop | 29.6% | 36.6% | 0.0% | 71.2% | - | - |
| share_trades_le_10d | 50.3% | 51.6% | 50.8% | 26.6% | - | - |

- Sharpe above equal-weight buy & hold: **False**
- Max drawdown smaller than equal-weight buy & hold: **True**

## sp500_2000

| | Full system + 8% trailing stop (primary) | Full system + 7% trailing stop | Full system, no stop (last round) | Previous round + 8% trailing stop | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|---|
| total_return | 56.2% | 51.2% | 145.7% | 32.3% | 213.1% | -8.7% |
| cagr | 4.6% | 4.2% | 9.4% | 2.8% | 12.1% | -0.9% |
| volatility | 11.1% | 11.0% | 12.6% | 12.8% | 21.7% | 22.4% |
| sharpe | 0.46 | 0.43 | 0.78 | 0.28 | 0.64 | 0.07 |
| max_drawdown | -23.1% | -23.2% | -26.0% | -33.3% | -49.7% | -55.2% |
| avg_share_invested | 48.6% | 48.3% | 48.4% | 61.3% | - | - |
| trades | 1175 | 1231 | 1035 | 543 | - | - |
| win_rate | 42.5% | 41.8% | 42.0% | 34.8% | - | - |
| avg_trade_return | 0.3% | 0.3% | 0.8% | 0.4% | - | - |
| share_exits_by_stop | 20.9% | 26.1% | 0.0% | 65.7% | - | - |
| share_trades_le_10d | 55.3% | 55.8% | 54.1% | 34.3% | - | - |

- Sharpe above equal-weight buy & hold: **False**
- Max drawdown smaller than equal-weight buy & hold: **True**

## sp600_2010

| | Full system + 8% trailing stop (primary) | Full system + 7% trailing stop | Full system, no stop (last round) | Previous round + 8% trailing stop | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|---|
| total_return | 283.4% | 261.4% | 299.1% | 647.4% | 539.2% | 776.0% |
| cagr | 8.3% | 7.9% | 8.5% | 12.6% | 11.6% | 13.7% |
| volatility | 15.7% | 15.5% | 17.0% | 18.5% | 21.9% | 17.1% |
| sharpe | 0.58 | 0.57 | 0.57 | 0.74 | 0.61 | 0.84 |
| max_drawdown | -25.7% | -36.7% | -24.3% | -31.4% | -41.4% | -33.7% |
| avg_share_invested | 60.8% | 61.7% | 58.6% | 86.1% | - | - |
| trades | 2373 | 2506 | 1824 | 1553 | - | - |
| win_rate | 39.8% | 40.4% | 40.4% | 35.6% | - | - |
| avg_trade_return | 0.5% | 0.5% | 0.5% | 1.2% | - | - |
| share_exits_by_stop | 36.2% | 42.5% | 0.0% | 75.0% | - | - |
| share_trades_le_10d | 51.4% | 53.2% | 49.9% | 30.1% | - | - |

- Sharpe above equal-weight buy & hold: **False**
- Max drawdown smaller than equal-weight buy & hold: **True**

## sp600_2000 (verdict set)

| | Full system + 8% trailing stop (primary) | Full system + 7% trailing stop | Full system, no stop (last round) | Previous round + 8% trailing stop | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|---|
| total_return | 123.0% | 130.5% | 464.8% | 197.7% | 230.1% | -8.7% |
| cagr | 8.4% | 8.7% | 18.9% | 11.5% | 12.7% | -0.9% |
| volatility | 13.2% | 12.9% | 14.7% | 15.2% | 22.7% | 22.4% |
| sharpe | 0.68 | 0.71 | 1.26 | 0.79 | 0.64 | 0.07 |
| max_drawdown | -38.0% | -32.7% | -27.8% | -35.8% | -57.1% | -55.2% |
| avg_share_invested | 48.5% | 48.4% | 47.4% | 59.6% | - | - |
| trades | 1327 | 1386 | 1082 | 686 | - | - |
| win_rate | 43.3% | 42.8% | 46.5% | 36.4% | - | - |
| avg_trade_return | 0.7% | 0.6% | 1.6% | 1.6% | - | - |
| share_exits_by_stop | 28.3% | 32.8% | 0.0% | 76.5% | - | - |
| share_trades_le_10d | 58.2% | 58.8% | 56.3% | 34.5% | - | - |

- Sharpe above equal-weight buy & hold: **True**
- Max drawdown smaller than equal-weight buy & hold: **True**

## Verdict (sp600_2000): PASS
