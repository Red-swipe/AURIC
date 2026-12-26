# Decisions

Decisions use ISO dates. Each records the problem, alternatives considered, the decision, its reason and its consequences. Open questions are tracked by ID and do not imply an answer.

## D-001 — Modular package layout under `src/auric/`

- **Date:** 2026-12-25
- **Problem:** The original plan used flat modules directly under `src/bot/`. That gives no structural boundary between pure calculations, trade decisions, risk, order safety and the broker adapter, and makes it too easy for strategy code to reach MetaTrader5.
- **Options:**
  - A. Keep the flat `src/bot/` module list.
  - B. Use domain packages under `src/auric/` with shared contracts in `core` and a concrete broker adapter in `brokers/exness/`.
- **Decision:** Adopt option B: the package tree in `ROADMAP.md`, with empty files as the current scaffold.
- **Reason:** Package ownership can enforce the safety boundaries. Analysis stays pure, strategy is the only decision point, risk is independent of the broker, execution is the only order path, and MetaTrader5 imports are confined to the broker package. A logger and broker contracts can be injected from `core/interfaces`.
- **Consequences:** `src/bot/` and its flat paths are retired; all ROADMAP paths and the layout are rewritten. There are now separate packages for core, market data, analysis, strategy, risk, execution, broker, backtesting, paper trading and monitoring, plus composition scripts. The import rules in `ARCHITECTURE.md` must be enforced in review. No behaviour exists yet. The demo trading loop has no package or script in this tree (OQ-23).

## D-002 — OpenCode replaces Antigravity

- **Date:** 2026-12-25
- **Problem:** The builder workflow in `ROADMAP.md` named Antigravity as the tool that writes code from prompts. The project is moving to OpenCode.
- **Options:**
  - A. Keep Antigravity in the builder and AI-loop instructions.
  - B. Use OpenCode for those instructions.
- **Decision:** Adopt option B. The builder line and both “How to run the AI loop” references now name OpenCode.
- **Reason:** The repository should name the tool the project actually uses and keep one consistent workflow.
- **Consequences:** Agent instructions and the ROADMAP builder flow now refer to OpenCode. No OpenCode configuration or workflow file is added in this change. Reverting to another builder would need a new decision; no Antigravity reference remains in `ROADMAP.md`.

## D-003 — No live trading path

- **Date:** 2026-12-25
- **Problem:** A trading engine could grow a real-money execution path while the strategy is unproven. That is outside the project's stated purpose and creates a safety boundary that is easy to cross accidentally.
- **Options:**
  - A. Include a live path behind a switch or configuration.
  - B. Have no live path at all: backtest, paper and MT5 demo only.
- **Decision:** Adopt option B. No live order path, live credentials or live-account branch will exist. Orders are allowed only on an MT5 demo account.
- **Reason:** It matches `STRATEGY.md` §1 and `ROADMAP.md`. The project succeeds if it honestly finds no edge, and real money is explicitly outside the roadmap. A configuration switch is weaker than removing the path.
- **Consequences:** `execution_guard` checks demo status, the kill switch and attached protection before every order. The broker package is demo-only and cannot be reached directly by strategy. Any future proposal for live trading requires a new decision and a ROADMAP change, not a flag. The paper path does not receive order-capable objects.

## D-004 — Repository stays public for now

- **Date:** 2026-12-26
- **Problem:** `ROADMAP.md` required the repository to stay private, but the owner has decided to keep it public for now.
- **Options:**
  - A. Keep the repository private as originally required.
  - B. Keep the repository public for now.
- **Decision:** Adopt option B. Repo stays public for now, by owner decision on 26 December 2026. Never commit secrets.
- **Reason:** The repository owner decided to keep the repository public for now.
- **Consequences:** Both private-repo requirements in `ROADMAP.md` now state the public-for-now decision and the no-secrets rule. Secrets, credentials, account numbers and `.env` must never be committed, and `.env` remains ignored by git. No strategy or risk rule changes.

## Open Questions

These items remain undefined or contradictory. No value is to be guessed. The demo loop question is new; OQ-21 is retained below as resolved.

