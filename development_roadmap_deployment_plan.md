# HASANXBT (`@hasanxbt`) XAU/USD Trading Bot — Roadmap (`ROADMAP.md`)

**Current Date:** December 17, 2026  
**Project:** `hasanxbt_bot` (Version 1 — `XAU/USD`, London session model, `1H` / `15m` / `5m` / `1m`)  
**Safety Posture:** `live_trading_enabled: false` by default; `ai_module.enabled: false` by default; no profitability optimization before rule verification and demo testing.

---

## 1. Status Legend
* **`[COMPLETED]`** — Implemented in the codebase and verified by unit/smoke checks.
* **`[IN PROGRESS / PARTIAL]`** — Core structure or adapter logic exists, but end-to-end validation with real historical `XAU/USD` data or live MT5 terminal testing has not yet been completed.
* **`[PENDING]`** — Planned in the next steps once demo logs and baseline behavior are reviewed.
* **`[PLANNED / FUTURE]`** — Scheduled only after earlier baseline and demo gates are satisfied.

---

## 2. Development Phases & Current Project Status

### Phase 1: Strategy Extraction & Technical Requirements `[COMPLETED]`
* Audited 24 transcripts (`Days 2–19` covering 18 unique course days + standalone `Sep 13, 2026` gold strategy session) and produced `hasanxbt_trading_strategy_technical_blueprint.docx` and `STRATEGY.md`.

### Phase 2: System Architecture & Configuration `[COMPLETED]`
* Designed modular package layout (`config/config.yaml`, `src/config.py`, `src/data_feed.py`, `src/indicators.py`, `src/strategy.py`, `src/risk_manager.py`, `src/execution.py`, `src/portfolio.py`, `src/backtester.py`, `src/walk_forward.py`, `src/ai_model.py`, `src/logger.py`, `src/main.py`).
* Enforced `live_trading_enabled: false` by default and externalized credentials to `.env` (`.env.example`).

### Phase 3: Market Data Resampling, Warm-Up & Indicators `[COMPLETED — CODE & UNIT TESTS; PENDING REAL-DATA TUNING]`
* Implemented `normalize_ohlcv_df`, `CSVMarketDataFeed`, `resample_ohlcv` (closed left-labeled resampling with incomplete-bar trimming), `verify_mtf_warmup`, and `classify_session_and_window` (`UTC`, `Asia/Karachi`, `America/New_York`).
* Implemented anti-lookahead fractal swings (`detect_confirmed_swings`), `BOS`/`CHOCH` bias (`detect_structure_bias`), 3-candle `FVG` and `OB` detectors (`detect_fvgs_and_obs`), zone tap check (`has_bullish_or_bearish_zone_tap`), breaker close check (`detect_breaker_close`), liquidity sweep check (`detect_liquidity_sweep`), rejection candle check (`is_rejection_candle`), and `~50%–66%` Fib check (`compute_fib_confluence`).

### Phase 4: Strategy Engine & Risk Management `[COMPLETED — CODE & UNIT TESTS; PENDING REAL-DATA VALIDATION]`
* Implemented `HasanxbtStrategyEngine` (`src/strategy.py`) evaluating session/holiday filters, risk limits, optional AI gate, HTF bias, LTF sweeps/breakers/candles/Fib, conflicting-signal guard, `min_rr`, and dynamic `1R` sizing.
* Implemented `RiskManager` (`src/risk_manager.py`) and `PortfolioState` (`src/portfolio.py`) with `0.5%` default `1R` risk, `2.0` min R:R, max `2` trades/day, max `2%` daily loss, max `1` open position, and configurable `50%` partial close / breakeven / trailing toggles (disabled by default).

### Phase 5 & 6: Backtesting, Walk-Forward & Logging `[COMPLETED — CODE & SMOKE RUNS; PENDING REAL XAUUSD DATASET]`
* Implemented `SimulatedExecutionEngine` (`src/execution.py`), `Backtester` (`src/backtester.py`), `run_walk_forward` (`src/walk_forward.py`), and `BotLogger` (`src/logger.py`) writing `logs/bot.log`, `logs/signals.jsonl`, and `logs/trades.csv`.

