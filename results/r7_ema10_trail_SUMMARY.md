# Two-stage exit round

- Exit: {'primary': 0.1, 'sensitivity': 0.08}
- Entry: {'sma_fast': 50, 'sma_mid': 150, 'sma_slow': 200, 'slow_rising_days': 21, 'above_low': 0.3, 'near_high': 0.25, 'base_days': 15, 'max_depth': 0.1, 'contraction': 0.75, 'volume_dryup': 1.0, 'breakout_volume': 1.4, 'stop': 0.08, 'exit_sma': 50}
- Pass rule: exploratory (every US set has been seen before): primary beats equal-weight buy & hold of the same stocks on BOTH Sharpe and max drawdown in at least 4 of the 5 sets

## sp500_2010

| | 40-week filter, 10-day EMA trail after +10% (primary) | Your index rules, 10-day EMA trail after +10% | 40-week filter, 10-day EMA trail after +8% | 40-week filter, last round's exit | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|---|
| total_return | 194.2% | 103.4% | 160.5% | 195.6% | 1298.6% | 776.0% |
| cagr | 6.6% | 4.3% | 5.8% | 6.6% | 16.9% | 13.7% |
| volatility | 8.0% | 6.8% | 7.8% | 9.1% | 17.9% | 17.1% |
| sharpe | 0.84 | 0.65 | 0.76 | 0.75 | 0.96 | 0.84 |
| max_drawdown | -14.9% | -17.2% | -15.9% | -14.2% | -34.5% | -33.7% |
| avg_share_invested | 40.6% | 33.7% | 39.8% | 47.0% | - | - |
| trades | 590 | 944 | 618 | 534 | - | - |
| win_rate | 44.4% | 43.8% | 45.8% | 43.8% | - | - |
| avg_win | 9.4% | 5.4% | 8.3% | 10.0% | - | - |
| avg_loss | -4.5% | -3.1% | -4.5% | -4.4% | - | - |
| best_trade | 86.0% | 86.0% | 42.0% | 85.5% | - | - |
| share_trades_over_20pct | 3.4% | 1.6% | 2.4% | 4.9% | - | - |

- Beats equal-weight buy & hold on Sharpe AND drawdown: **False**

## sp400_2010

| | 40-week filter, 10-day EMA trail after +10% (primary) | Your index rules, 10-day EMA trail after +10% | 40-week filter, 10-day EMA trail after +8% | 40-week filter, last round's exit | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|---|
| total_return | 49.2% | 34.6% | 35.7% | 72.2% | 869.9% | 776.0% |
| cagr | 2.4% | 1.8% | 1.8% | 3.3% | 14.4% | 13.7% |
| volatility | 7.2% | 6.4% | 6.9% | 8.4% | 21.4% | 17.1% |
| sharpe | 0.36 | 0.31 | 0.30 | 0.43 | 0.74 | 0.84 |
| max_drawdown | -19.8% | -24.2% | -20.0% | -20.5% | -41.4% | -33.7% |
| avg_share_invested | 28.5% | 24.9% | 26.6% | 35.1% | - | - |
| trades | 504 | 704 | 508 | 461 | - | - |
| win_rate | 38.5% | 41.3% | 40.9% | 35.6% | - | - |
| avg_win | 9.4% | 6.0% | 8.2% | 11.8% | - | - |
| avg_loss | -5.1% | -3.9% | -5.2% | -5.1% | - | - |
| best_trade | 52.2% | 47.1% | 35.5% | 81.4% | - | - |
| share_trades_over_20pct | 2.8% | 1.1% | 2.2% | 6.5% | - | - |

- Beats equal-weight buy & hold on Sharpe AND drawdown: **False**

## sp500_2000

