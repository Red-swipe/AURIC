# AGENTS.md

## Project

AURIC is an automated XAUUSD market-structure and trading engine. Its purpose is to find out honestly whether the rules in `STRATEGY.md` have an edge, and only then to run them on an MT5 demo account. There is no live trading path.

Current status: Phase 0 setup only. `config/settings.yaml` holds the values from `STRATEGY.md`, `tests/unit/test_settings.py` checks them, and the package modules remain empty placeholders. There is no trading implementation and no proven edge.

## Roles

Zaidi and his Claude are the architects. Mohsin, his Claude and his OpenCode build.

- One phase per branch and one pull request per phase.
- Builders never merge to main. Zaidi approves every merge.
- Builders do not change `STRATEGY.md`, gate thresholds, `ARCHITECTURE.md` boundaries or open decisions without Zaidi's approval.
- Every pull request includes real test output and a list of open questions.

## Read first

1. `STRATEGY.md` — the rulebook. If code and this file disagree, the code is wrong.
2. `ROADMAP.md` — phases, required evidence, pass/fail gates and the agent rules.
3. `docs/ARCHITECTURE.md` — module ownership, imports, logging and order safety.
4. `docs/TESTING.md` — how work is proven.
5. `docs/RISK_POLICY.md` and `docs/VALIDATION.md` — risk behaviour and the edge gate.
6. `docs/BROKER_AND_DATA.md` — demo broker, symbols, prices, time and history.
7. `docs/DECISIONS.md` — decisions and unresolved questions.

Do not copy strategy or risk values into other documents or code. Refer to the relevant section of `STRATEGY.md`.

## Rules for every AI agent

1. Read `STRATEGY.md` and `ROADMAP.md` before writing anything.
2. Do one phase per branch and one pull request per phase.
3. Write the tests first, watch them fail, then write the code.
4. Never change a strategy rule or config value to improve results.
5. If something is undefined, stop and ask. Do not guess.
6. No live trading path. No martingale, grid, averaging down or lot increases after losses.
7. Never commit passwords, account numbers or `.env`.
8. A phase is done only when the real test output is pasted into the pull request.

## Definition of done

A phase is done only when:

- its `ROADMAP.md` **Done when** condition is met;
- the tests were written first and observed failing before implementation;
- the real test output is pasted into the pull request;
- any required hand check or sign-off is recorded;
- review passes with green tests, and no rule, threshold or test was weakened to get there.

No checkbox is ticked without that evidence. `git status` and the phase diff must contain no secrets or unrelated changes.
