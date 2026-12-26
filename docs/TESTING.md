# Testing

## Current status

Phase 0 has one test file, `tests/unit/test_settings.py`, which checks `config/settings.yaml` against `STRATEGY.md`. Run the suite with `python -m pytest`. The package modules are still empty placeholders and no trading implementation exists yet.

## Tests first

- Write the test before the code, run it and watch it fail for the right reason, then implement until it passes.
- Tests come from `STRATEGY.md` and `ROADMAP.md`, not from whatever the implementation happens to do.
- A test of a rule must cover the rule's positive case and its rejection case. A rejection must carry a named reason.
- Pure calculations are tested directly. Time, broker and order safety are tested through controlled fakes.

## Real output is the evidence

- A claim that tests pass is not evidence. The real test run output must be pasted into the pull request.
- Output must show the tests that ran and their results. A summary written by hand, or a run that was not actually executed, does not count.
- Required hand checks and human sign-offs in `ROADMAP.md` remain mandatory. A green test suite does not replace them.
- If a test could not run, say so. Do not describe it as passing.

## Never weaken a test

Do not make a failing test pass by:

- deleting it, skipping it, marking it expected to fail, or reducing its cases;
- loosening an assertion, tolerance or expected value;
- changing fixture data, dates, timestamps or inputs to avoid the failure;
- changing a strategy rule or config value;
- mocking away the behaviour under test.

If a test appears wrong or conflicts with the rulebook, stop and ask. A genuine correction to a test needs explicit review and must not hide a behaviour change. The reviewer must be able to see the old and new expectation.

## Test areas

| Directory | Focus |
|---|---|
| `tests/unit/` | Pure module behaviour with small, explicit inputs. |
| `tests/strategy/` | Accepted and rejected setups, rule order, named rejection reasons and recorded flags. |
| `tests/risk/` | Sizing from supplied broker specifications, account limits, restart persistence and the kill switch. |
| `tests/backtesting/` | Simulated fills, quote-side costs, stop/target ordering, determinism and metrics. |
| `tests/integration/` | Cross-module flows, data ingestion through resampling, time conversion, reconnection and order safety with fake broker implementations. |
| `tests/fixtures/` | Hand-checked candles and example scenarios. No real account data, secrets or credentials. |

## Lookahead and time checks

- Only closed candles may reach `analysis` or `strategy`. A bar that is still forming is invisible.
- The prefix property is mandatory: results calculated from bars up to a time T must be identical to those results taken from a later, longer dataset. Future data must not alter the past.
- Incomplete higher-timeframe periods must not produce candles. Resampling is tested across session and trading-day boundaries.
- Every timestamp entering the core is UTC. Tests cover summer and winter offsets, DST gaps and repeated times, and broker-server-to-UTC conversion.
- Results must be deterministic for identical inputs, settings and state.

## Broker and order-safety tests

Tests use a fake MT5 or fake broker interface; they never require a live account.

- A real or unknown account mode is refused.
- An order without an attached stop or target is never sent.
- A tripped kill switch, unavailable kill-switch state or active kill file blocks the order.
- The guard is exercised immediately before every order, not only at startup.
- A rejected or timed-out order is logged and not blindly retried.
- An existing position blocks a new one where the rules require it.
- Reconnect and restart read positions before any new action and recover state safely.

## Definition of done

A phase is complete only when its `ROADMAP.md` **Done when** condition is satisfied, the tests were written first, the real output is in the pull request, and review passes with green tests. No checkbox is ticked without that evidence.
