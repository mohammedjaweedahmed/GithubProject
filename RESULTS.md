# Results log

## Baseline: MU, rule 4a01b4, run 2026-12-23

Starter VWAP and trend rule, no changes. Alpaca SIP 1 minute bars, split adjusted, regular session, no missing minutes. Bars came through the Alpaca paper connection and were run through the script's own replay code. All results are after costs.

| Period | Days | Trades | Won | Avg per trade | 95% range | Avg if 16 min late |
|---|---|---|---|---|---|---|
| Last 60 calendar days, Oct 26 to Dec 22 | 41 | 62 | 55% | +0.261% | -0.148 to +0.676% | +0.189% |
| Older data, Aug 3 to Oct 23 | 59 | 109 | 48% | -0.024% | -0.159 to +0.110% | -0.016% |
| Everything, Aug 3 to Dec 22 | 100 | 171 | 50% | +0.079% | -0.089 to +0.260% | +0.056% |

Everything, more detail:

| Row | Trades | Avg per trade | 95% range |
|---|---|---|---|
| Coin flip direction | 171 | -0.034% | -0.066 to -0.000% |
| First 70% of days | 123 | +0.007% | -0.134 to +0.148% |
| Last 30% of days | 48 | +0.264% | -0.215 to +0.789% |

Verdict: no proven edge. The three best trades (+4.44, +4.42, +3.93%) add up to 12.8 of the 13.5 points earned in total. The older data was added after the 60 day run came up short of 100 trades. The last 30% of these days has now been looked at once.

## Test 1: SPY must agree. Rejected, 2026-12-23

Idea, fixed before looking at any results: take a long only if SPY is above its own VWAP at the same finished minute, and a short only if SPY is below it. Everything else unchanged.

First 70% of days only (Aug 3 to Nov 9), after costs:

| Rule | Trades | Won | Avg per trade | 95% range | Avg if 16 min late |
|---|---|---|---|---|---|
| Current rule | 123 | 49% | +0.007% | -0.134 to +0.148% | -0.027% |
| With SPY filter | 88 | 47% | -0.115% | -0.261 to +0.034% | -0.135% |

The 55 trades the filter removed averaged +0.079%, better than the ones it kept. The filter was not run on the last 30% of days. The rule in the script was not changed.

## Test 2: five ideas at once. None passed, 2026-12-23

Pass mark, fixed before looking: at least 50 trades and a 95% range entirely above zero on the first 70% of days (70 trading days, Aug 3 to Nov 9). Stops, targets, hold time and costs unchanged.

| Idea | Trades | Won | Avg per trade | 95% range | Avg if 16 min late |
|---|---|---|---|---|---|
| Current rule | 123 | 49% | +0.007% | -0.134 to +0.148% | -0.027% |
| Signals from 10:00 to 12:00 only | 72 | 46% | -0.008% | -0.223 to +0.210% | -0.013% |
| Signals from 13:30 only | 41 | 51% | -0.022% | -0.178 to +0.136% | +0.013% |
| Skip calm and wild days | 88 | 48% | -0.012% | -0.148 to +0.127% | -0.057% |
| Breakout of first 30 minute range | 112 | 45% | +0.051% | -0.164 to +0.298% | +0.008% |
| Fade back toward VWAP | 147 | 45% | -0.093% | -0.207 to +0.022% | -0.038% |

Definitions: calm or wild means the first 30 minute range is under 0.7 or over 1.5 times the median of the previous 10 days. Breakout means a close crossing the high or low of the first 30 minutes. Fade means a close crossing 6 ATR away from VWAP, traded back toward it.

No idea was run on the last 30% of days. The rule in the script was not changed.

## Test 3: volume and spread signals from "Master the Markets". Not passed, 2026-12-23

Signals from Tom Williams' book, turned into exact rules on 5 minute bars before looking at results. Volume and spread are compared with the previous 30 bars. "Recent" means the last 12 bars (one hour). Entry is the next 1 minute open. Stops, targets, hold time and costs unchanged. Same pass mark as Test 2, first 70% of days only.

| Signal | Side | Exact rule |
|---|---|---|
| Up-thrust | Short | New 1 hour high, spread and volume at least 1.5x average, close in the bottom quarter |
| Stopping volume | Long | New 1 hour low, spread and volume at least 1.5x average, close in the top half, next bar up |
| No demand | Short | Up bar, spread at most 0.75x average, volume below the previous two bars, close not near the high, recent weakness and no recent strength |
| Test | Long | Dips below the previous low, closes in the top quarter, volume below average and below the previous two bars, recent strength and no recent weakness |

Recent weakness is an up bar on at least 1.5x volume followed by a down bar. Recent strength is the reverse.

| Signal | MU trades | MU avg | SPY trades | SPY avg |
|---|---|---|---|---|
| Up-thrust | 11 | -0.113% | 12 | -0.029% |
| Stopping volume | 12 | -0.502% | 10 | -0.175% |
| No demand | 12 | -0.345% | 12 | -0.073% |
| Test | 9 | +0.272% | 11 | -0.054% |
| All four together | 42 | -0.169% (-0.381 to +0.071%) | 42 | -0.084% (-0.136 to -0.026%) |

Too few trades to judge any single signal. Together they lost on both symbols. This tests one mechanical intraday version, not the book's discretionary reading of daily and weekly charts. Not run on the last 30% of days.

## Test 4: the same volume and spread signals on daily charts. None passed, 2026-12-23

Same signal rules as Test 3, on daily bars for 30 stocks that were already large in 2016, adjusted for splits and dividends. Entry at the next open, stop 2x average daily range, target 1.5x the stop distance, exit after 10 trading days, 0.03% cost per side. One trade per stock at a time. Ranges resample whole months.

Stocks: AAPL MSFT AMZN INTC CSCO ORCL QCOM IBM TXN JPM BAC WFC GS XOM CVX JNJ PFE MRK PG KO PEP WMT MCD HD DIS NKE BA CAT GE VZ.

Pass mark, fixed first: at least 100 trades, 95% range above zero, and 95% range above zero against entering the same stock and side on an ordinary day. First 70% of days only (January 2016 to early September 2023).

