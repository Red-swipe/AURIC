# Architecture

## Purpose and boundaries

This document defines ownership and dependency direction for AURIC. The module files currently exist as empty placeholders; this is the contract they must follow when implemented.

The non-negotiable boundaries are:

- `src/auric/strategy/strategy.py` is the only place that decides whether a setup is accepted or rejected.
- `src/auric/analysis/` only calculates. It never accepts a trade, sizes a position or touches an order.
- Backtest, paper and the planned demo loop all call the same strategy. None has a private copy of the rules.
- `strategy` never imports `MetaTrader5`, `auric.brokers`, `execution`, backtesting or paper trading.
- `src/auric/brokers/exness/` is the only package allowed to import `MetaTrader5`.
- All timestamps crossing module boundaries are in UTC. Time-zone conversion belongs to `market_data.sessions`.
- There is no live trading path. Demo order safety is enforced in code, not by convention.

## Allowed imports

"Allowed" lists the AURIC packages a package may use. Imports within the same package are allowed where they are acyclic. Third-party libraries are outside this table.

| Package | Owns | Allowed AURIC imports | Must not import |
|---|---|---|---|
| `core` | Shared models, enums and interfaces | Nothing else in AURIC | Any higher layer, concrete broker code or `MetaTrader5` |
| `market_data` | Raw ingestion, candle validity, timeframes and time sessions | `core` | `analysis`, `strategy`, `risk`, `execution`, `brokers`, `backtesting`, `paper_trading`, `monitoring`, `MetaTrader5` |
| `analysis` | Pure market-structure calculations | `core`, `market_data`, other `analysis` modules in an acyclic direction | `strategy`, `risk`, `execution`, `brokers`, `backtesting`, `paper_trading`, `monitoring`, `MetaTrader5` |
| `risk` | Position sizing, account limits and kill-switch state | `core`, `market_data.sessions` | `analysis`, `strategy`, `execution`, `brokers`, `backtesting`, `paper_trading`, `monitoring`, `MetaTrader5` |
| `strategy` | The single trade-decision path and its result values | `core`, `market_data`, `analysis`, `risk` | `execution`, `brokers`, `backtesting`, `paper_trading`, `monitoring`, `MetaTrader5` |
| `execution` | Order lifecycle and the final pre-order safety guard | `core`, `market_data.sessions`, `risk` | `analysis`, `strategy`, `brokers`, `backtesting`, `paper_trading`, `monitoring`, `MetaTrader5` |
| `brokers.exness` | The concrete MT5 demo adapter | `core`, `market_data.sessions`, and the `MetaTrader5` package | `analysis`, `strategy`, `risk`, `execution`, `backtesting`, `paper_trading`, `monitoring` |
| `backtesting` | Historical replay, simulated execution, costs and metrics | `core`, `market_data`, `strategy`, `risk` | `execution`, `brokers`, `paper_trading`, `monitoring`, `MetaTrader5` |
| `paper_trading` | The paper loop and simulated state | `core`, `market_data`, `strategy`, `risk`, `backtesting` | `execution`, `brokers`, `monitoring`, `MetaTrader5` |
| `monitoring` | Logger and report-writer implementations | `core` | `analysis`, `strategy`, `risk`, `execution`, `brokers`, `backtesting`, `paper_trading`, `MetaTrader5` |
| `scripts` | Composition and entry points only | Any package needed to wire an application | No trading rules; no direct broker order calls; `run_paper.py` must not construct an order-capable component |

`execution` and `backtesting` talk to the broker only through interfaces from `core.interfaces`. Concrete broker objects are injected by a composition root. `backtesting` and `paper_trading` share simulation primitives from `backtesting`; they do not share an alternative strategy.

The config files are placeholders, and the location of config loading and validation is unresolved (OQ-12 in `DECISIONS.md`). Calculation modules must receive their inputs rather than read settings files directly.

## Module ownership

### `core`

| Module | Owns |
|---|---|
| `models.py` | Shared domain records and value objects: candles, signals, rejections, account and position snapshots, order intents and result records. No trade-decision logic. |
| `enums.py` | Shared enumerations such as side, timeframe, bias, trigger, trade mode and rejection reason. |
| `interfaces.py` | The contracts at package boundaries, including `Logger`, read-only market-data feeds, broker access and account snapshots. No concrete broker or file-system implementation. |

### `market_data`

| Module | Owns |
|---|---|
| `ingestion.py` | Loading and validating raw M1 records, normalizing their schema, sorting, removing duplicates, reporting gaps and recording provenance. It does not resample or trade. |
| `candles.py` | Candle invariants and closed-candle rules. It never fabricates missing candles. |
| `timeframes.py` | Building higher timeframes only from closed lower-timeframe candles, using the session and trading-day rules owned by `sessions.py`. |
| `sessions.py` | Every time-zone conversion, DST handling, session window, holiday check and trading-day/day-roll calculation, plus the conversion helper used when broker server timestamps enter the system. It contains no strategy decision. |

