# Broker and Data

## Scope and status

AURIC is **MT5 demo only**. There is no live trading path. The broker code and data pipeline are empty placeholders; this document defines the behaviour they must implement and the facts that must be verified before implementation.

**Exness is proposed, not confirmed.** Every Exness-specific detail below is `UNVERIFIED` until it has been checked on the actual demo account or against the broker's current documentation. A broker fact must never be copied from a marketing page into code without that check.

## Broker and account details to confirm

All of the following are `UNVERIFIED`:

- Broker entity, demo server and terminal build.
- Demo account type, account currency, leverage and margin rules.
- Whether the account is netting or hedging, and the resulting behaviour for open positions.
- The exact gold symbol name and any broker suffix.
- Contract size, volume minimum, volume step, volume maximum, digits, tick size and tick value.
- Minimum stop distance, freeze level, allowed filling modes and other order constraints.
- Broker server time zone, its DST rules and how the offset is confirmed.
- M1 history depth, retention, export limits and whether spread or tick data is available.

These gaps are tracked in `DECISIONS.md` as OQ-07, OQ-08 and OQ-10.

## Symbol discovery

The broker's gold symbol is not hardcoded to a guessed name such as `XAUUSD`, because a broker may use a prefix or suffix.

- `brokers/exness/symbols.py` discovers candidates from the connected demo terminal and reads their symbol specifications.
- The selected symbol is confirmed by its broker metadata and recorded with the specification snapshot used for the session.
- If there is no candidate, or more than one plausible candidate, the adapter stops and reports the candidates. It must not silently choose the first match.
- The selection rule, confirmation owner and interaction with the position limit remain open (OQ-08).
- Exact MT5 symbol API calls and metadata fields are `UNVERIFIED`.

## Contract size and volume rules

Contract and volume rules are read from the broker at runtime. They are not constants in this repository.

- `symbols.py` reads the broker's contract size and permitted volume rules and supplies them as data to risk sizing.
- `position_sizing.py` sizes using those supplied values according to `STRATEGY.md` §9. The broker adapter does not calculate a lot size.
- If a required specification is missing, non-positive or inconsistent, the affected trading path fails closed rather than substituting a value.
- The adapter never rounds up to a minimum volume and never changes broker limits to make a trade fit.
- A specification snapshot is refreshed on reconnect and after a restart. Stale or unreadable specifications block new orders.
- Any conversion between the broker's account currency and the risk formula is `UNVERIFIED` (OQ-14).

## Bid, ask and spread

Bid and ask are separate prices and must stay separate wherever costs affect a result.

- A long entry buys at the ask and exits by selling at the bid. A short entry sells at the bid and exits by buying at the ask.
- Quote sides must not be collapsed into one "price" in execution or simulation code.
- Whether MT5 M1 OHLC bars represent bid, ask, last or another series is `UNVERIFIED` (OQ-09). That must be established on the demo feed before the data is used.
- If historical OHLC is bid-based, constructing the ask side requires a spread source. Fixed versus actual spread, sampling time and reconstruction of ask-side bars are unresolved (OQ-04 and OQ-09).
- The entry spread test is defined in `STRATEGY.md` §4. How it maps to broker points and the exact moment it is sampled are open (OQ-09).
- Spread is not assumed to be zero when the data is missing. What to do with missing spread data remains open (OQ-04).
- Spread must not be charged twice, for example once in a bar series and again as a separate fee.
- Live execution uses the broker's current bid/ask at the decision point; historical and simulated runs may only use the historical quote information that is actually available.

## Broker server time to UTC

All timestamps inside AURIC are stored and processed in UTC. Broker server time is usually not UTC and must be converted on the way in, for both history and live data.

- The conversion helper lives in `market_data/sessions.py`; the broker adapter calls it at the boundary instead of treating raw broker timestamps as UTC.
- The broker's server time zone and DST rules must be established and documented. They are `UNVERIFIED` until confirmed (OQ-10).
- A fixed numeric offset must not be assumed to hold all year. DST changes can create skipped or repeated local times.
- The source time zone for any historical export must be known independently of the live server time and recorded with the data (OQ-05).
- Raw broker timestamps and their converted UTC values must be distinguishable so conversion happens once.
- DST transitions are mandatory test cases. A timestamp that cannot be resolved unambiguously stops processing rather than being guessed.

## M1 history requirements

The required history depth and instrument are defined in `ROADMAP.md` Phase 1.

- Raw data must contain the required continuous M1 history for the selected gold symbol, including the sessions needed by `STRATEGY.md` §2.
- The historical data source is not chosen (OQ-05). Broker export and Dukascopy are candidates, not decisions.
- The source time zone, DST convention and export method must be confirmed and recorded with the dataset (OQ-05).
- Each record must provide a timestamp and OHLC values with a documented price side. Spread availability must be reported separately; it cannot be inferred from OHLC without confirmation.
- Raw files are retained unchanged under `data/raw/`. Derived data under `data/processed/` must be reproducible from them.
- Availability from an Exness demo terminal, including history limits and download constraints, is `UNVERIFIED`.

## Ingestion, validation and resampling

- `market_data/ingestion.py` validates the raw schema, normalizes timestamps to UTC, sorts records and removes duplicate timestamps. It records the source, time zone and gap report.
- Duplicate timestamps must not silently overwrite a conflicting record; a conflict is a data error.
- Gaps are reported, never filled with invented candles. Which closures are expected and which gaps are missing data depends on the holiday calendar (OQ-03) and the data policy (OQ-05).
- `market_data/candles.py` enforces candle validity and the closed-candle rule. A candle is usable only after its period has closed according to `STRATEGY.md` §3.
- `market_data/timeframes.py` builds higher timeframes from closed M1 data using the sessions and trading-day boundaries in `market_data/sessions.py`. It must not produce an incomplete higher-timeframe candle.
- No synthetic bars, zero-volume filler bars or forward-filled timestamps are acceptable.

## Reconnection and restart behaviour

The exact retry intervals, heartbeat threshold and backoff policy are unresolved (OQ-18). The required safety behaviour is:

- While disconnected or while connection state is unknown, no new order is sent.
- On reconnect, the adapter re-establishes the terminal session, confirms the account is still a demo account, refreshes symbol specifications and account state, and reads open positions and orders before doing anything else.
- Missed M1 history is backfilled with overlap, converted to UTC, deduplicated and checked for gaps before the strategy resumes.
- An order whose result is unknown after a timeout is not blindly retried. Its identifiers are used to reconcile the order and position state first.
- Restart restores persisted risk and kill-switch state before evaluating a new trade. Paper mode restores its simulated state. The storage format and location are unresolved (OQ-16).
- A failed required exit is surfaced to the operator and logged. The escalation policy is unresolved (OQ-19).
- Every disconnect, reconnect, rejected order, unknown outcome and recovery action is logged through the injected `Logger` interface so it can reach `logs/bot.log`. The logger is implemented by `monitoring` and injected by the script, not imported by the broker package.

## Demo-only safety

- `execution_guard` checks a fresh account snapshot for demo mode immediately before every order. A cached startup check is not sufficient.
- The guard also checks the kill-switch state and the presence of both an attached stop and target. No order reaches the broker if any check fails or is unavailable.
- On restart, open positions and orders are read before any new decision or order.
- A kill file stops new orders; its exact name and semantics are unresolved (OQ-17).
- There is no live-account branch and no live credential requirement. An account that is not demo is refused.