| ID | Area | Open question |
|---|---|---|
| OQ-01 | Commission | Value and charging model: per lot, per side or round turn, currency, and treatment in sizing. ROADMAP Phase 4 uses a no-commission test fixture while Phase 5 requires commission from config. |
| OQ-02 | Slippage | Value, units, fixed or distribution-based, where it applies at entry, exit and gaps, and how the cost-stress scenario models it. |
| OQ-03 | Holiday calendar | Authoritative US and UK source and version, full-day versus half-day/early-close treatment, date/time-zone basis, and whether expected closures count as data gaps. |
| OQ-04 | Historical spread | Source, granularity, sampling moment, fixed versus actual spread, how the ask side is reconstructed, and the policy for missing spread. |
| OQ-05 | Historical data source and time zone | Broker export versus Dukascopy or another source, exact instrument, source time zone and DST handling, fields, coverage and retrieval method. |
| OQ-06 | ATR calculation | `STRATEGY.md` §10 names ATR for the order-block flag but does not define the smoothing method, source timeframe, gap/missing-bar handling or rounding. |
| OQ-07 | Broker and account confirmation | Exness is proposed only. Broker entity/server, demo account type, netting versus hedging, account currency, leverage, margin, filling rules and broker stop constraints are unconfirmed. |
| OQ-08 | Symbol discovery | How to choose and confirm the gold symbol when suffixes or multiple candidates exist, and how that interacts with the position limit. |
| OQ-09 | Price side and spread mechanics | Whether MT5 M1 OHLC represents bid, ask, mid or last; how ask bars are constructed historically; how the `STRATEGY.md` §4 spread maps to broker points; and when it is sampled. |
| OQ-10 | Broker server time | Who establishes the server time zone and DST rules, how that is verified, and how conversion behaves at DST changes. |
| OQ-11 | Candle and boundary convention | Open versus close timestamps, when a bar counts as closed, inclusivity at session and trading-day boundaries, and duplicated or missing DST times. |
| OQ-12 | Config scope and Phase 0 | Phase 0 requires populated config and a `pytest` run, but `settings.yaml`, `logging.yaml` and the tests are empty and no test command exists yet. What completes Phase 0, where do config loading and validation live, and which settings belong in config, code or live broker data? |
| OQ-13 | Strategy/risk contract | The exact `evaluate` inputs, what risk state is passed in, how a risk denial becomes a rejection, and how an approved size reaches execution are not defined beyond the package boundaries in `ARCHITECTURE.md`. |
| OQ-14 | Currency conversion | Risk sizing and reporting use USD terms. If account or reporting currency differs, the conversion source, rate and timestamp are undefined. |
| OQ-15 | Risk semantics | Whether daily loss includes floating profit/loss and costs, when it is measured, how the kill-switch peak is defined and sampled, and when the switch re-arms or resets. See `STRATEGY.md` §9. |
| OQ-16 | State persistence | Path, format and atomicity for daily counters, kill-switch state, simulated paper positions and recovery after a crash or restart, given `data/` and `logs/` are gitignored. |
| OQ-17 | Kill file | Exact filename and location, whether it only blocks new orders or also affects position management, who clears it, and how it is reported. |
| OQ-18 | Reconnection and order uncertainty | Heartbeat and staleness threshold, retry/backoff/stop rules, unknown order-result handling, reconciliation identifiers, and whether disconnection changes open-position handling. |
| OQ-19 | Failed required exits | What happens when a strategy-required exit cannot be sent because of disconnection or order rejection, and how the operator is alerted. |
| OQ-20 | Logging and audit | Event names and field schemas, file formats, rotation/retention, and whether logs are an authoritative recovery source. The injected logger interface is decided; these details are not. |
| OQ-22 | Environment and dependencies | Environment variable names and login mechanism, time-zone database provisioning on Windows, package metadata and dependency versioning. `pyproject.toml` and `requirements.txt` are empty. |
| OQ-23 | Demo trading loop location | The tree contains `paper_trading/runner.py` but no demo runner or demo script. Where the demo loop lives, and how it shares strategy and the guarded execution path without exposing orders to paper, is undecided. |
| OQ-24 | Drawdown kill switch and open positions | Does the demo drawdown kill switch in `STRATEGY.md` §9 also close or reduce open positions, or only block orders that open or increase a position? `ARCHITECTURE.md` exempts closing and reducing orders from both kill switches. |
| OQ-25 | Entry-price validation timing | Entry is the next M1 open (`STRATEGY.md` §6), so the entry price is unknown when the trigger candle closes. Where and when are the spread filter (`STRATEGY.md` §4), stop-distance limits, minimum reward to risk and lot size (`STRATEGY.md` §8 and §9) checked over that unknown entry price, and what happens if the next open fails a check? |

### Resolved during setup

| ID | Status | Question and resolution |
|---|---|---|
| OQ-21 | Resolved by this change | Residual Antigravity references in the ROADMAP AI loop. The builder line and both AI-loop mentions now name OpenCode; the ID is kept for traceability. |