| Signal | Trades | Won | Avg per trade | 95% range | Against an ordinary day | 95% range |
|---|---|---|---|---|---|---|
| Up-thrust (short) | 146 | 48% | +0.248% | -0.747 to +1.208% | +0.870% | -0.106 to +1.827% |
| Stopping volume (long) | 129 | 37% | -1.181% | -2.644 to +0.656% | -1.584% | -3.040 to +0.247% |
| No demand (short) | 250 | 45% | -0.250% | -0.893 to +0.383% | +0.324% | -0.312 to +0.953% |
| Test (long) | 233 | 51% | +0.276% | -0.382 to +0.900% | -0.113% | -0.770 to +0.502% |
| All four together | 731 | 46% | -0.107% | -0.700 to +0.449% | +0.015% | -0.621 to +0.604% |

An ordinary day averaged +0.383% long and -0.581% short. Short borrowing costs are not included. Not run on the last 30% of days (September 2023 onward).

## Test 5: 30-minute breakout on 10 more stocks. Failed, 2026-12-23

The breakout from Test 2, unchanged, with the same stops, targets, costs and dates (August 3 to November 9). Pass mark, fixed first: all 10 stocks combined, without MU, must have a 95% range entirely above zero after costs. No missing minutes.

| Stock | Trades | Won | Avg per trade | 95% range |
|---|---|---|---|---|
| AAPL | 122 | 39% | -0.043% | -0.104 to +0.019% |
| NVDA | 133 | 44% | -0.048% | -0.132 to +0.050% |
| TSLA | 116 | 45% | +0.003% | -0.109 to +0.121% |
| AMD | 125 | 38% | -0.092% | -0.238 to +0.059% |
| AMZN | 113 | 42% | -0.024% | -0.110 to +0.069% |
| MSFT | 122 | 40% | -0.097% | -0.166 to -0.024% |
| META | 123 | 37% | -0.139% | -0.235 to -0.035% |
| GOOGL | 129 | 43% | -0.038% | -0.108 to +0.047% |
| NFLX | 125 | 42% | -0.017% | -0.089 to +0.056% |
| AVGO | 135 | 44% | -0.046% | -0.136 to +0.061% |
| All 10 | 1243 | 41% | -0.054% | -0.091 to -0.011% |

Before costs the average was +0.006%, so the signal has almost no edge to begin with. Entered 16 minutes late: -0.064% (-0.092 to -0.037%). MU's +0.051% in Test 2 was most likely luck. Not run on the last 30% of days.

## Test 6 plan: 17 ideas from forums and research, written before any result, 2026-12-23

Sources read: QuantConnect forum (2 threads), an MQL5 replication, StockCharts, Trading Time Machine, Backtrex, Alpha Algo. The two original papers could not be opened, so their rules come from these write-ups and search summaries.

Daily, 30 stocks from Test 4, January 2016 to early September 2023, entry at next open, no stop unless stated:

1. rsi10: RSI(2) under 10 and close above 200-day average. Exit after a close above the 5-day average.
2. rsi5: same with RSI(2) under 5.
3. rsi10_stop: rsi10 with a stop 2x average daily range below entry.
4. rsi10_5day: rsi10 but always exit after 5 days.
5. rsi10_calm: rsi10 only when 20-day market volatility is below its one year median (SPY).
6. rsi10_mktup: rsi10 only when SPY is above its 200-day average.
7. rsi90_short: short when RSI(2) is over 90 below the 200-day average. Exit after a close below the 5-day average.
8. down3: three lower closes in a row above the 200-day average. Exit after a close above the 5-day average.
9. weakclose: close in the bottom 20% of the day's range above the 200-day average. Exit after a close in the top 20%.
10. breakout20: close above the prior 20-day high. Exit after a close below the prior 10-day low.

Intraday, MU plus the 10 stocks from Test 5, August 3 to November 9 (first 14 days used as warm-up), exit by the close:

11. orb5: break of the first 5-minute range in the direction of that candle, stop 10% of daily average range.
12. orb5_busy: orb5 only when first 5-minute volume is above its 14-day average.
13. orb5_top3: orb5 only on the 3 stocks with the highest relative volume that day.
14. candle5: enter at 9:35 in the direction of the first 5-minute candle, stop at its other side, target 10x the risk.
15. orb5_fade: after an orb5 break fails back through the level, trade the opposite way, stop 1 daily average range.
16. lasthalf: at 15:30 follow the move from yesterday's close to 10:00.
17. noise: every 30 minutes, enter when price is outside its usual 14-day range for that time. Exit at a 30-minute check back inside the band or VWAP.

