# AURIC

AURIC is an automated XAUUSD market-structure and trading engine. It exists to test the rules in `STRATEGY.md` honestly and, only if the evidence supports an edge, to run them on an MT5 demo account. A clear "no edge" result is a successful outcome. There is no live trading path.

## Status

**Setup only.** This repository currently contains structure and documentation. The Python, YAML, TOML and text files are empty placeholders: there is no implementation, configuration, test suite or CI workflow yet. No backtest has been run, no demo trading has started, and no edge is proven.

There are no install or run commands yet.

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
