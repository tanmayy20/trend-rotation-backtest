# Tight-base breakout round

- Rules: {'sma_fast': 50, 'sma_mid': 150, 'sma_slow': 200, 'slow_rising_days': 21, 'above_low': 0.3, 'near_high': 0.25, 'base_days': 15, 'max_depth': 0.1, 'contraction': 0.75, 'volume_dryup': 1.0, 'breakout_volume': 1.4, 'stop': 0.08, 'exit_sma': 50}
- Pass rule: exploratory (every US set has been seen before): primary beats equal-weight buy & hold of the same stocks on BOTH Sharpe and max drawdown in at least 4 of the 5 sets

## sp500_2010

| | Tight-base breakout + your index rules (primary) | Tight-base breakout + 40-week market filter | Breakout without tightness + your index rules | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|
| total_return | 98.6% | 195.6% | 283.8% | 1298.6% | 776.0% |
| cagr | 4.1% | 6.6% | 8.3% | 16.9% | 13.7% |
| volatility | 7.2% | 9.1% | 13.6% | 17.9% | 17.1% |
| sharpe | 0.60 | 0.75 | 0.66 | 0.96 | 0.84 |
| max_drawdown | -16.8% | -14.2% | -20.7% | -34.5% | -33.7% |
| avg_share_invested | 36.4% | 47.0% | 61.1% | - | - |
| trades | 946 | 534 | 2100 | - | - |
| win_rate | 42.2% | 43.8% | 41.5% | - | - |
| avg_win | 5.6% | 10.0% | 6.5% | - | - |
| avg_loss | -2.9% | -4.4% | -3.4% | - | - |
| avg_trade_return | 0.6% | 1.9% | 0.7% | - | - |
| share_trades_le_10d | 37.6% | 9.9% | 49.6% | - | - |

- Beats equal-weight buy & hold on Sharpe AND drawdown: **False**

## sp400_2010

| | Tight-base breakout + your index rules (primary) | Tight-base breakout + 40-week market filter | Breakout without tightness + your index rules | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|
| total_return | 37.4% | 72.7% | 64.3% | 869.9% | 776.0% |
| cagr | 1.9% | 3.3% | 3.0% | 14.4% | 13.7% |
| volatility | 6.9% | 8.4% | 15.0% | 21.4% | 17.1% |
| sharpe | 0.31 | 0.43 | 0.27 | 0.74 | 0.84 |
| max_drawdown | -23.9% | -20.3% | -24.8% | -41.4% | -33.7% |
| avg_share_invested | 28.6% | 35.1% | 60.5% | - | - |
| trades | 735 | 464 | 2199 | - | - |
| win_rate | 40.1% | 35.6% | 41.5% | - | - |
| avg_win | 6.2% | 11.7% | 6.4% | - | - |
| avg_loss | -3.8% | -5.0% | -4.1% | - | - |
| avg_trade_return | 0.2% | 0.9% | 0.3% | - | - |
| share_trades_le_10d | 36.3% | 14.2% | 49.6% | - | - |

- Beats equal-weight buy & hold on Sharpe AND drawdown: **False**

## sp500_2000

| | Tight-base breakout + your index rules (primary) | Tight-base breakout + 40-week market filter | Breakout without tightness + your index rules | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|
| total_return | 58.5% | 92.9% | 92.4% | 213.1% | -8.7% |
| cagr | 4.7% | 6.8% | 6.8% | 12.1% | -0.9% |
| volatility | 6.3% | 7.3% | 11.6% | 21.7% | 22.4% |
| sharpe | 0.77 | 0.93 | 0.62 | 0.64 | 0.07 |
| max_drawdown | -8.5% | -8.3% | -21.0% | -49.7% | -55.2% |
| avg_share_invested | 25.3% | 30.8% | 46.5% | - | - |
| trades | 488 | 223 | 1142 | - | - |
| win_rate | 45.7% | 45.7% | 44.7% | - | - |
| avg_win | 5.0% | 10.7% | 5.7% | - | - |
| avg_loss | -3.1% | -4.3% | -3.7% | - | - |
| avg_trade_return | 0.6% | 2.5% | 0.5% | - | - |
| share_trades_le_10d | 42.2% | 11.7% | 52.3% | - | - |

- Beats equal-weight buy & hold on Sharpe AND drawdown: **True**

## sp600_2010

| | Tight-base breakout + your index rules (primary) | Tight-base breakout + 40-week market filter | Breakout without tightness + your index rules | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|
| total_return | -21.6% | 6.1% | 23.3% | 539.2% | 776.0% |
| cagr | -1.4% | 0.3% | 1.2% | 11.6% | 13.7% |
| volatility | 8.0% | 9.6% | 16.2% | 21.9% | 17.1% |
| sharpe | -0.14 | 0.08 | 0.16 | 0.61 | 0.84 |
| max_drawdown | -30.5% | -22.5% | -51.9% | -41.4% | -33.7% |
| avg_share_invested | 31.6% | 39.4% | 62.3% | - | - |
| trades | 992 | 615 | 2504 | - | - |
| win_rate | 35.9% | 32.5% | 39.8% | - | - |
| avg_win | 6.6% | 11.7% | 7.4% | - | - |
| avg_loss | -4.3% | -5.7% | -4.7% | - | - |
| avg_trade_return | -0.4% | -0.0% | 0.1% | - | - |
| share_trades_le_10d | 44.9% | 20.2% | 51.6% | - | - |

- Beats equal-weight buy & hold on Sharpe AND drawdown: **False**

## sp600_2000

| | Tight-base breakout + your index rules (primary) | Tight-base breakout + 40-week market filter | Breakout without tightness + your index rules | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|
| total_return | 113.0% | 131.7% | 31.7% | 230.1% | -8.7% |
| cagr | 7.9% | 8.8% | 2.8% | 12.7% | -0.9% |
| volatility | 6.9% | 7.9% | 12.9% | 22.7% | 22.4% |
| sharpe | 1.13 | 1.11 | 0.28 | 0.64 | 0.07 |
| max_drawdown | -9.8% | -9.0% | -42.4% | -57.1% | -55.2% |
| avg_share_invested | 23.8% | 27.1% | 46.9% | - | - |
| trades | 466 | 234 | 1294 | - | - |
| win_rate | 44.0% | 38.9% | 39.8% | - | - |
| avg_win | 7.6% | 15.6% | 7.2% | - | - |
| avg_loss | -3.7% | -5.1% | -4.5% | - | - |
| avg_trade_return | 1.3% | 3.0% | 0.1% | - | - |
| share_trades_le_10d | 44.6% | 17.5% | 57.7% | - | - |

- Beats equal-weight buy & hold on Sharpe AND drawdown: **True**

## Verdict: FAIL (2 of 5 sets)