### Phase 7: MT5 Demo-Account Integration `[IN PROGRESS — ADAPTERS WRITTEN; PENDING LIVE MT5 TERMINAL RUN]`
* Added `MT5DemoDataFeed` and `MT5DemoExecutionAdapter` with demo-account checks (`ACCOUNT_TRADE_MODE_REAL` blocked) and `live_trading_enabled: false` safety locks.
* **User-Led Testing Next:** You will connect the bot to your MetaTrader 5 demo account, monitor signals, entries, exits, SL/TP, and risk behavior, and collect `logs/signals.jsonl`, `logs/trades.csv`, and `logs/bot.log` for review.

### Phase 8 & 9: AI Evaluation, Optimization & Live Readiness `[PLANNED / FUTURE]`
* `OptionalAIFilter` (`src/ai_model.py`) remains disabled (`enabled: false`) until baseline rules are verified and out-of-sample tests justify any filtering layer.

---

## 3. Remaining Tasks, Backtesting & Validation Procedures

1. **Historical `XAU/USD` Backtesting (`[PENDING]`):**
   * Load multi-month `1m` `XAU/USD` OHLCV data into `data/raw/` with sufficient warm-up bars prior to evaluation.
   * Run chronological in-sample, out-of-sample, and walk-forward passes including spread, slippage, and commission.
   * Evaluate win rate, profit factor, max drawdown, expectancy (`R` and `$`), net return, long vs. short breakdown, London window behavior (`~12:00 PM PKT / 3:00 AM NY`), R-multiple distribution, and consecutive wins/losses.
2. **MT5 Demo Testing & Log Collection (`[IN PROGRESS]`):**
   * Run against an MT5 **demo** account only (`live_trading_enabled: false`).
   * Verify tick/bar feed updates, `1R` lot calculations, SL/TP placement, rejection/error logging (`logs/bot.log`, `logs/signals.jsonl`), and closed trade records (`logs/trades.csv`).
3. **Post-Demo Rule & Parameter Review (`[PENDING]`):**
   * Inspect collected demo/backtest logs first to confirm the bot executes the documented strategy accurately before considering parameter refinements or optional AI gating.

---

## 4. Known Issues, Limitations & Live Deployment Gate

### Known Limitations & Technical Risks
* **No Live MT5 Terminal Verification Yet:** The MT5 adapter code has not yet been executed against a live MT5 terminal session in this environment.
* **Approximated Price-Action Thresholds:** Swing lookbacks, FVG/OB definitions, sweep penetration, and rejection-candle ratios use configurable defaults rather than hard-coded numbers from the transcripts.
* **Time & DST Sensitivity:** New York session boundaries shift with US Daylight Saving Time while PKT (`UTC+5`) does not; `ZoneInfo` conversions must stay properly configured on the host machine.
* **Strategy vs. Execution Fidelity:** `has_bullish_or_bearish_zone_tap` is currently evaluated on `TradeSignal.zone_tap` without forcing a mandatory hard block unless configured, and `MT5DemoExecutionAdapter.manage_and_check_exits` currently delegates SL/TP monitoring to the broker rather than issuing remote position modifications/partial closes.

### Criteria Before Any Potential Live Deployment (`[PLANNED / FUTURE]`)
1. Strategy rules and signals are confirmed to match the intended `XAU/USD` London methodology with zero unintended look-ahead or sizing bugs.
2. Historical in-sample, out-of-sample, and walk-forward backtests with realistic spread, slippage, and commission are reviewed.
3. MT5 demo testing runs cleanly with verified logging (`logs/bot.log`, `logs/signals.jsonl`, `logs/trades.csv`), accurate `1R` position sizing, and acceptable drawdown/risk behavior.
4. You explicitly authorize enabling live execution after reviewing demo and backtest results.