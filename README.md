# AURIC

AURIC is an automated XAUUSD market-structure and trading engine. It exists to test the rules in `STRATEGY.md` honestly and, only if the evidence supports an edge, to run them on an MT5 demo account. A clear "no edge" result is a successful outcome. There is no live trading path.

## Status

**Phase 0 setup only.** This repository contains structure, documentation, `config/settings.yaml` with the values from `STRATEGY.md`, and a test that checks those values. The package modules are empty placeholders: there is no implementation or CI workflow yet. No backtest has been run, no demo trading has started, and no edge is proven.

Run the Phase 0 tests with `python -m pytest`.

## Documents

- [`STRATEGY.md`](STRATEGY.md) — the trading rulebook.
- [`ROADMAP.md`](ROADMAP.md) — phases, evidence and the verdict gate.
- [`AGENTS.md`](AGENTS.md) — rules for AI agents working on the repository.
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — module ownership, allowed imports and data flow.
- [`docs/BROKER_AND_DATA.md`](docs/BROKER_AND_DATA.md) — the demo broker and market-data contract.
- [`docs/TESTING.md`](docs/TESTING.md) — how correctness is proven.
- [`docs/VALIDATION.md`](docs/VALIDATION.md) — how a strategy edge is tested.
- [`docs/RISK_POLICY.md`](docs/RISK_POLICY.md) — risk behaviour and the kill switch.
- [`docs/DECISIONS.md`](docs/DECISIONS.md) — decisions and open questions.
