# Delayed Paper Trader

Handoff notes for Claude Code. Read this before changing anything.

## Goal

Find out whether a trading signal is really correct, using free market data that is 15 minutes old. The program runs on a delayed clock (16 minutes behind) and acts as if that clock were live. Signals, fills and grading all use the same delayed data, so results can be compared as soon as each paper trade finishes.

The owner is interested in MU, including options. He wants direct, copy and paste commands and no em dashes in writing.

## Hard rules

1. Paper only. Never add code that places, changes or cancels an order.
2. Never peek ahead. `signal(bars, i)` may only read `bars[0]` to `bars[i]`. Entry is always the open of the next bar.
3. Never request data newer than `DELAY_MIN` minutes. The free Alpaca plan rejects it.
4. Keep costs on. Do not lower `cost_pct_side` to make results look better.
5. If the stop and target are both touched in one bar, count it as a stop.
6. Never print, log or commit the keys in `.env`. If this becomes a git repo, add `.env`, `*.json` and `report*.html` to `.gitignore` first.
7. Report losing results plainly. Do not call a rule accurate because of its win rate.
8. Run the tests after every code change.

## Files

| File | Purpose |
|---|---|
| `delayed_paper_trader.py` | The whole program. Standard library only, plus `tzdata` on Windows |
| `test_paper_trader.py` | Tests on simulated prices. No keys or network needed |
| `.env` | `APCA_API_KEY_ID` and `APCA_API_SECRET_KEY`. Created by the owner |
| `trades_live.json`, `report.html` | Live results and page |
| `trades_replay.json`, `report_replay.html` | Latest replay only. Each replay replaces the one before |
| `trades_demo.json`, `report_demo.html` | Demo on fake prices |
| `manual_signals.json` | Signals logged by hand, for example from Edge GEX Lab |
| `paper_log.py`, `test_paper_log.py` | Daily paper log for the unchanged MU rule, and its tests. Stops if the rule changes |
| `paper_log.csv` | The log itself. Never edit past days by hand |
| `gex_log.py`, `test_gex_log.py` | Daily forward test of Edge GEX Lab's trade ideas on 11 stocks (Test 15), and its tests. Stops if its rules change |
| `gex_ideas.csv`, `gex_trades.csv` | Its ideas and graded trades. Never edit past rows by hand |
| `market_days.csv` | Trading days and closing times to April 30, 2027, used by `gex_log.py` |
| `chip_log.py`, `test_chip_log.py` | Monthly paper log for the chip demand idea (Test 18), and its tests |
| `chip_checks.csv`, `chip_results.csv` | Its monthly signals and finished results. Never edit past rows by hand |
| `RESULTS.md` | Every test so far, plans first, losers included |

## Commands

```
python -m pip install tzdata
python test_paper_trader.py
python delayed_paper_trader.py demo
python delayed_paper_trader.py replay MU --days 60
python delayed_paper_trader.py live MU
python delayed_paper_trader.py log MU long --stop 98 --target 104 --note "put wall"
python delayed_paper_trader.py report
```

`--days` means calendar days. `live` must be started on each trading day that should count. Restarting it the same day is safe. `log` needs `live` running for the same symbol in another window to be graded.

## How the code works

| Function | Job |
|---|---|
| `RULES` | Settings: stop, target, hold time, trades per day, costs |
| `signal` | The trading rule. This is the main thing to improve |
| `rule_id` | Hash of the settings and the rule, so live results from different rules stay separate |
| `fetch` | 1 minute bars from Alpaca, regular session only |
| `add_indicators` | Adds VWAP, EMA 9, EMA 21 and ATR to each bar |
| `play` | Simulates one trade from entry to exit |
| `grade` | Runs the trade, the opposite trade and the late trade |
| `run_day` | Walks through one day and collects trades |
| `stats`, `verdict` | Averages, 95% range and the plain language verdict |
| `report` | Builds the HTML page |

`rule_id` does not see changes inside helper functions that `signal` calls, or changes to `add_indicators`. It can also change with the Python version. If you add helpers, include them in the hash.

## How to read the results

| Row | Meaning |
|---|---|
| All trades, on the delayed clock | Is the signal itself any good? |
| Same moments, coin flip direction | The signal must beat this |
| Entered 16 min late | What acting on a delayed alert would really earn |
| First 70% of days | Use for tuning |
| Last 30% of days | The honest check. Looking at it repeatedly while tuning spoils it |

A rule needs at least 100 finished trades over 20 days, and a 95% range entirely above zero, before it counts as promising. It must then hold up on new days with no changes.

## Current status

Done: demo, replay, live, manual log, reports and tests. Tested on simulated prices only.

Not done: it has not yet been run with a real Alpaca account. The included VWAP and trend rule is only an example and has no proven edge.

## Next steps, in order

1. Run the tests, then `demo`.
2. Run `replay MU --days 60` with real keys. Fix any data problems before touching the rule.
3. Record the baseline table in a results log before changing anything.
4. Add a compare command that tests several rules on the first 70% of days only, then checks the single chosen rule once on the last 30%.
5. Test one idea at a time: skip earnings days, require the SPY trend to agree, skip very calm or very wild days, limit trading to certain hours.
6. Add a benchmark row for simply holding the stock.
7. Run the chosen rule in `live` for at least 100 trades over 20 days.
8. Only after the stock signal holds up, consider grading option prices, using ask to buy and bid to sell.

## Known limits

1. It grades the stock's move, not option profit. Time decay, volatility changes and option spreads are not included.
2. Early closes are handled by a simple rule (December 24, July 3 and the day after Thanksgiving). Unusual closures are not.
3. Fills are simulated from 1 minute bars with a flat cost, so real fills will differ.
4. If the normal row wins but the late row loses, the signal needs real time data to be tradable.

## First prompt to use

> Read CLAUDE.md, run the tests and the demo, then help me run the 60 day MU replay. Show me the results table and explain it before you change any rule.
