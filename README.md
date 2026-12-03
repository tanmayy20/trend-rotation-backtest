# Stress-Testing My Own Trend-Following System: 9 Research Rounds, 1,500 US Stocks, 2000–2026

I trade with a discretionary trend-following style. This project turns those rules into code and tests them properly. They were tested across every stock in the S&P 500, S&P 400 and S&P 600, over two very different decades. For each round I fixed the rules before running it and compared them with a fair benchmark.

## The verdict

- **The rules are a risk-control tool, not a source of excess return.** The tight-base breakout versions (rounds 6–8) cut maximum drawdown from -35% to -57% (buy & hold) to between -7% and -22%. In the 2010–2026 bull market, they earned less than half of buy & hold's return.
- **They earned their keep in bad decades.** In 2000–2009, which included the dot-com crash and 2008, the tight-base breakout rules had Sharpe ratios of 0.93 to 1.18 against 0.64 for buy & hold of the same stocks.
- **The cleanest result is the simplest one.** The S&P 500 index is free of survivorship bias, because it isn't a list of today's winners. Switching it to T-bills whenever it closes a week below its 40-week EMA:
  - In 2000–2009, it beat buy & hold on return (+3.1% vs -0.9% a year) and cut the worst drawdown from -55% to -20%.
  - In 2010–2026, it gave up 5.5 points a year (8.2% vs 13.7%) for a drawdown of -20% instead of -34%.
- **Adding more rules didn't create an edge.** Stops, trailing exits and scale-outs changed results by about ±1% a year. The limit is the entry and stock selection. My guess is that the missing piece is earnings data, which free price data can't provide.

![Sharpe vs buy & hold](results/sharpe_vs_bh.png)

![Drawdown vs buy & hold](results/drawdown_vs_bh.png)

![S&P 500 2010-2026](results/equity_sp500_2010.png)

![S&P 500 2000-2009](results/equity_sp500_2000.png)

## Where this started

I first backtested my rules on one stock, Corning (GLW), in a separate project (`glw-backtest`). The result was **+415% vs +271% for buy & hold**, with a smaller drawdown. That looked like an edge, but one stock and one period prove nothing. So I froze the rules and asked whether they hold across hundreds of stocks and in a decade I hadn't looked at. They didn't, and this repo documents each attempt to fix that.

## How the testing works

| Element | Choice | Why |
|---|---|---|
| Universes | Current S&P 500, 400 and 600 members (about 1,500 stocks) | Large, mid and small caps behave differently |
| Periods | 2010–2026 (bull market) and 2000–2009 (two crashes) | A rule that only works in one regime isn't robust |
| Portfolio | Up to 10 positions; new signals ranked by 6-month momentum | Mirrors how I actually rotate capital |
| Execution | Signals on the daily close, trades at the next day's open | No look-ahead |
| Weekly indicators | Stamped on the last trading day of the week | No look-ahead |
| Costs | 0.10% per trade (commission + slippage) | |
| Cash | Earns the 13-week T-bill rate | |
| Main benchmark | Equal-weight buy & hold of the **same** stocks | Shares the survivorship bias, so the comparison is fair |
| Discipline | Rules and pass criteria written in `config.py` before each round | Prevents tuning to the answer |

## The nine rounds

Each round started from what the previous round showed. "Pass" means beating equal-weight buy & hold on both Sharpe ratio and max drawdown.

| # | What changed | Why | Result |
|---|---|---|---|
| 1 | Base rules on 486 S&P 500 stocks, each traded alone | Does the Corning result generalize? | Higher Sharpe than buy & hold for only **7%** of stocks; smaller drawdown for **75%**. Median CAGR 3.6% vs 13.3%. |
| 2 | 40-week market filter (only buy when the S&P 500 is in an uptrend) | Too many failed trades. Variant chosen on 2010–17 data, tested on 2018–26 | Picked out of 7 variants. Out of sample: 12.0% / Sharpe 0.62 vs 15.2% / 0.81. **Fail** |
| 3 | Stock filters: within 15% of 52-week high, beats S&P 500 over 6 months, sector in uptrend | Buy leaders, not laggards | Strong in 2010s large caps and in 2000–09; failed on mid caps (one meme-stock spike gave a -57% drawdown) |
| 4 | My risk rules: 20% cap per stock, half capital below the S&P 500's 21-day EMA, all cash below its 50-day EMA | Rules I use when trading | **Fail** on S&P 600 2010–26, the set held back for the verdict. The fast index rules whipsaw: about 1,340 forced exits per set |
| 5 | 8% trailing stop (Minervini-style) | Cut losers early | Helped mid caps; hurt both 2000s sets. 25–35% of trades stopped out by noise |
| 6 | Tight-base breakout entry: Minervini's Trend Template, a 3-week base no wider than 10%, contracting range, drying volume, breakout on 1.4× volume | The stop needs a low-risk entry | Drawdowns fell to 8–22%. Sharpe 0.93–1.11 in 2000–09, but weak in 2010s small caps. 2 of 5 sets |
| 7 | Exit: once up 10%, trail with the 10-day EMA | Let winners run | Sharpe up slightly in 4 of 5 sets; returns about the same. 2 of 5 |
| 8 | Exit: trail with the 21-day EMA and sell 1/3 at every +15% | Hold trends longer, bank gains | Within about ±1% of round 7. 2 of 5 |
| 9 | Bull/bear switch: own the market when the S&P 500 is above its 40-week EMA, else T-bills | Is a simple regime filter enough? | Cuts drawdowns to about -20% everywhere; best in the 2000s, costly in the 2010s |

