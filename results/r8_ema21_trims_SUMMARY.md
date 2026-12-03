# 21-day EMA trail + scale-out round

- Exit: {'trail_after': 0.1, 'trail_ema': 21, 'trim_step': 0.15, 'trim_frac': 0.3333333333333333}
- Entry: {'sma_fast': 50, 'sma_mid': 150, 'sma_slow': 200, 'slow_rising_days': 21, 'above_low': 0.3, 'near_high': 0.25, 'base_days': 15, 'max_depth': 0.1, 'contraction': 0.75, 'volume_dryup': 1.0, 'breakout_volume': 1.4, 'stop': 0.08, 'exit_sma': 50}
- Pass rule: exploratory (every US set has been seen before): primary beats equal-weight buy & hold of the same stocks on BOTH Sharpe and max drawdown in at least 4 of the 5 sets

## sp500_2010

| | 21-day EMA trail + sell 1/3 every +15% (primary) | 21-day EMA trail, no selling | Your index rules, 21-day EMA trail + sell 1/3 | 10-day EMA trail (last round) | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|---|
| total_return | 174.6% | 173.9% | 85.1% | 194.2% | 1298.6% | 776.0% |
| cagr | 6.2% | 6.1% | 3.7% | 6.6% | 16.9% | 13.7% |
| volatility | 8.0% | 8.5% | 6.6% | 8.0% | 17.9% | 17.1% |
| sharpe | 0.79 | 0.75 | 0.58 | 0.84 | 0.96 | 0.84 |
| max_drawdown | -14.4% | -15.4% | -17.6% | -14.9% | -34.5% | -33.7% |
| avg_share_invested | 41.2% | 42.8% | 33.6% | 40.6% | - | - |
| trades | 570 | 570 | 940 | 590 | - | - |
| win_rate | 44.2% | 44.2% | 42.7% | 44.4% | - | - |
| avg_win | 9.1% | 9.2% | 5.2% | 9.4% | - | - |
| avg_loss | -4.4% | -4.4% | -3.0% | -4.5% | - | - |
| best_trade | 43.3% | 86.1% | 43.3% | 86.0% | - | - |
| share_trades_over_20pct | 4.0% | 4.2% | 1.8% | 3.4% | - | - |

- Beats equal-weight buy & hold on Sharpe AND drawdown: **False**

## sp400_2010

| | 21-day EMA trail + sell 1/3 every +15% (primary) | 21-day EMA trail, no selling | Your index rules, 21-day EMA trail + sell 1/3 | 10-day EMA trail (last round) | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|---|
| total_return | 90.6% | 96.5% | 59.5% | 49.2% | 869.9% | 776.0% |
| cagr | 3.9% | 4.1% | 2.8% | 2.4% | 14.4% | 13.7% |
| volatility | 7.4% | 7.9% | 6.4% | 7.2% | 21.4% | 17.1% |
| sharpe | 0.55 | 0.55 | 0.47 | 0.36 | 0.74 | 0.84 |
| max_drawdown | -16.9% | -17.1% | -21.5% | -19.8% | -41.4% | -33.7% |
| avg_share_invested | 30.6% | 32.4% | 26.0% | 28.5% | - | - |
| trades | 483 | 483 | 723 | 504 | - | - |
| win_rate | 38.3% | 38.3% | 41.6% | 38.5% | - | - |
| avg_win | 10.9% | 11.2% | 6.3% | 9.4% | - | - |
| avg_loss | -5.1% | -5.1% | -3.7% | -5.1% | - | - |
| best_trade | 42.0% | 84.4% | 34.5% | 52.2% | - | - |
| share_trades_over_20pct | 6.0% | 6.0% | 1.9% | 2.8% | - | - |

- Beats equal-weight buy & hold on Sharpe AND drawdown: **False**

## sp500_2000

