# Risk Policy

## Authority

All risk values and sizing rules live in `STRATEGY.md` §9, with account day boundaries in §2. They are not repeated in this document, code comments or config examples. If this document and `STRATEGY.md` disagree, the code is wrong.

This is a policy for backtest, paper and MT5 demo only. There is no live trading path.

## Responsibilities

### Position sizing

`risk/position_sizing.py` receives the approved risk inputs, stop distance and broker volume specifications, then computes the permitted size under `STRATEGY.md` §9.

- Broker contract and volume rules are read at runtime and supplied as data.
- It never rounds up to a minimum volume, invents specifications or contacts the broker.
- A size that cannot satisfy the policy is a skip, not a reason to relax the rules.
- Commission treatment and account-currency conversion remain unresolved (OQ-01 and OQ-14).

### Account limits

`risk/risk_manager.py` enforces the trade-count, open-position and daily-loss constraints in `STRATEGY.md` §9. It may approve, reduce or block an order, but it never chooses a setup or direction.

- Daily boundaries and counter resets follow `STRATEGY.md` §2.
- Decisions use the state supplied by the application; there is no second copy of the limits in execution code.
- Whether daily loss is realised, floating or both, and when it is measured, is unresolved (OQ-15).
- Daily counters must survive a restart as required by `ROADMAP.md` Phase 4. Their storage location and format are unresolved (OQ-16).

### Kill switch

`risk/kill_switch.py` owns the current demo kill-switch state and a read-only check of whether new trading is halted, following `STRATEGY.md` §9.

- The kill switch stops new trading when tripped.
- What happens to existing positions, how the peak is defined and how the switch is re-armed are unresolved (OQ-15 and OQ-17).
- `execution_guard` may query the state through a read-only API. It may not reset, clear or bypass it.
- If the state is unavailable, the guard fails closed.

### Final order guard

Every order passes through `execution/execution_guard.py` before it can reach a broker. For orders that open or increase a position, the guard checks the kill switch, a fresh demo-account status, an attached stop and target, and the operational kill file. Orders that only close or reduce a position are checked for demo-account status against a freshly read open position; neither kill switch blocks them and they need no stop or target. A failed or unknown check blocks the order and logs the refusal through the injected logger. This is described in `ARCHITECTURE.md`.

## Prohibited behaviour

- No live trading path or live credentials.
- No martingale, grid, averaging down or increasing lots after losses.
- No rounding up to the broker minimum.
- No changing a risk rule or value to improve results.
- No bypassing the guard, reinterpreting a risk block as an approval, or treating missing broker specifications as defaults.
- No secrets, account numbers or credentials in logs.

## Persistence and restart

Risk and kill-switch state must be restored before a new decision after a restart. The current tree contains no state store or configuration values, and the loading and storage design is unresolved (OQ-12 and OQ-16). Until it is defined, a missing or unreadable state is treated as unsafe and blocks new orders.