Rounds 5–9 were run after every US data set had been seen at least once. Treat them as exploratory.

## Scoreboard

The headline version of every round, re-run on the same five data sets (`python all_rounds.py`).

### Sharpe ratio

| Rules | S&P 500 2010-26 | S&P 400 2010-26 | S&P 600 2010-26 | S&P 500 2000-09 | S&P 600 2000-09 |
|---|---:|---:|---:|---:|---:|
| 1. Base rules (5/20-week EMA) | 0.67 | 0.67 | 0.63 | 0.46 | 0.46 |
| 2. + 40-week market filter | 0.79 | 0.78 | 0.53 | 0.89 | 0.84 |
| 3. + stock filters (52w high, RS, sector) | 1.01 | 0.59 | 0.58 | 0.88 | 0.71 |
| 4. + 21/50-day index rules, 20% cap | 0.70 | 0.16 | 0.57 | 0.78 | 1.26 |
| 5. + 8% trailing stop | 0.59 | 0.47 | 0.58 | 0.46 | 0.68 |
| 6. Tight-base breakout + 8% stop | 0.75 | 0.43 | 0.08 | 0.93 | 1.11 |
| 7. + 10-day EMA trail after +10% | 0.84 | 0.36 | 0.20 | 1.09 | 1.18 |
| 8. + 21-day EMA trail, sell 1/3 per +15% | 0.79 | 0.55 | 0.13 | 1.13 | 1.15 |
| 9. Bull/bear switch: S&P 500 or T-bills | 0.70 | 0.70 | 0.70 | 0.35 | 0.35 |
| 9b. Bull/bear switch: equal-weight stocks or T-bills | 0.80 | 0.55 | 0.44 | 0.97 | 0.76 |
| **Equal-weight buy & hold (same stocks)** | **0.96** | **0.74** | **0.61** | **0.64** | **0.64** |
| S&P 500 buy & hold (SPY) | 0.84 | 0.84 | 0.84 | 0.07 | 0.07 |

### CAGR

| Rules | S&P 500 2010-26 | S&P 400 2010-26 | S&P 600 2010-26 | S&P 500 2000-09 | S&P 600 2000-09 |
|---|---:|---:|---:|---:|---:|
| 1. Base rules (5/20-week EMA) | 11.9% | 18.7% | 14.1% | 7.9% | 8.7% |
| 2. + 40-week market filter | 14.8% | 16.5% | 10.9% | 16.6% | 15.9% |
| 3. + stock filters (52w high, RS, sector) | 19.9% | 13.5% | 11.8% | 14.7% | 12.9% |
| 4. + 21/50-day index rules, 20% cap | 8.7% | 1.3% | 8.5% | 9.4% | 18.9% |
| 5. + 8% trailing stop | 6.7% | 5.5% | 8.3% | 4.6% | 8.4% |
| 6. Tight-base breakout + 8% stop | 6.6% | 3.3% | 0.3% | 6.8% | 8.8% |
| 7. + 10-day EMA trail after +10% | 6.6% | 2.4% | 1.3% | 6.9% | 8.9% |
| 8. + 21-day EMA trail, sell 1/3 per +15% | 6.2% | 3.9% | 0.7% | 7.3% | 7.5% |
| 9. Bull/bear switch: S&P 500 or T-bills | 8.2% | 8.2% | 8.2% | 3.1% | 3.1% |
| 9b. Bull/bear switch: equal-weight stocks or T-bills | 10.1% | 7.8% | 6.2% | 10.4% | 8.6% |
| **Equal-weight buy & hold (same stocks)** | **16.9%** | **14.4%** | **11.6%** | **12.1%** | **12.7%** |
| S&P 500 buy & hold (SPY) | 13.7% | 13.7% | 13.7% | -0.9% | -0.9% |

### Max drawdown

