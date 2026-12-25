# ROADMAP: hasanxbt Gold Bot

**Goal:** find out honestly whether the rules in `STRATEGY.md` have an edge, then run them on an MT5 demo account.

**Builder:** Ahad bhai, with Claude or ChatGPT writing prompts and Antigravity writing code.

**Stack:** Python 3.11+, pandas, PyYAML, pytest, MetaTrader5 (the official package runs on Windows).

"It runs" is not success. A clear "this has no edge" before any money is lost is a successful project.

## Rules for every AI agent

1. Read `STRATEGY.md` and this file before writing anything.
2. Do one phase per branch and one pull request per phase.
3. Write the tests first, watch them fail, then write the code.
4. Never change a strategy rule or config value to improve results.
5. If something is undefined, stop and ask. Do not guess.
6. No live trading path. No martingale, grid, averaging down or lot increases after losses.
7. Never commit passwords, account numbers or `.env`.
8. A phase is done only when you paste the real test output into the pull request.

## Repo layout

```
STRATEGY.md
ROADMAP.md
config/config.yaml        every number from STRATEGY.md
src/bot/clock.py          time zones and windows
src/bot/data.py           loading, checking, resampling
src/bot/structure.py      swings, bias, sweep, breaker, rejection, flags
src/bot/strategy.py       turns closed candles into a Signal or a rejection reason
src/bot/risk.py           lot size and daily limits
src/bot/backtest.py       simulated fills and metrics
src/bot/broker_mt5.py     demo only MT5 adapter
src/bot/runner.py         paper and demo loop
tests/                    one test file per module
data/                     ignored by git
logs/                     ignored by git
```

Keep the repo **private**. If old `hasanxbt_bot` code is reused, put it in `legacy/` as reference only. It is unverified.

`strategy.py` is the only place that makes trade decisions. Backtest, paper and demo all call it.

## Phase 0: Setup

- [ ] Create the private repo with both `.md` files, the layout, `.gitignore`, `.env.example` and `config.yaml`
- [ ] Ahad bhai reads `STRATEGY.md` and marks any CHOICE he disagrees with, **before** any backtest

**Done when:** `pytest` runs and his sign off is in the Change Log.

## Phase 1: Time and data

- [ ] `clock.py`: UTC, London, New York and Karachi conversions, window and holiday checks
- [ ] `data.py`: load M1 CSV, sort, remove duplicates, report gaps, build M5, H4, D1
- [ ] Get at least **3 years** of XAUUSD M1 data with its source time zone confirmed (broker export or Dukascopy)

**Tests**
* `test_london_open_summer`: 8 July 2026, 08:00 London equals 12:00 Karachi
* `test_london_open_winter`: 9 December 2026, 08:00 London equals 13:00 Karachi
* `test_incomplete_bar_dropped`: 4 M1 candles produce no M5 candle unless the period has closed
* `test_duplicates_removed`: repeated timestamps appear once

**Done when:** tests pass and a data report lists date range, gaps and spread availability.

## Phase 2: Structure

- [ ] Swings, bias, Asian range and type, sweep, reclaim, breaker, rejection, Fib, FVG, order block

**Tests**
* `test_swing_needs_two_closed_right_candles`
* `test_future_data_never_changes_past`: run on bars up to time T, then on all bars. Every result at or before T is identical
* `test_bias_none_when_mixed`
* `test_one_sided_asia_rejected`
* One hand drawn long and short example each for sweep, breaker and rejection

**Done when:** tests pass and 10 real days are plotted and checked by a human against TradingView.

## Phase 3: Strategy

- [ ] `strategy.py`: `evaluate(bars, now, account) -> Signal | Rejection`
- [ ] Every rejection has a named reason, logged to `logs/signals.jsonl`

**Tests:** one full accepted long, one accepted short, and one rejection for each rule in sections 4 to 8 of `STRATEGY.md`.

**Done when:** tests pass and Ahad bhai agrees with 20 sampled signals on a chart.

## Phase 4: Risk

- [ ] `risk.py`: lot size, trade count, daily loss, drawdown kill switch

**Tests** (contract size 100, stop 5.00 USD, no commission)
* Equity 10000 gives 0.10 lots
* Equity 1000 gives 0.01 lots
* Equity 500 gives **no trade**
* Third trade of the day is blocked
* Limits survive a restart

## Phase 5: Backtester

- [ ] Simulate on M1 with spread, slippage and commission from config
- [ ] Long exits use bid prices, short exits use ask (bid plus spread)
- [ ] If stop and target are both inside one M1 candle, **count the stop**
- [ ] A gap through the stop fills at the worse price
- [ ] Write `logs/trades.csv` and a report: trades, win rate, expectancy in R, profit factor, max drawdown in R, longest losing streak, results by month, by direction and by year

**Tests:** `test_same_candle_counts_stop`, `test_short_stop_uses_ask`, `test_costs_reduce_pnl`, `test_same_input_same_output`.

**Done when:** 10 trades are checked by hand, candle by candle.

## Phase 6: The verdict (hard gate)

Split the data by time: first 60% development, next 20% validation, last 20% final test. Do not open the final test until one variant is chosen. Run it **once**.

Pass only if all are true:

- [ ] At least 100 trades in total and 30 in the final test
- [ ] Expectancy of +0.15R or better after costs, in validation and in final test
- [ ] Profit factor 1.3 or higher in both
- [ ] Max drawdown 15R or less
- [ ] Still profitable with spread and slippage doubled

These thresholds are our choice. Set them now and do not move them.

**Fail:** write down why and stop. Do not continue to Phase 7. Too few trades means "no verdict", so get more data. Do not loosen rules to create trades. If you redesign after seeing the final test, that data is used up and you need new data.

## Phase 7: Paper

- [ ] `runner.py` reads live MT5 candles and simulates fills. Sends no orders
- [ ] Handles disconnects and restarts

**Done when:** 2 weeks run without crashes and live signals match a backtest of the same days.

## Phase 8: MT5 demo

- [ ] `broker_mt5.py`: connect, read symbol specs, convert server time, `order_check` then `order_send`, stop and target attached to the order, magic number
- [ ] **Refuse to start unless `account_info().trade_mode` is demo.** Check again before every order
- [ ] On restart, read open positions before doing anything
- [ ] A kill file in the repo folder stops new orders
- [ ] Log every rejected order and error to `logs/bot.log`

**Tests (with a fake MT5):** real account is refused, rejected order is logged and not blindly retried, existing position blocks a new one, missing stop is never sent.

**Done when:** 8 weeks and at least 30 demo trades, whichever takes longer.

## Phase 9: Review

- [ ] Compare demo with backtest: win rate, expectancy, slippage, missed signals
- [ ] Decide: stop, fix, or keep collecting data

Real money is **not** part of this roadmap.

## Review focus (most likely ways this lies to you)

1. A swing or higher timeframe candle used before it closed
2. Broker server time treated as UTC
3. Winter and summer window drifting by an hour
4. Minimum lot silently raising risk
5. Rules edited after seeing results

## How to run the AI loop

Paste this to Claude or ChatGPT with the repo connected:

> Read ROADMAP.md and STRATEGY.md. Find the first phase with unchecked boxes. Write one prompt for Antigravity covering only that phase: files to touch, function names and types, tests to write first with expected values, and the done condition. Include the AI agent rules. If anything is undefined, ask me before writing the prompt.

After Antigravity finishes, ask a **different** chat:

> Review this pull request against ROADMAP.md and STRATEGY.md. Assume it is wrong. Look for lookahead, time zone errors, weakened tests, changed rules and missing checks. Give a pass or fail with file and line.

Merge only on pass, with green tests.