### `analysis`

Every module here is a calculation over data available at the decision time. It returns measurements or flags and never approves, rejects, sizes or sends an order.

| Module | Owns |
|---|---|
| `structure.py` | Confirmed swings and market-structure primitives. |
| `bias.py` | Higher-timeframe bias derived from confirmed swings. |
| `liquidity.py` | Asian range and type, sweeps and reclaims. |
| `breaker.py` | Breaker-level calculations. |
| `rejection.py` | Rejection-candle geometry. |
| `fibonacci.py` | The recorded Fibonacci flag. |
| `flags.py` | The recorded FVG and order-block flags. The ATR calculation it needs is not yet defined (OQ-06). |

### `strategy`

| Module | Owns |
|---|---|
| `strategy.py` | The only trade-decision path. It evaluates the rules in order, calls `analysis` for facts, calls `risk` for sizing and permission, and returns a `Signal` or a named `Rejection`. It performs no I/O and sends no orders. Callers log its result. |
| `signals.py` | Construction of signal and rejection values and their named reasons. It shapes an accepted result but does not decide whether a setup passes. |

### `risk`

| Module | Owns |
|---|---|
| `position_sizing.py` | Position size from the approved risk inputs, stop distance and broker volume specifications supplied to it. It never contacts the broker, chooses a setup or rounds up to a minimum. The rules are in `STRATEGY.md` §9. |
| `risk_manager.py` | Account-level checks such as trade count, daily loss and open-position limits, using the rules in `STRATEGY.md` §9 and the day boundaries in §2. It can size or block a decision but cannot choose a direction or setup. |
| `kill_switch.py` | The current demo drawdown kill-switch state and a read-only check of whether new trading is blocked. It does not choose trades. State semantics and persistence remain open (OQ-15 and OQ-16). |

### `execution`

| Module | Owns |
|---|---|
| `execution_guard.py` | The final gate before any order can reach a broker. For orders that open or increase a position, it independently blocks on both the manual kill file and the drawdown kill switch (`STRATEGY.md` §9), and verifies the demo account and an attached stop and target. For orders that only close or reduce a position, it verifies the demo account and a freshly read open position so they can never open or reverse one; neither kill switch blocks them and they need no stop or target. It fails closed and logs refusals through the injected logger. It never sizes or selects a trade. |
| `order_manager.py` | Turning an approved order intent into a broker request, submitting it only after `execution_guard` allows it, and recording and reconciling the broker result. It cannot bypass the guard. |

### `brokers.exness`

This is a demo adapter. Broker behaviour and every unconfirmed Exness detail are documented in `BROKER_AND_DATA.md`.

| Module | Owns |
|---|---|
| `connection.py` | MT5 terminal connection lifecycle, health and reconnect primitives, and access to raw broker time. It does not convert directly or make trading decisions. |
| `symbols.py` | Symbol discovery and runtime reading of contract and volume specifications. |
| `account.py` | Account snapshot, demo/account-mode status, and reading open positions and orders. |
| `orders.py` | Broker-side order validation and sending, stop and target attachment, and mapping broker order results. It logs errors and rejections through the injected logger. It never sizes a trade. |

### `backtesting`

| Module | Owns |
|---|---|
| `engine.py` | Replaying historical data in time order and calling the same `strategy/strategy.py` used by paper and demo. It owns no separate trade rules. |
| `simulator.py` | Simulated entries, exits and fill ordering, including the fill rules in `ROADMAP.md` Phase 5. It does not decide signals. |
| `costs.py` | Spread, slippage and commission models applied from supplied assumptions. It contains no hardcoded values; the unresolved assumptions are tracked in `DECISIONS.md`. |
| `metrics.py` | Result metrics and breakdowns computed from simulated trades. |

### `paper_trading`

| Module | Owns |
|---|---|
| `runner.py` | The paper loop: consume a read-only market feed, advance only on closed candles, call the shared strategy and risk code, simulate fills without sending orders, persist enough state to handle disconnects and restarts, and log through the injected logger. It never imports a concrete broker or `execution`. |

### `monitoring`

| Module | Owns |
|---|---|
| `logger.py` | The implementation of the `core.interfaces.Logger` contract. It formats and routes structured events to the configured destinations. It contains no trading logic. |
| `reporting.py` | Writing result reports and trade records from data supplied by an engine or runner. It does not read trading state to make decisions. |

### `scripts`

| Module | Owns |
|---|---|
| `download_data.py` | Wiring the chosen data source to raw-data ingestion. It may use read-only broker data access through an interface, but no order path. |
| `run_backtest.py` | Constructing the backtest engine, strategy, risk state, logger and report writer, then running a historical test. It does not construct a broker or execution component. |
| `run_paper.py` | Constructing a read-only market feed, strategy, risk state, paper runner and logger. It must never construct `order_manager`, `execution_guard` or an order-capable broker client. |

