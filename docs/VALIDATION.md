# Validation

## Current status

No backtest has been run and no edge is proven. Code running, a profitable chart or a good looking equity curve is not validation.

## What counts as proof

The only edge gate is `ROADMAP.md` Phase 6. Its data split, pass/fail criteria, cost-stress requirement and rules about using the final test data are authoritative. They are not repeated here so that thresholds cannot drift between documents.

Supporting evidence comes from the earlier phases:

- clean, timezone-confirmed history and a gap report (Phase 1);
- structure calculations checked against real charts (Phase 2);
- strategy decisions sampled and checked by the project owner (Phase 3);
- risk tests and persistent limits (Phase 4);
- hand-checked backtest trades (Phase 5).

A phase being complete is necessary but does not imply an edge.

## Rules of the verdict

- Fix the rules, variants and costs before running the verdict. Variants are only those recorded in `STRATEGY.md` §11, one change at a time.
- Follow the split and gate in `ROADMAP.md` Phase 6 exactly. Do not open the final test until one variant has been chosen, and run it once.
- Costs use the configured assumptions. Commission, slippage, historical spread, data source and ATR method are still unresolved in `DECISIONS.md`; none may be invented to improve a result.
- Do not change a rule, threshold, cost or test after seeing results.
- A failed gate means stop and record why. Too few trades is "no verdict": obtain more data, do not loosen rules to create trades.
- A redesign after seeing the final test uses up that data. New evidence requires new data, as specified in `ROADMAP.md` Phase 6.
- Report what actually happened, including losing periods, missed signals, costs and data gaps. Do not select a favourable subset.

## Outcomes

- **Pass:** the gate is met without post-hoc changes, and the result is recorded before moving to paper trading.
- **Fail:** record why and stop. Do not continue to the demo phases.
- **No verdict:** collect more data without changing the rules or thresholds.

Passing the gate does not permit live trading. The maximum path remains paper and MT5 demo under `ROADMAP.md`; live trading is outside the project.