| | 40-week filter, 10-day EMA trail after +10% (primary) | Your index rules, 10-day EMA trail after +10% | 40-week filter, 10-day EMA trail after +8% | 40-week filter, last round's exit | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|---|
| total_return | 95.5% | 59.6% | 85.2% | 96.6% | 213.1% | -8.7% |
| cagr | 6.9% | 4.8% | 6.4% | 7.0% | 12.1% | -0.9% |
| volatility | 6.4% | 5.5% | 6.1% | 7.4% | 21.7% | 22.4% |
| sharpe | 1.09 | 0.88 | 1.04 | 0.95 | 0.64 | 0.07 |
| max_drawdown | -7.1% | -8.7% | -7.3% | -8.3% | -49.7% | -55.2% |
| avg_share_invested | 25.3% | 21.6% | 23.7% | 30.9% | - | - |
| trades | 250 | 477 | 256 | 221 | - | - |
| win_rate | 51.2% | 47.4% | 53.1% | 46.6% | - | - |
| avg_win | 8.4% | 4.8% | 7.6% | 10.6% | - | - |
| avg_loss | -4.6% | -3.2% | -4.9% | -4.3% | - | - |
| best_trade | 34.5% | 34.5% | 34.5% | 116.8% | - | - |
| share_trades_over_20pct | 2.0% | 0.6% | 2.0% | 6.8% | - | - |

- Beats equal-weight buy & hold on Sharpe AND drawdown: **True**

## sp600_2010

| | 40-week filter, 10-day EMA trail after +10% (primary) | Your index rules, 10-day EMA trail after +10% | 40-week filter, 10-day EMA trail after +8% | 40-week filter, last round's exit | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|---|
| total_return | 24.8% | -4.4% | 9.6% | 5.8% | 539.2% | 776.0% |
| cagr | 1.3% | -0.3% | 0.5% | 0.3% | 11.6% | 13.7% |
| volatility | 8.5% | 7.3% | 8.4% | 9.6% | 21.9% | 17.1% |
| sharpe | 0.20 | 0.00 | 0.11 | 0.08 | 0.61 | 0.84 |
| max_drawdown | -19.9% | -18.2% | -21.3% | -22.5% | -41.4% | -33.7% |
| avg_share_invested | 33.2% | 27.7% | 31.8% | 39.4% | - | - |
| trades | 651 | 947 | 661 | 612 | - | - |
| win_rate | 34.7% | 37.8% | 36.2% | 32.7% | - | - |
| avg_win | 11.2% | 6.4% | 10.1% | 11.7% | - | - |
| avg_loss | -5.7% | -4.3% | -5.8% | -5.7% | - | - |
| best_trade | 52.4% | 46.0% | 52.4% | 91.3% | - | - |
| share_trades_over_20pct | 4.3% | 2.1% | 4.1% | 6.0% | - | - |

- Beats equal-weight buy & hold on Sharpe AND drawdown: **False**

## sp600_2000

| | 40-week filter, 10-day EMA trail after +10% (primary) | Your index rules, 10-day EMA trail after +10% | 40-week filter, 10-day EMA trail after +8% | 40-week filter, last round's exit | Equal-weight buy & hold (same stocks) | SPY |
|---|---|---|---|---|---|---|
| total_return | 134.0% | 99.2% | 117.0% | 129.9% | 230.1% | -8.7% |
| cagr | 8.9% | 7.1% | 8.1% | 8.7% | 12.7% | -0.9% |
| volatility | 7.4% | 6.8% | 7.2% | 7.9% | 22.7% | 22.4% |
| sharpe | 1.18 | 1.05 | 1.12 | 1.10 | 0.64 | 0.07 |
| max_drawdown | -10.7% | -11.1% | -11.2% | -9.0% | -57.1% | -55.2% |
| avg_share_invested | 21.4% | 20.1% | 20.2% | 27.1% | - | - |
| trades | 256 | 435 | 260 | 232 | - | - |
| win_rate | 41.4% | 44.8% | 43.1% | 39.2% | - | - |
| avg_win | 14.0% | 7.4% | 12.5% | 15.4% | - | - |
| avg_loss | -5.1% | -3.9% | -5.3% | -5.1% | - | - |
| best_trade | 279.2% | 161.5% | 274.5% | 93.5% | - | - |
| share_trades_over_20pct | 4.7% | 2.1% | 4.2% | 8.6% | - | - |

- Beats equal-weight buy & hold on Sharpe AND drawdown: **True**

## Verdict: FAIL (2 of 5 sets)