| Rules | S&P 500 2010-26 | S&P 400 2010-26 | S&P 600 2010-26 | S&P 500 2000-09 | S&P 600 2000-09 |
|---|---:|---:|---:|---:|---:|
| 1. Base rules (5/20-week EMA) | -29% | -58% | -34% | -59% | -63% |
| 2. + 40-week market filter | -28% | -34% | -50% | -34% | -31% |
| 3. + stock filters (52w high, RS, sector) | -25% | -57% | -34% | -27% | -30% |
| 4. + 21/50-day index rules, 20% cap | -31% | -40% | -24% | -26% | -28% |
| 5. + 8% trailing stop | -21% | -25% | -26% | -23% | -38% |
| 6. Tight-base breakout + 8% stop | -14% | -20% | -22% | -8% | -9% |
| 7. + 10-day EMA trail after +10% | -15% | -20% | -20% | -7% | -11% |
| 8. + 21-day EMA trail, sell 1/3 per +15% | -14% | -17% | -22% | -7% | -8% |
| 9. Bull/bear switch: S&P 500 or T-bills | -20% | -20% | -20% | -20% | -20% |
| 9b. Bull/bear switch: equal-weight stocks or T-bills | -23% | -28% | -35% | -20% | -25% |
| **Equal-weight buy & hold (same stocks)** | **-35%** | **-41%** | **-41%** | **-50%** | **-57%** |
| S&P 500 buy & hold (SPY) | -34% | -34% | -34% | -55% | -55% |

## What I learned

1. **A great single-stock backtest is weak evidence.** The Corning result disappeared once the same rules ran on 486 stocks. Testing broadly and out of sample is what stopped me trusting a lucky result.
2. **Trend rules control risk; they don't add return.** Every version cut drawdowns, often by more than half. None beat buy & hold in the 2010s bull market. That makes them better suited as a risk overlay for a drawdown-limited mandate than as a stand-alone alpha strategy.
3. **Slow regime filters beat fast ones.** The 40-week market filter beat my 21/50-day index rules on every data set in rounds 6–8, and on most sets in round 4. The faster rules forced about 1,340 exits per data set.
4. **A stop depends on the entry.** An 8% stop added to the EMA-crossover entry mostly hurt. Paired with a tight-base breakout, the same stop came with the smallest drawdowns in the project. Risk rules and entry rules have to be designed together.
5. **Exit tweaks are mostly noise.** Three rounds of exit changes moved returns by about ±1%. Most of the result was decided at entry.
6. **What's missing is probably fundamentals.** Minervini's SEPA method screens for accelerating earnings and sales. The price-only part tested here keeps his risk profile but not his returns.

## Limitations

- **Survivorship bias.** The stock lists are today's index members, so 2000–2009 tests include companies that only became large later. Strategies and the equal-weight benchmark share this bias. The S&P 500-or-T-bills switch (round 9) is the only result fully free of it.
- **Data reuse.** Rounds 1–4 each kept back data they hadn't seen. By round 5, every set had been seen, so later rounds are exploratory.
- **No fundamentals, taxes, leverage, shorting or market impact.** Free Yahoo Finance data (split- and dividend-adjusted); a few tickers failed to download.
- **Daily-close execution.** Stops trigger on closes, not intraday prices, so gaps can make losses larger than 8%.

## Repository map

| File | Role |
|---|---|
| `config.py` | Every rule, setting and pass criterion, written before each round ran |
| `strategy.py` | Base signal engine (weekly EMA entry, exits, trims) and performance metrics |
| `portfolio.py` | Share-based rotation portfolio with stops, position cap, exposure rules, partial sales; benchmarks |
| `data.py` | Index constituent lists, Yahoo Finance prices, T-bill rates (all cached) |
| `broad_test.py`, `run_all.py` | Round 1: every stock alone, plus the first rotation portfolio |
| `improve.py` | Round 2: walk-forward selection of 7 pre-registered variants |
| `selection.py` | Round 3: stock-selection filters |
| `full_system.py` | Round 4: position cap and index exposure rules |
| `stop_loss.py` | Round 5: trailing stop |
| `vcp.py` | Round 6: Trend Template and tight-base breakout entry |
| `exit_trail.py`, `trim_trail.py` | Rounds 7–8: trailing-EMA exits and scale-outs |
| `all_rounds.py` | Re-runs every round on the same five sets, adds round 9 and builds the scoreboard and charts |
| `results/` | Outputs used here. Scoreboard and charts at the top level; each round's files start with its number (for example `r6_breakout_SUMMARY.md`). Running a script rebuilds that round's full outputs, including trade logs. |

## How to run

```bash
pip install -r requirements.txt
python full_system.py            # first run downloads ~1,500 stocks from 1998 (about 15-20 min)
python all_rounds.py --skip-download   # the scoreboard and charts above (about 7 min)
```

Each round can also be run on its own, for example `python vcp.py --skip-download`.

---
*Built by Tanmay Singh, MSc Applied Finance, Singapore Management University. For educational purposes only; not investment advice.*