Costs stay at 0.03% per side. To qualify: at least 100 trades, 95% range above zero, and 95% range above zero against a benchmark (daily: the same stock's average drift for the days held; intraday: the opposite trade). With 17 tries, about one could look good by luck, so results are also checked at a stricter range adjusted for 17 tries. At most the 2 best qualifiers get one look at the last 30% of days.

## Test 6 results: none of the 17 qualified, 2026-12-23

The two original papers were opened after the plan was written, and their rules match it. One bug was fixed after the first run: rsi10_stop could re-enter before its previous trade had stopped out. That row is the corrected one (it was +0.088%, edge -0.101%).

"Edge" is the result against the benchmark in the plan. All figures are after costs, first 70% of days.

Daily, 30 stocks:

| Idea | Trades | Won | Avg per trade | 95% range | Edge | Edge 95% range |
|---|---|---|---|---|---|---|
| rsi10 | 1408 | 65% | +0.255% | -0.016 to +0.500 | +0.009% | -0.269 to +0.263 |
| rsi5 | 730 | 67% | +0.374% | +0.023 to +0.694 | +0.130% | -0.230 to +0.462 |
| rsi10_stop | 1607 | 64% | +0.206% | -0.005 to +0.412 | +0.016% | -0.193 to +0.220 |
| rsi10_5day | 1523 | 54% | +0.148% | -0.136 to +0.426 | -0.166% | -0.450 to +0.112 |
| rsi10_calm | 851 | 66% | +0.324% | +0.080 to +0.545 | +0.082% | -0.173 to +0.313 |
| rsi10_mktup | 1240 | 66% | +0.291% | -0.008 to +0.561 | +0.043% | -0.267 to +0.322 |
| rsi90_short | 731 | 59% | -0.041% | -0.473 to +0.437 | +0.204% | -0.220 to +0.673 |
| down3 | 1550 | 66% | +0.271% | +0.049 to +0.487 | +0.041% | -0.188 to +0.266 |
| weakclose | 3823 | 63% | +0.256% | +0.070 to +0.434 | -0.006% | -0.192 to +0.173 |
| breakout20 | 857 | 45% | +1.288% | +0.315 to +2.240 | -0.458% | -1.295 to +0.381 |

Intraday, MU plus 10 stocks, 56 days after warm-up:

| Idea | Trades | Won | Avg per trade | 95% range | Edge | Edge 95% range | 16 min late |
|---|---|---|---|---|---|---|---|
| orb5 | 509 | 18% | +0.020% | -0.126 to +0.235 | +0.070% | -0.023 to +0.192 | -0.051% |
| orb5_busy | 183 | 17% | +0.152% | -0.163 to +0.624 | +0.115% | -0.079 to +0.381 | +0.013% |
| orb5_top3 | 125 | 18% | +0.225% | -0.142 to +0.744 | +0.174% | -0.040 to +0.460 | +0.037% |
| candle5 | 615 | 36% | +0.030% | -0.133 to +0.244 | +0.061% | -0.061 to +0.211 | -0.025% |
| orb5_fade | 466 | 45% | -0.182% | -0.335 to -0.019 | -0.116% | -0.267 to +0.042 | -0.169% |
| lasthalf | 616 | 38% | -0.112% | -0.167 to -0.058 | -0.052% | -0.107 to +0.002 | -0.133% |
| noise | 485 | 34% | -0.029% | -0.145 to +0.094 | +0.031% | -0.085 to +0.154 | -0.035% |

Nothing was run on the last 30% of days. Best lead, not proven: orb5_top3.

## Test 7 plan: busy-stock breakout on an unseen year, written before any data was fetched

Rule: orb5_top3 from Test 6, unchanged. Same 11 stocks (MU, AAPL, NVDA, TSLA, AMD, AMZN, MSFT, META, GOOGL, NFLX, AVGO), same 0.03% cost per side, 1-minute bars.

Period: August 1, 2025 to July 31, 2026. Mid July 2025 is warm-up only. Half days and days with a missing minute are left out.

Pass mark: at least 100 trades, 95% range above zero after costs, and 95% range above zero against the opposite trade. Ranges resample whole days. One run, no changes afterwards. Fail means the rule is dropped.

Also reported, but not part of the pass mark: entry 16 minutes late, results without the 3 best trades, results by quarter, and all breakouts without the busy filter.

Known bias: these stocks were chosen in December 2026 because they are large and heavily traded now, which may flatter the result.

## Test 8 plan: earnings news, written before the Test 7 result

Alpaca's news feed starts on April 29, 2026, so it cannot cover the year. Earnings reports are used instead. All 11 companies report after the close, so the reaction day is the next trading day. Dates come from company and calendar sites, confirmed by unusual volume just after the close.

Period: August 1, 2025 to November 9, 2026. Same breakout rule and costs. Two questions:

A. Skip earnings: busy-stock breakouts without earnings reaction days. Same pass mark as Test 7.
B. Only earnings: any breakout on an earnings reaction day. At most about 55 trades are possible, so this can only be a lead and cannot pass.

## Test 7 results: busy-stock breakout failed on the unseen year, 2026-12-23

| Rule, August 2025 to July 2026 | Trades | Won | Avg per trade | 95% range | Edge over opposite trade | 95% range | 16 min late |
|---|---|---|---|---|---|---|---|
| Busy-stock breakout | 531 | 16% | +0.051% | -0.054 to +0.165 | +0.073% | +0.002 to +0.146 | +0.019% |
| All breakouts, no busy filter | 2287 | 17% | -0.034% | -0.082 to +0.018 | +0.016% | -0.018 to +0.050 | -0.038% |

Without its 3 best trades the busy-stock breakout averaged +0.001%. Before costs it made +0.111%, so costs take about half. The direction may carry a little information, but too little to show a profit after costs. Dropped, as planned.

By quarter: +0.058, +0.067, +0.124, -0.068, +0.143 (July only). By stock, MU was best (62 trades, +0.70%) and 7 of the other 10 lost money. One standout among 11 stocks is not proof.

Half days were left out. Netflix is missing 67 more days before its November 2025 split, when some minutes had no trades.

## Test 8 results: earnings news did not pass, 2026-12-23

August 1, 2025 to November 9, 2026. Report dates checked against volume and price moves just after the close.

| Rule | Trades | Won | Avg per trade | 95% range | Edge over opposite trade | 95% range | 16 min late |
|---|---|---|---|---|---|---|---|
| A. Busy-stock breakout, skipping earnings days | 631 | 16% | +0.053% | -0.063 to +0.190 | +0.086% | +0.015 to +0.167 | +0.004% |
| B. Any breakout, earnings reaction days only | 52 | 21% | +0.365% | -0.041 to +0.868 | +0.137% | -0.193 to +0.467 | +0.062% |

A failed. B is a lead only: 52 trades, +0.073% without its 3 best, and it made +0.487% up to July 2026 but -0.089% after. Alpaca's news headlines were not tested because the feed starts on April 29, 2026.

## Test 9 plan: three years of quarterly reports, written before comparing with prices

Source: official SEC filings for the 11 companies, reports published from November 2023 to December 2026. Figures are as first published, so later corrections are not used. The SEC does not publish analyst forecasts, so the size of the overnight gap stands in for the surprise.

From each report: sales growth on a year ago, change in that growth since last quarter, sales growth on last quarter, gross margin change on a year ago, operating margin change on a year ago, net income growth on a year ago.

Against: the overnight gap (cannot be traded, it happens before the open), then from the next open to that day's close, to 5 days and to 20 days later (can be traded).

Two trading rules checked, 0.03% cost per side, entry at the open after the report:

A. Follow the gap when it is at least 3%, hold 1, 5 or 20 days.
B. Buy when sales growth is speeding up and operating margin is rising, short when both are falling, hold 1, 5 or 20 days.

Moves are measured against SPY as well. With 6 figures and 4 price moves there are 24 comparisons, so about one will look meaningful by luck. Pass mark as before: at least 100 trades and 95% ranges above zero.

## Test 9 results: report figures did not predict the moves, 2026-12-23

143 reports, 13 per company. Full table in `quarterly_reports.csv`. Gross profit is sales minus cost of sales where a company does not publish it.

Link between each figure and the move against SPY. 0 is no link, 1 is a perfect link. Brackets are the 95% range.

| Figure | Overnight gap | Open to close | 5 days | 20 days |
|---|---|---|---|---|
| Sales growth on a year ago | +0.03 (-0.13 to +0.19) | -0.09 (-0.26 to +0.08) | -0.16 (-0.34 to +0.03) | -0.24 (-0.41 to -0.06) |
| Change in that growth | +0.11 (-0.06 to +0.27) | +0.11 (-0.06 to +0.28) | +0.00 (-0.18 to +0.19) | -0.02 (-0.20 to +0.15) |
| Sales growth on last quarter | -0.03 (-0.19 to +0.12) | +0.02 (-0.17 to +0.20) | -0.10 (-0.27 to +0.07) | -0.22 (-0.38 to -0.06) |
| Gross margin change | +0.03 (-0.15 to +0.20) | +0.12 (-0.06 to +0.29) | +0.01 (-0.16 to +0.20) | +0.04 (-0.14 to +0.22) |
| Operating margin change | +0.10 (-0.09 to +0.28) | +0.08 (-0.09 to +0.25) | +0.01 (-0.17 to +0.19) | -0.08 (-0.26 to +0.09) |
| Net income growth | +0.12 (-0.05 to +0.29) | +0.00 (-0.19 to +0.18) | -0.07 (-0.26 to +0.11) | -0.15 (-0.33 to +0.03) |

Two of 24 ranges exclude zero, both for fast growers lagging over 20 days. The two figures overlap, and about one was expected by luck, so this is not evidence of a rule.

Trading rules, after costs:

| Rule | Hold | Trades | Won | Avg per trade | 95% range |
|---|---|---|---|---|---|
| A. Follow a gap of 3% or more | 1 day | 107 | 49% | -0.227% | -0.791 to +0.323 |
| A | 5 days | 106 | 57% | +0.285% | -0.849 to +1.427 |
| A | 20 days | 106 | 54% | +1.708% | -0.638 to +4.198 |
| B. Trade with improving or worsening figures | 1 day | 92 | 45% | -0.028% | -0.732 to +0.684 |
| B | 5 days | 92 | 58% | +0.148% | -1.353 to +1.518 |
| B | 20 days | 91 | 53% | +1.923% | -0.690 to +4.386 |

None passed. Rule B is also short of 100 trades. Against SPY, B's 20 day result falls to +0.147%, so most of it was the market rising.

When sales growth, its acceleration, operating margin and net income all improved (66 reports), the stock gapped up only 36 times.

## Test 10 plan: adding analyst forecasts, written before downloading them, 2026-12-23

Forecasts come from Alpha Vantage. Same 143 reports, prices, holds and costs as Test 9. The forecast numbers themselves are not stored in this repo.

Figures: sales surprise (SEC sales against the forecast, in percent), profit surprise (earnings per share against the forecast, in percent), and both again after subtracting the company's own average surprise over its previous 4 reports, because many companies beat almost every time.

Each is compared with the overnight gap and the later moves against SPY, 16 comparisons in all, so about one may look meaningful by luck. All four together are also fitted to the overnight gap to see how much of it they explain.

Rules, entry at the open after the report, hold 1, 5 or 20 days:

C. Buy when sales and profit both beat, short when both miss.
D. Buy when both beat but the stock still gaps down 3% or more.

Pass mark as before: at least 100 trades and 95% ranges above zero. D cannot reach 100 trades, so it can only be a lead.

Data rule for Test 10, set before comparing with prices: a sales forecast is dropped when the two profit forecasts for that quarter differ by more than 5% after adjusting for 10 for 1 splits, or when the sales surprise is over 10% and larger than the profit surprise. Some rows clearly hold another quarter's numbers. Profit surprise uses the forecast recorded with the report and is kept for all 143.

## Test 11 plan: fading a beat, written before fetching older prices, 2026-12-23

Found by looking at Test 10 (November 2023 to December 2026): after a beat, the stock tended to fall from the open to the close. That cannot prove itself on the same data, so it is tested on older reports.

Rule E: when profit beats the forecast in an after-close report, short at the next open and cover at that day's close. 0.03% cost per side. No other conditions.

Data: the same 11 companies, reports from January 2016 to October 2023, not looked at before for this rule. Profit forecasts only, because sales forecasts were less reliable. One run.

Pass mark: at least 100 trades, 95% range above zero after costs, and 95% range above zero against SPY. If it passes, it still needs new live days. If it fails, it is dropped.

## Test 10 results: forecasts explain some of the overnight move, but following them failed, 2026-12-23

Profit forecasts usable for all 143 reports, sales forecasts for 119 after the data rule. Companies beat on profit 85% of the time and on sales 88% of the time.

Link with the move against SPY (0 none, 1 perfect, 95% range in brackets):

| Figure | Overnight gap | Open to close | 5 days | 20 days |
|---|---|---|---|---|
| Sales surprise | +0.29 (+0.11 to +0.44) | -0.14 (-0.33 to +0.06) | -0.07 (-0.27 to +0.13) | -0.20 (-0.40 to -0.01) |
| Profit surprise | +0.27 (+0.11 to +0.43) | -0.07 (-0.23 to +0.10) | -0.07 (-0.23 to +0.10) | -0.08 (-0.24 to +0.08) |
| Sales surprise beyond the usual | +0.18 (-0.02 to +0.37) | -0.14 (-0.34 to +0.06) | -0.01 (-0.21 to +0.20) | -0.17 (-0.36 to +0.03) |
| Profit surprise beyond the usual | +0.20 (+0.02 to +0.37) | -0.02 (-0.19 to +0.14) | +0.07 (-0.09 to +0.23) | +0.06 (-0.11 to +0.22) |

All four together explain 16% of the overnight moves, and 7% on reports left out of the fit.

| Rule | Hold | Trades | Won | Avg per trade | 95% range |
|---|---|---|---|---|---|
| C. Buy a double beat, short a double miss | 1 day | 102 | 30% | -1.154% | -1.743 to -0.541 |
| C | 5 days | 101 | 48% | -0.822% | -1.942 to +0.246 |
| C | 20 days | 101 | 49% | +0.905% | -1.469 to +3.126 |
| D. Buy a double beat that gapped down 3% or more | 1 day | 27 | 26% | -0.769% | -1.601 to -0.040 |
| D | 5 days | 26 | 50% | -0.053% | -2.147 to +1.950 |
| D | 20 days | 26 | 50% | +1.179% | -3.061 to +5.172 |

Both failed. Of 95 double beats, 56 opened higher and 27 fell 3% or more overnight.

## Test 11 results: fading a beat did not pass on older reports, 2026-12-23

| Short at the open after the report, cover at the close | Trades | Won | Avg per trade | 95% range | Against SPY | 95% range |
|---|---|---|---|---|---|---|
| Where it was found, November 2023 to December 2026 | 122 | 66% | +0.714% | +0.108 to +1.320 | +0.520% | -0.010 to +1.052 |
| Unseen, January 2016 to October 2023 (the test) | 264 | 59% | +0.432% | -0.090 to +0.922 | +0.399% | -0.071 to +0.833 |
| Unseen, all after-close reports, beat or miss (not in the plan) | 343 | 59% | +0.379% | -0.039 to +0.801 | +0.379% | +0.022 to +0.733 |

It did not meet the pass mark, so it is not a signal. It did keep the same direction on unseen reports, which no other rule here has done as clearly. The worst single trade lost 25.1%. Shorting costs and wider spreads just after the open are not included. All 238 report dates that could be checked matched the SEC.

## Test 12 plan: fading earnings on 40 new companies, written before fetching any data, 2026-12-23

Rule: after every quarterly report released after the close, beat or miss, short at the next open and cover at that day's close. 0.03% cost per side.

Test 11 failed and that version is dropped for the first 11 companies. This is a new test on companies not used for any earnings test. It is the last earnings trade to be tried.

Companies, chosen because they are large and normally report after the close: INTC CSCO ORCL QCOM TXN IBM ADBE CRM INTU AMAT LRCX KLAC NKE SBUX ROST GILD AMGN V PYPL EBAY BKNG EXPE ISRG ADSK NOW WDAY PANW FTNT SNPS CDNS MCHP WDC HPQ NTAP EA TTWO VRTX CMG ULTA FDX.

Period: January 2016 to December 21, 2026. Dates and times come from SEC filings: the last results filing (8-K item 2.02) at or before each 10-Q or 10-K, within 45 days, accepted at 4 pm New York time or later. A report is dropped if more shares traded on the filing day than on the next day, because the news was probably out earlier.

Pass mark: at least 100 trades, 95% range above zero after costs, and 95% range above zero against SPY. Ranges resample whole months. One run.

Also reported, not part of the pass mark: the same with costs of 0.10% per side, ordinary days for the same stocks, each half of the period, and the worst trades.

Known bias: only companies that still trade today are included.

## Test 12 results: fading earnings failed on 40 new companies, 2026-12-23

| Short at the open after an after-close report, cover at the close | Trades | Won | Avg per trade | 95% range | Against SPY | 95% range |
|---|---|---|---|---|---|---|
| **The test** | 1590 | 51% | +0.008% | -0.176 to +0.186 | +0.026% | -0.149 to +0.195 |
| Cost of 0.10% per side | 1590 | 49% | -0.132% | -0.316 to +0.046 | -0.114% | -0.289 to +0.055 |
| January 2016 to June 2021 | 795 | 52% | +0.100% | -0.119 to +0.320 | +0.131% | -0.077 to +0.338 |
| July 2021 to December 2026 | 795 | 49% | -0.084% | -0.377 to +0.196 | -0.079% | -0.355 to +0.186 |
| Without the volume rule (not in the plan) | 1698 | 51% | -0.006% | -0.182 to +0.161 | +0.010% | -0.158 to +0.169 |

Failed. The range tops out at +0.186%, well below the +0.379% and +0.432% seen on the first 11 companies in Test 11, so that gain does not carry over to other large companies. Shorting the same stocks on ordinary days averaged -0.099%. The worst trade lost 14.5%, and 23 of 40 companies were positive.

Data: 108 reports were dropped by the volume rule, 41 were not after the close and 22 had no matching results filing. That volume rule uses the next day's volume, so it is data cleaning and could not be used live. EA stopped trading in August 2026. Before the run, the same code gave +0.368% on the 226 reports it could build for the first 11 companies, in line with Test 11.

As planned, this is the last earnings trade to be tried.

## Comparison with buy and hold, 2026-12-23

$10,000 start, whole account on each trade, gains reinvested, 0.03% cost per side. Same-day trades share the money equally. No taxes, stock borrowing cost or interest on idle cash. Holding includes dividends. Biggest drop is from a previous high, measured on closes, or at the end of each trade or day for day trades.

| Rule | Period | Rule ended at | Biggest drop | Holding ended at | Biggest drop |
|---|---|---|---|---|---|
| Current MU rule (171 trades) | Aug 3 to Dec 22, 2026 | $11,329 | -12% | MU $9,837, SPY $9,773 | MU -46%, SPY -12% |
| Dip-buying on MU (50 trades) | Oct 2016 to Sep 5, 2023 | $19,051 | -18% | MU $41,918, SPY $23,501 | MU -54%, SPY -34% |
| Dip-buying on SPY (51 trades) | Oct 2016 to Sep 5, 2023 | $10,995 | -15% | SPY $23,501 | -34% |
| Busy-stock breakout (681 trades) | Aug 2025 to Nov 9, 2026 | $11,769 | -8% | SPY $12,174, all 11 stocks $18,348 | SPY -9%, all 11 -27% |
| Earnings short, 40 companies (1590 trades) | Jan 2016 to Dec 21, 2026 | $6,172 | -65% | SPY $43,086 | -34% |

Only the current MU rule finished ahead, over under five months when MU and SPY both fell. Three trades made almost all of its profit and its 95% range includes zero, so this is not evidence of an edge. The dip rule was in the market about 10% of days. The dip test stops in September 2023 to keep its last 30% of days unused. MU and the 11 stocks were picked knowing they are big today, which flatters holding them. SPY is the fairer yardstick.

## Test 13 plan: rules from the public repo Oft3r/agentic-trading-desk, written before any result, 2026-12-23

The repo's README says the framework "has not been backtested". Its own `score.py` and `indicators.py` (commit 2cdfe07) are used unchanged, on the last 290 closes each day, as the repo does.

Rule: when flat, buy at the next open after RE-ENTRY or TACTICAL REBOUND. When holding, sell the whole position at the next open after EXIT / TRIM or EXIT. The macro score never changes the action in the code, so it is left out. 0.03% cost per side.

Data: the 69 stocks already downloaded, plus SPY shown separately, 2017 to December 22, 2026. One run, nothing tuned.

Pass mark: at least 100 trades, 95% range above zero after costs, and 95% range above zero against holding the same stock for the same number of days.

Also shown: an account run with the repo's limits (3% per trade, half size for tactical, 3 new positions a day, 15% cash), choosing at random when there are too many signals, against holding SPY. The $1,200 cap, news and discretionary trades are left out.

## Test 13 results: agentic-trading-desk rules made money but did worse than holding, 2026-12-23

| | Trades | Won | Avg per trade | 95% range | Against holding the same stock | 95% range |
|---|---|---|---|---|---|---|
| **69 stocks, Feb 2017 to Dec 2026** | 2387 | 45% | +1.261% | +0.566 to +1.946 | -0.649% | -1.296 to -0.006 |
| Re-entry only | 2046 | 45% | +1.325% | +0.598 to +2.037 | -0.831% | -1.509 to -0.162 |
| Tactical rebound only | 341 | 46% | +0.872% | -0.073 to +1.812 | +0.442% | -0.471 to +1.353 |
| 2022 on | 1231 | 42% | +0.642% | -0.286 to +1.546 | -0.979% | -1.866 to -0.101 |
| MU | 49 | 53% | +1.560% | -1.958 to +5.154 | -1.120% | -4.548 to +2.346 |
| SPY | 23 | 74% | +2.568% | -0.083 to +5.549 | +0.008% | -2.360 to +2.584 |

Failed. The gain came from owning stocks that rose, not from the timing. Average hold 23.6 trading days, worst trade -29.7%.

Account run with the repo's limits: $10,000 became about $18,454 (average of 20 random orderings, $17,384 to $19,500), biggest drop 20%, 58% invested on average, no interest on cash. Holding SPY became $35,800, biggest drop 34%.

## Forward paper log plan: the current MU rule on new days, written before the first day, 2026-12-23

Rule 4a01b4, unchanged, with the same costs and the same grading. `paper_log.py` stops if any of them change. Signals only, no orders.

First day: December 23, 2026. Each evening after the close, that day's 1 minute prices are graded and added to `paper_log.csv`. Days with missing minutes are retried, and logged days are never changed.

Judged once, at the first evening with at least 100 finished trades and at least 20 days with trades. Pass mark: 95% range above zero after costs. The numbers on the way there are progress, not results. If it fails, the rule is dropped.

## Test 14 plan: one hour day trading rules on a full year, written before any result, 2026-12-23

The owner wants trades of one hour at most. All rules use the script's own grading: entry at the next bar, stop 4 x ATR, target 1.5 x the stop, out after 60 minutes or at the close, at most 3 trades a day per stock, one at a time, none before 10:00, 0.03% cost per side.

Part 1. The current MU rule 4a01b4, unchanged, on MU from August 2025 to July 2026. It has never been run on those days. Pass mark: 95% range above zero. The same rule on the other 10 stocks is shown as support only.

Part 2. Seven other rules on the 11 stocks. "Usual range" is the average daily high to low of the previous 14 days.

B. Last hour: at 15:00, go in the direction of the move from yesterday's close to 10:00.
C. First hour follow: at 10:30, follow a move from the open of at least half the usual range.
D. First hour fade: the same moment, opposite direction.
E. Gap follow: at 10:00, gap of 1% or more and price beyond the open in the gap's direction, follow it.
F. Gap fade: at 10:00, gap of 1% or more and price has turned back from the open, trade toward yesterday's close.
G. Busy breakout: close beyond the day's high or low so far, with volume so far at least 1.5 x normal for that time.
H. Stretch fade: price at least half the usual range away from VWAP, trade back toward it.

Search half: August 2025 to January 2026. Only the rule with the highest lower end of its 95% range, with at least 100 trades and a positive average, goes on. Check half: February to July 2026, that one rule, once. Pass mark: 95% range above zero. If none has a positive average, nothing goes on.

## Test 14 results: no one hour rule passed, 2026-12-23

Part 1, the current MU rule on an unseen year (August 2025 to July 2026):

| Stocks | Trades | Won | Avg per trade | 95% range | Before costs | If 16 min late |
|---|---|---|---|---|---|---|
| **MU (the test)** | 475 | 44% | -0.013% | -0.095 to +0.075% | +0.047% | -0.030% |
| Other 10 stocks | 4553 | 42% | -0.048% | -0.067 to -0.028% | +0.012% | -0.045% |

Failed. The +0.079% seen from August to December 2026 did not show up on the year before.

Part 2, search half (August 2025 to January 2026, 11 stocks):

| Rule | Trades | Won | Avg per trade | 95% range | Before costs |
|---|---|---|---|---|---|
| B. Last hour | 1296 | 41% | -0.054% | -0.086 to -0.023% | +0.006% |
| C. First hour follow | 363 | 48% | -0.008% | -0.132 to +0.125% | +0.052% |
| D. First hour fade | 363 | 45% | -0.097% | -0.216 to +0.016% | -0.037% |
| E. Gap follow | 218 | 44% | -0.080% | -0.244 to +0.094% | -0.020% |
| F. Gap fade | 224 | 50% | +0.006% | -0.183 to +0.216% | +0.066% |
| G. Busy breakout | 269 | 46% | -0.051% | -0.161 to +0.048% | +0.009% |
| H. Stretch fade | 951 | 46% | -0.044% | -0.119 to +0.028% | +0.016% |

Only F had a positive average, so it went on. Check half (February to July 2026): 300 trades, 43% won, -0.174%, range -0.367 to +0.028%. Failed.

Data: 67 NFLX days and 1 META day had missing minutes and were left out. Before the run, the same code matched all 123 MU trades of the earlier replay before November 10.

## Forward paper log stopped before its first day, 2026-12-23

Turned off with the owner's agreement, because Test 14 gave the answer sooner: rule 4a01b4 failed on 475 unseen MU trades. No days were logged. `paper_log.py` is kept in case a later rule needs it.

## Test 15 plan: Edge GEX Lab's trade ideas, forward test, written before the first day, 2026-12-23

Question: do the trade ideas of [Edge GEX Lab](https://github.com/simonro/Edge-GEX-Lab) make money after costs with a one hour limit? Its author calls them untested, and no track record was found. Past options data needs a paid plan, so this runs forward only. No orders are placed.

Stocks: MU, AAPL, NVDA, TSLA, AMD, AMZN, MSFT, META, GOOGL, NFLX, AVGO.

Each morning, soon after 10:09 New York time, `gex_log.py` runs the program's own unchanged code (version d606559) on Alpaca option quotes and open interest from the options clearing house. The stock price is the last full 1 minute bar before the newest option quote. Ideas are saved and pushed before they can trade. The program's own limits stay on: it gives no idea when dealer activity is under 1% of daily volume, when calls and puts largely cancel out, or when data is old or incomplete.

The program gives an entry zone, stop and target but not an exact trigger, so these rules were fixed in advance:

- Break ideas: a 1 minute bar closes past the far edge of the entry zone, and the bar before it had not.
- Fade ideas: a bar touches the entry zone and closes back in the trade direction. Off for the day if the stop price trades first.
- Entry is the open of the next bar. No signal before 11:00, before the ideas were saved, or in the last hour of the day.
- Program's stop and first target, one hour at most, 0.03% cost per side. Stop and target in one bar counts as a stop. Each idea trades at most once a day.

Also shown: the same moments in a coin flip direction, and entry 16 minutes late.

Pass mark, judged once, on the first evening with at least 100 finished trades over at least 20 days with trades: 95% range (whole days resampled) entirely above zero, and a better average than the coin flip. If that has not happened by April 30, 2027, the result is "not enough trades". No rule, stock or setting changes before then.

Known limits: one snapshot a day, while the program refreshes every minute. Free option quotes are modified by Alpaca. The option quote tool only returns the latest quotes, so those cannot be held to the 16 minute delay; stock prices are, and no trade starts until later. A rough check on December 22 data suggests MU will rarely get an idea, because its dealer activity is far below 1% of its volume.

## Test 16 plan: a learning model for one hour trades, written before any training data was downloaded, 2026-12-23

Question: can a computer model that weighs many clues together predict the next hour well enough to beat costs?

Training data: every 7th trading day from January 2016 to July 11, 2025, 1 minute prices for MU, AAPL, NVDA, TSLA, AMD, AMZN, MSFT, META, GOOGL, NFLX, AVGO, and 10 more large stocks to give it more examples (INTC, QCOM, TXN, LRCX, AMAT, KLAC, ADBE, CRM, BA, JPM). A sample is used because every day would take thousands of downloads.

Unseen test: August 1, 2025 to November 9, 2026, the first 11 stocks, every full day. The model never sees these days. Hand written rules were tried on them before (Tests 1 to 14), so they are new to the model but not to this project. November 10 to December 22, 2026 stays unused.

Decision times: 10:00, 11:00, 12:00, 13:00, 14:00 and 14:59 New York time. Entry at the open of the next bar, exit one hour later, no stop or target, 0.03% cost per side.

Clues, all known at the decision time:

- The stock: moves over the last 15 and 60 minutes, since the open and overnight, distance from VWAP and from the day's high and low, volume so far against normal, daily moves over 1, 5, 20 and 60 days, usual daily range, time of day, day of week, and whether it reported earnings since the last close.
- The market: SPY today and over 5 and 20 days.
- Chip demand (owner's idea): the chip fund SMH today and its 5, 20 and 60 day move compared with SPY. This is what investors think of chip demand, not chip orders themselves.
- Interest rates (owner's idea): the long bond fund TLT today and over 5 and 20 days, and Treasury yields and the Fed's rate if a free source works.
- Price rises (owner's idea): US inflation, used only from 45 days after the month it covers starts plus one month, so never before it was published. The stock's own rises are in the first group.

Models: a simple linear one and a decision tree one, both predicting the next hour's move. The better one is picked inside the training years only, by predicting each later block of years from earlier ones. The settings are fixed in advance. It trades only its strongest 10% of predictions, with the cutoff also taken from the training years.

Pass mark, judged once: at least 100 trades over 20 days, 95% range (whole days resampled) above zero after costs, and a better average than always buying at the same moments. Entry 16 minutes late, MU alone and the result without the three added groups are shown for information only and cannot turn a fail into a pass.

## Test 16 results: the learning model failed, 2026-12-23

Trained on 39,078 moments from 325 days (January 2016 plan, first usable day April 2016, to July 2025). The decision tree model was chosen on the training years. Checks: spoiling all later prices changed no clue on 108 moments, and a planted weak pattern was found.

| | Trades | Days | Won | Avg after costs | 95% range |
|---|---|---|---|---|---|
| Training years, linear | 1,502 | 99 | 48% | -0.030% | -0.136 to +0.103% |
| Training years, trees (chosen) | 1,502 | 145 | 47% | -0.009% | -0.128 to +0.111% |
| **Unseen, Aug 2025 to Nov 9, 2026** | **389** | **87** | **47%** | **-0.064%** | **-0.267 to +0.128%** |
| Always buying at the same moments | 389 | 87 | 46% | -0.128% | -0.319 to +0.068% |
| 16 minutes late | 389 | 87 | 49% | -0.040% | -0.216 to +0.122% |
| MU only | 188 | 84 | 49% | -0.039% | -0.267 to +0.184% |
| Without chip, rate and inflation clues | 177 | 52 | 47% | -0.056% | -0.331 to +0.253% |

Verdict: fail. Before costs it averaged -0.004%, so it had no skill on new days. The link between its predictions and what happened was 0.003 (1 would be perfect). It leaned on the market, chip fund and rate clues more than most others, but they did not make it profitable: in the training years they helped the tree model and hurt the linear one.

Limits: trained on every 7th day, not every day. Two of the 10 extra stocks (LRCX, KLAC) had many thin days left out. The 2 year Treasury yield was not used, only the 10 year and the Fed's rate. Chip demand is measured by the chip fund's price, not by orders. The range is wide, so this rules out a large edge, not a very small one.

## Test 17 plan: what is the shortest holding time that works, written before any result, 2026-12-23

Data: daily prices of the 71 large stocks already downloaded, plus SPY, SMH and the 10 year Treasury yield, 2016 to November 9, 2026. Buy only.

Holding times: same day (open to close), then 1, 2, 3, 5, 10, 20, 40, 60, 120 and 250 trading days. Signal at the close, buy at the next open, 0.03% cost per side.

Logic: (1) no logic, buy any day. (2) Uptrend: above the 200 day average. (3) Dip in an uptrend: 2 day RSI under 10. (4) Winners: top fifth by the past year's gain, leaving out the last month. (5) New 20 day high. (6) Losers: worst fifth over 5 days. (7) Chip demand: SMH beat SPY over 60 days, chip stocks only. (8) Falling rates: 10 year yield lower than 20 days ago.

For each holding time the best logic is picked on 2016 to 2021 by its gain over simply holding the same stock, then checked once on 2022 to November 9, 2026.

A good result needs both, on the check years: 95% range of the average gain above zero after costs, and 95% range of the gain over simply holding the same stock for the same length of time above zero. Ranges resample blocks of days at least twice as long as the holding time, because long holds overlap. "No logic" can only pass the first part.

Known weakness: these are companies that are large today, so any buy and hold gain looks better than it really was. The second part of the pass mark mostly removes that. With 11 holding times, one could pass by luck. Some of these logics were tried before on part of this period.

## Test 17 results: no logic beat simply holding, but longer holds made money, 2026-12-23

71 large stocks, check years 2022 to November 9, 2026, after costs. "Edge" is the gain over holding the same stock for the same length of time.

| Hold (trading days) | Logic picked on 2016 to 2021 | Avg profit (95%) | Edge (95%) | Pass | No logic, any day (95%) |
|---|---|---|---|---|---|
| Same day | Dip in uptrend | -0.02% (-0.11 to +0.08) | +0.00% (-0.09 to +0.09) | No | -0.02% (-0.07 to +0.03) |
| 1 | Losers | +0.01% (-0.07 to +0.09) | +0.01% (-0.08 to +0.09) | No | +0.01% (-0.06 to +0.06) |
| 2 | Losers | +0.11% (-0.05 to +0.26) | +0.04% (-0.12 to +0.19) | No | +0.07% (-0.05 to +0.19) |
| 3 | Losers | +0.21% (-0.01 to +0.42) | +0.06% (-0.15 to +0.28) | No | +0.14% (-0.04 to +0.31) |
| 5 | Losers | +0.35% (+0.00 to +0.70) | +0.07% (-0.28 to +0.42) | No | +0.28% (-0.02 to +0.55) |
| 10 | Losers | +0.72% (+0.05 to +1.33) | +0.09% (-0.59 to +0.71) | No | +0.62% (+0.05 to +1.22) |
| 20 | Losers | +1.67% (+0.60 to +2.80) | +0.26% (-0.79 to +1.42) | No | +1.38% (+0.39 to +2.53) |
| 40 | Chip demand | +8.33% (+2.04 to +14.30) | +2.08% (-4.20 to +8.06) | No | +2.96% (+1.05 to +4.98) |
| 60 | Chip demand | +12.52% (+2.74 to +20.52) | +2.87% (-6.91 to +10.87) | No | +4.62% (+1.44 to +7.28) |
| 120 | Chip demand | +29.05% (+9.87 to +46.44) | +5.74% (-13.45 to +23.13) | No | +10.49% (+5.65 to +14.38) |
| 250 | Chip demand | +63.37% (+32.39 to +111.53) | +3.54% (-27.43 to +51.70) | No | +26.34% (+23.97 to +28.52) |

SPY, bought at the open on any day, 2016 to November 9, 2026: same day won 49%, avg -0.04%; 5 days 60%, +0.24%; 10 days 64%, +0.55%; 20 days 70%, +1.19%; 60 days 79%, +3.67%; 120 days 81%, +7.40%; 250 days 87%, +15.81%. Worst cases: -5%, -16%, -23%, -30%, -29%, -22%, -20%.

Verdict: no logic passed at any holding time. The profit came from being in a rising market. Ten trading days is the shortest hold where buying these stocks on any day had a 95% range above zero in the check years. Chip demand is the best lead: it had the largest edge in both periods at 40 days and longer, but its range still includes zero and chip stocks boomed in these years.

Limits: long holds overlap, so there are few truly separate 120 and 250 day periods, and those ranges are less reliable. The market mostly rose in this period. The 71 companies are today's large ones, which flatters every profit figure except the edge.

## Test 18 plan: chip demand on paper, written before the first check, 2026-12-23

Rule, unchanged from Test 17: when the chip fund SMH has gained more than SPY over the last 60 trading days, buy MU, NVDA, AMD, AVGO, INTC, QCOM, TXN, LRCX, AMAT, KLAC and MCHP in equal amounts at the next open and sell at the open 60 trading days later. 0.03% cost per side. Paper only, no orders.

First check on December 22, 2026 prices, then once a month on the 4th, using the latest close. Months when the signal is off are recorded and graded the same way, as a comparison. Prices include dividends.

Judged once, after 24 finished checks (about March 2029) with at least 6 signal months and 6 no signal months. Pass: the signal months beat SPY with a 95% range above zero (resampled in blocks of 3 checks, because the holds overlap), and they beat SPY by more than the no signal months did. If there are too few of either kind, the result is "not enough checks". Early results are shown but prove nothing. No rule or stock changes before then.
