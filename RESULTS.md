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