There is no demo script or demo runner in the current tree. Where that loop lives is OQ-23 in `DECISIONS.md`. Wherever it is placed, it must use the same strategy and the guarded execution path.

## Logging contract

`core/interfaces.py` defines `Logger`. The contract is a small structured-event interface: `debug`, `info`, `warning` and `error` methods, each receiving an event name and optional fields. Implementations decide routing and formatting; callers do not know file paths.

- `monitoring/logger.py` implements the interface.
- `scripts` create the logger implementation and inject it into every component that needs it: broker adapter, execution, risk, paper runner, backtest engine and future demo orchestration.
- Runtime modules depend only on `core.interfaces.Logger`. They do not import `monitoring`, open log files directly or hardcode destinations.
- Rejected orders, guard refusals, broker errors and reconnect events are logged through this interface. `monitoring` routes them according to its configuration, including the paths required by `ROADMAP.md` Phase 8.
- Logging must not contain passwords, account numbers, tokens or other secrets. Log schemas and retention remain open (OQ-20).

## Order safety and the kill switch

Every order must follow this path:

```
approved order intent -> execution_guard -> order_manager -> broker interface -> brokers.exness
```

No other path may call a broker order method. Both kinds of order go through `execution_guard` immediately before reaching the broker, with different checks:

**Orders that open or increase a position** are refused unless `execution_guard` has checked all of the following:

1. The drawdown kill switch (`STRATEGY.md` §9) is not blocking new trading.
2. The manual kill file is not active.
3. The account is a demo account.
4. The order has both an attached stop and an attached target.

Both the manual kill file and the drawdown kill switch are independent blocks: if either one is active, the order is refused. These checks are repeated immediately before every opening or increasing order.

**Orders that only close or reduce an existing position** are refused unless `execution_guard` has checked both of the following:

1. The account is a demo account.
2. The order is verified against a freshly read open position, so it can never open or reverse one.

Neither the drawdown kill switch nor the manual kill file blocks closing or reducing orders, and these orders need no stop or target. They still do not bypass the guard.

If any applicable check fails, or its state is unavailable or stale, the guard refuses the order, logs the refusal through the injected logger, and returns without calling the broker. The exact kill-file name and semantics remain OQ-17.

`execution` may import `risk.kill_switch` and query its current state through the read-only API. `execution_guard` must never be able to reset, clear or bypass the kill switch. The same risk state is used by `risk_manager`; persistence is unresolved (OQ-16). The demo/account mode and the open position used to verify a closing or reducing order come from fresh broker snapshots obtained through a core interface, not from values cached at startup.

The broker adapter still validates the request and may refuse malformed input, but that is defence in depth. It does not replace the guard. There is no live-account branch.

## Data flow

All paths begin with UTC-normalized, validated data. Only closed candles are visible to `analysis` and `strategy`.

### Shared decision step

```
closed bars + current time + account/risk state
    -> strategy/strategy.py
        -> analysis/* for measurements
        -> risk/* for size and permission
    -> Signal or Rejection (with named reason)
```

`strategy/strategy.py` is called identically by every path below. The caller logs the returned result through the injected logger.

### Backtest

```
raw historical data
    -> market_data (sessions, ingestion, candles, timeframes)
    -> strategy -> risk -> Signal or Rejection
    -> backtesting.engine and simulator/costs
    -> metrics and trade records
    -> scripts/run_backtest.py passes results to monitoring.reporting
```

Backtesting never imports `execution`, `brokers` or `MetaTrader5`.

### Paper

```
read-only live feed
    -> market_data (UTC conversion, validation, closed bars)
    -> strategy -> risk -> Signal or Rejection
    -> paper_trading.runner + shared backtesting simulation primitives
    -> injected logger and persisted paper state
```

The paper runner receives a read-only feed and has no order-capable object. It sends no orders.

### Demo

```
read-only market data
    -> market_data -> strategy -> risk -> approved order intent
    -> execution_guard
        open/increase: drawdown kill switch, manual kill file, demo account, stop and target
        close/reduce: demo account, freshly read open position (never opens or reverses)
    -> order_manager
    -> broker interface -> brokers.exness -> MT5 demo
```

The demo loop that drives this flow has no home in the tree yet (OQ-23). No component may add a shortcut around the guard while that location is being decided.

## Open decisions affecting this architecture

Unresolved items that constrain implementation are tracked by ID in `DECISIONS.md`, including candle boundary conventions (OQ-11), the strategy/risk contract (OQ-13), risk-state persistence (OQ-16), reconnection (OQ-18), logging schemas (OQ-20), the demo loop location (OQ-23), drawdown kill-switch behaviour toward open positions (OQ-24) and entry-price validation timing (OQ-25).