| | 21-day EMA trail + sell 1/3 every +15% (primary) | 21-day EMA trail, no selling | Your index rules, 21-day EMA trail + sell 1/3 | 10-day EMA trail (last round) | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|---|
| total_return | 102.0% | 104.5% | 66.9% | 95.5% | 213.1% | -8.7% |
| cagr | 7.3% | 7.4% | 5.3% | 6.9% | 12.1% | -0.9% |
| volatility | 6.4% | 7.0% | 5.6% | 6.4% | 21.7% | 22.4% |
| sharpe | 1.13 | 1.07 | 0.95 | 1.09 | 0.64 | 0.07 |
| max_drawdown | -7.4% | -7.8% | -8.5% | -7.1% | -49.7% | -55.2% |
| avg_share_invested | 26.3% | 27.7% | 22.3% | 25.3% | - | - |
| trades | 234 | 234 | 483 | 250 | - | - |
| win_rate | 49.6% | 49.1% | 47.2% | 51.2% | - | - |
| avg_win | 9.2% | 9.4% | 4.9% | 8.4% | - | - |
| avg_loss | -4.4% | -4.4% | -3.1% | -4.6% | - | - |
| best_trade | 39.9% | 54.4% | 41.4% | 34.5% | - | - |
| share_trades_over_20pct | 4.3% | 5.1% | 1.2% | 2.0% | - | - |

- Beats equal-weight buy & hold on Sharpe AND drawdown: **True**

## sp600_2010

| | 21-day EMA trail + sell 1/3 every +15% (primary) | 21-day EMA trail, no selling | Your index rules, 21-day EMA trail + sell 1/3 | 10-day EMA trail (last round) | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|---|
| total_return | 13.2% | 8.6% | -10.3% | 24.8% | 539.2% | 776.0% |
| cagr | 0.7% | 0.5% | -0.6% | 1.3% | 11.6% | 13.7% |
| volatility | 8.4% | 9.1% | 7.2% | 8.5% | 21.9% | 17.1% |
| sharpe | 0.13 | 0.10 | -0.05 | 0.20 | 0.61 | 0.84 |
| max_drawdown | -22.2% | -21.8% | -24.4% | -19.9% | -41.4% | -33.7% |
| avg_share_invested | 33.8% | 36.1% | 28.2% | 33.2% | - | - |
| trades | 630 | 630 | 971 | 651 | - | - |
| win_rate | 33.2% | 33.0% | 36.6% | 34.7% | - | - |
| avg_win | 11.5% | 11.3% | 6.7% | 11.2% | - | - |
| avg_loss | -5.7% | -5.7% | -4.3% | -5.7% | - | - |
| best_trade | 48.0% | 91.9% | 46.1% | 52.4% | - | - |
| share_trades_over_20pct | 4.8% | 4.6% | 2.5% | 4.3% | - | - |

- Beats equal-weight buy & hold on Sharpe AND drawdown: **False**

## sp600_2000

| | 21-day EMA trail + sell 1/3 every +15% (primary) | 21-day EMA trail, no selling | Your index rules, 21-day EMA trail + sell 1/3 | 10-day EMA trail (last round) | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|---|
| total_return | 105.3% | 137.6% | 81.8% | 134.0% | 230.1% | -8.7% |
| cagr | 7.5% | 9.0% | 6.2% | 8.9% | 12.7% | -0.9% |
| volatility | 6.4% | 8.2% | 5.9% | 7.4% | 22.7% | 22.4% |
| sharpe | 1.15 | 1.09 | 1.05 | 1.18 | 0.64 | 0.07 |
| max_drawdown | -7.5% | -11.5% | -9.1% | -10.7% | -57.1% | -55.2% |
| avg_share_invested | 21.9% | 24.4% | 20.1% | 21.4% | - | - |
| trades | 242 | 242 | 445 | 256 | - | - |
| win_rate | 38.4% | 38.0% | 43.1% | 41.4% | - | - |
| avg_win | 13.8% | 16.1% | 7.3% | 14.0% | - | - |
| avg_loss | -5.0% | -5.0% | -3.8% | -5.1% | - | - |
| best_trade | 59.9% | 262.9% | 71.5% | 279.2% | - | - |
| share_trades_over_20pct | 7.9% | 5.8% | 2.9% | 4.7% | - | - |

- Beats equal-weight buy & hold on Sharpe AND drawdown: **True**

## Verdict: FAIL (2 of 5 sets)
