# HASANXBT (`@hasanxbt`) XAU/USD Trading Bot — Strategy Specification (`STRATEGY.md`)

**Source Corpus:** 24 logged transcripts from **HASAN TRADES (`@hasanxbt`)** — Free Trading Course (`Days 2–19`, covering 18 unique course days with `Day 2` counted once and `Day 1` not included) plus the standalone *The Easiest Gold Trading Strategy to Become Profitable (2026)* session (`Sep 13, 2026`).  
**Version 1 Bot Scope:** **Gold (`XAU/USD`)** focused on the **London session model** (`~12:00 PM PKT` / `3:00 AM NY` / `11:00 AM Dubai`), using `1H`, `15m`, `5m`, and `1m` timeframes with live trading disabled by default.

> **Epistemic Labels Used Throughout This File**
> - **`[EXPLICIT]`** — Directly stated, demonstrated, or explained in one or more logged transcripts.
> - **`[INTERPRETATION / DEFAULT]`** — Quantitative/engineering formula, threshold, or default parameter introduced to make a concept executable in Python without altering the underlying strategy logic.
> - **`[MISSING / CLARIFICATION]`** — Underspecified rule, parameter, or transcript cutoff that requires user confirmation or empirical validation before live deployment.

---

## 1. Strategy Philosophy & Core Methodology

1. **Session & Time Discipline (`[EXPLICIT]`):** Rather than trading randomly or forcing trades during quiet, dead, or holiday markets, anchor analysis and execution to active market sessions (`Asian`, `London`, `New York`) and specific windows (especially the London gold window around `12:00 PM PKT` / `3:00 AM NY` / `11:00 AM Dubai`, with roughly `±10–20` minutes tolerance).
2. **Liquidity, Structure & Price Delivery (`[EXPLICIT]`):** Price seeks liquidity pools (swing highs/lows, equal highs/lows, session extremes, range boundaries) and reacts around structural zones (order blocks, fair value gaps, supply/demand zones, flip zones, and breaker blocks).
3. **Process Over Single-Trade Outcome (`[EXPLICIT]`):** Evaluate trade quality by whether pre-trade rules and setup criteria were followed rather than judging a single trade's win or loss. No strategy wins 100% of the time, and emotional/impulse sizing on "special" trades undermines long-term expectancy.
4. **Validation Before Capital Risk (`[EXPLICIT]`):** Test rules across historical data (e.g., 3–6 months of backtesting on a replay/historical environment) and paper/demo testing before risking live capital.
5. **Baseline Rule Preservation (`[INTERPRETATION / DEFAULT]`):** Version 1 preserves the documented methodology as the baseline and keeps any optional AI module or profitability optimization disabled until baseline execution and validation are verified.

---

## 2. Multi-Timeframe Analysis & Session Playbooks

### 2.1 Multi-Timeframe Hierarchy (`[EXPLICIT]` & `[INTERPRETATION / DEFAULT]`)
* **Higher Timeframes (`1W`, occasional `1M`, `1D`, `4H` in transcripts; `1H` as v1 HTF bias anchor in `config/config.yaml`):**
  * Establish overall directional bias (`BULLISH`, `BEARISH`, or `RANGE` / consolidation), major liquidity levels (such as prior highs/lows or equal highs/lows), range boundaries/midpoints, and primary zones. `[EXPLICIT]`
  * In Version 1 code (`src/backtester.py`, `src/walk_forward.py`, `src/strategy.py`), `1H` is resampled from `1m` bars as `htf_bias_tf` while `5m` is the default `entry_tf` (`15m` and `1m` also supported in `config.yaml`). `[INTERPRETATION / DEFAULT]`
* **Lower Timeframes (`1H`, `15m`, `5m`, `1m`):**
  * Refine zones and wait for entry triggers once price taps a marked area. `[EXPLICIT]`
  * Higher-timeframe (`1D`/`4H`) levels or broader intraday/swing moves are often refined on `1H` or `15m`, whereas session scalps/intraday setups often refine on `5m` or `1m`. `[EXPLICIT]`
  * **Warm-Up & Anti-Look-Ahead Requirement (`[INTERPRETATION / DEFAULT]`):** Resample `1m` bars using closed left-labeled buckets (`label="left"`, `closed="left"`), drop trailing incomplete buckets (`drop_incomplete_last_bar=True`), and ensure enough `1m` history is loaded so `1H`/`15m`/`5m` bars and swing/zone detectors have sufficient warm-up without looking ahead.

### 2.2 Session Profiles & London Gold Model (`[EXPLICIT]`)
* **Asian Session Profiles:** Classified primarily as **Range-Bound** (oscillating between an Asian high and low) or **One-Sided / Expansion** (trending strongly in one direction early in the session).
* **London Session Gold Model:**
  * Anchored around **`12:00 PM PKT`** (`3:00 AM NY` / `11:00 AM Dubai`), with roughly **`±10–20` minutes** tolerance (`london_window_tolerance_min: 20` default in `config.yaml`).
  * When Asia ranged, London often sweeps/manipulates a side of the range and expands toward the opposite extreme (potentially continuing into New York if moved to breakeven/risk-free).
  * When Asia was one-sided, London typically forms an internal high/low and delivers an internal move toward nearby liquidity/zones.
* **AMD / Power of Three:**
  * **Accumulation:** Consolidation/range building liquidity.
  * **Manipulation:** Sweep/fakeout beyond a range edge, session extreme, or liquidity pool into a zone.
  * **Distribution:** Expansion leg following manipulation.

---

## 3. Price-Action Concepts, Indicators & Detection Logic

| Concept / Indicator | Transcript Logic (`[EXPLICIT]`) | Quantitative / Code Implementation (`[INTERPRETATION / DEFAULT]`) |
| :--- | :--- | :--- |
| **Market Structure & Bias** | Bullish = higher highs/lows; Bearish = lower highs/lows; Ranging = sideways consolidation; tracks structural breaks/shifts (`BOS` / `CHOCH`). | `detect_structure_bias()` uses confirmed swings (`swing_left_bars=3`, `swing_right_bars=3` default) and latest closed bar to classify `BULLISH`, `BEARISH`, `RANGE`, or `NEUTRAL`, plus `BOS`/`CHOCH` labels. |
| **Liquidity Pools & Sweeps** | Resting liquidity at prior swing highs/lows, equal highs/lows (`EQH`/`EQL`), session highs/lows, and range edges; sweeps pierce the level before reversing/expanding. | `detect_liquidity_sweep()` checks if the latest closed bar penetrates past the latest confirmed swing low/high by at least `sweep_min_penetration_pips` (`1.0` pip default) while closing back above the swing low (bullish sweep) or below the swing high (bearish sweep). |
| **Supply & Demand / Order Blocks (OB)** | Origin zones of strong bullish/bearish moves; OBs act as points of interest when aligned with bias/liquidity. | `detect_fvgs_and_obs()` flags opposing prior candles before directional displacement bars (`BULL_OB` / `BEAR_OB`) up to `ob_max_lookback_bars=20` (default). |
| **Fair Value Gaps (FVG)** | Three-candle price imbalances/gaps left during impulsive moves; price may retrace to react/rebalance. Inverse FVGs (`IFVG`) are explicitly not traded (`trade_inverse_fvg: false`). | `detect_fvgs_and_obs()` checks `low[i] > high[i-2]` (bullish FVG) and `high[i] < low[i-2]` (bearish FVG) with gap `>= fvg_min_gap_pips * pip_size` (`2.0` pips default). |
| **Flip Zones & Breaker Blocks** | Flip zones reflect support/resistance role reversal; breaker blocks flip polarity after a break and require a **candle close** beyond the breaker level rather than intrabar anticipation. | `detect_breaker_close()` checks whether the prior closed bar broke a swing level and the latest closed bar closed back across that level (`breaker_require_close=True` default), returning `invalidation_price`. |
| **Rejection / Confirmation Candle** | Secondary confirmation candle at a zone when not waiting for a full breaker; requires a tighter stop past the recent swing extreme. | `is_rejection_candle()` checks directional close (`c > o` for LONG; `c < o` for SHORT) with wick `>= 0.5 * body`. |
| **Fibonacci Retracement** | Measured across major directional waves after signs of topping/bottoming; `~50%–66%` / `61%–66%` (`61.8%`) retracement band; favored above `15m` (e.g., `1H`/`4H`). | `compute_fib_confluence()` checks whether current close lies within `[fib_min_ratio, fib_max_ratio]` (`0.50` to `0.66` default) of the latest high-low swing span. |
| **Sessions & Measure Tools** | TradingView Sessions indicator, Measure tool, Fibonacci tool, and FX Replay backtesting simulator. | `classify_session_and_window()` computes `UTC`, `Asia/Karachi` (`UTC+5`), and `America/New_York` (DST-aware) times, session labels, and `±20` min window around `12:00` PKT. |

---

## 4. LONG & SHORT Entry Conditions

### 4.1 LONG Entry Conditions
1. **Session & Guardrails (`[EXPLICIT]` / `[INTERPRETATION / DEFAULT]`):** Market is not in a dead/holiday filter block (`skip_dead_or_holiday`), and risk guards allow a new trade (`open_positions < max_open_positions`, `trades_today < max_trades_per_day`, `daily_loss_pct < max_daily_loss_pct`).
2. **Directional Bias (`[EXPLICIT]` / `[INTERPRETATION / DEFAULT]`):** HTF bias is `BULLISH` (and/or aligned with bullish range-low/session sweep expansion).
3. **Liquidity Sweep & Zone Tap (`[EXPLICIT]` / `[INTERPRETATION / DEFAULT]`):** Downside liquidity sweep is detected (`sweep["bullish_sweep"] == True`), and zone tap state (`has_bullish_or_bearish_zone_tap(..., "LONG")`) is evaluated; optionally aligned with `~50%–66%` Fibonacci confluence and London window timing.
4. **Entry Trigger (`[EXPLICIT]`):**
   * *Primary:* Bullish breaker block confirmed on closed candle (`breaker["direction"] == "LONG"` with `breaker_require_close=True`), stop at breaker invalidation level.
   * *Secondary (`allow_single_candle_entry=True` default):* Bullish rejection candle confirmed on closed bar, stop placed tightly at recent swing low lookback (`tight_stop_swing_lookback=5` default).
5. **R:R & Sizing Gate (`[INTERPRETATION / DEFAULT]`):** Computed R:R `>= min_rr` (`2.0` default) and dynamic `1R` lot size `> 0`.

### 4.2 SHORT Entry Conditions
1. **Session & Guardrails (`[EXPLICIT]` / `[INTERPRETATION / DEFAULT]`):** Market is not in a dead/holiday block, and risk guards allow a new trade.
2. **Directional Bias (`[EXPLICIT]` / `[INTERPRETATION / DEFAULT]`):** HTF bias is `BEARISH` (and/or aligned with bearish range-high/session sweep breakdown).
3. **Liquidity Sweep & Zone Tap (`[EXPLICIT]` / `[INTERPRETATION / DEFAULT]`):** Upside liquidity sweep is detected (`sweep["bearish_sweep"] == True`), and zone tap state (`has_bullish_or_bearish_zone_tap(..., "SHORT")`) is evaluated; optionally aligned with `~50%–66%` Fibonacci confluence and London window timing.
4. **Entry Trigger (`[EXPLICIT]`):**
   * *Primary:* Bearish breaker block confirmed on closed candle (`breaker["direction"] == "SHORT"` with `breaker_require_close=True`), stop at breaker invalidation level.
   * *Secondary (`allow_single_candle_entry=True` default):* Bearish rejection candle confirmed on closed bar, stop placed tightly at recent swing high lookback (`tight_stop_swing_lookback=5` default).
5. **R:R & Sizing Gate (`[INTERPRETATION / DEFAULT]`):** Computed R:R `>= min_rr` (`2.0` default) and dynamic `1R` lot size `> 0`.

---

## 5. Stop-Loss, Take-Profit, Exit & Trade Management Rules

* **Dynamic `1R` Position Sizing (`[EXPLICIT]`):** Never use fixed lots across trades with different stop distances. Define fixed `1R` risk (`0.5%` of account equity default in `config.yaml`), compute stop distance in pips (`|entry - stop_loss| / pip_size`), and size lots so a full stop equals `1R`:
  $$\text{Risk}_{1R} = \text{Equity} \times \text{risk\_per\_trade\_pct}$$
  $$\text{Lots}_{\text{raw}} = \frac{\text{Risk}_{1R}}{\text{Stop\_Pips} \times \text{Pip\_Value\_Per\_Lot}}$$
  floored to `lot_step` (`0.01`) and requiring `>= min_lot` (`0.01`).
* **Stop-Loss & Take-Profit (`[EXPLICIT]` & `[INTERPRETATION / DEFAULT]`):**
  * Stop-loss sits at objective invalidation (breaker invalidation level or tight recent swing extreme on single-candle entries).
  * Transcripts target key liquidity pools and typically aim for **`1:2` to `1:4` R:R** (`[EXPLICIT]`), with a `2.0` minimum R:R filter (`min_rr: 2.0`) and `tp_price = entry + risk_dist * min_rr` as the baseline target calculation (`[INTERPRETATION / DEFAULT]`).
* **Exits, Partials, Breakeven & Trailing (`[EXPLICIT]` & `[INTERPRETATION / DEFAULT]`):**
  * Exits occur on `STOP_LOSS` or `TAKE_PROFIT` (or manual/structural invalidation).
  * Transcripts describe taking `50%` partial profit around `1R` / nearest liquidity hurdle, moving stop to breakeven (risk-free), and trailing along structure `[EXPLICIT]`; in `config.yaml`, `partial_close_enabled`, `move_to_be_enabled`, and `trail_stop_enabled` are **disabled (`false`) by default** until validated `[INTERPRETATION / DEFAULT]`.
* **Daily & Exposure Limits (`[INTERPRETATION / DEFAULT]`):** Default caps are `max_trades_per_day: 2`, `max_daily_loss_pct: 0.02` (`2%` of starting daily equity), and `max_open_positions: 1`.

---

## 6. Complete `IF-THEN` Trading Rules

* **IF** `is_dead_or_holiday` is `True` **OR** `open_positions >= max_open_positions` **OR** `trades_today >= max_trades_per_day` **OR** `daily_loss_pct >= max_daily_loss_pct` **THEN** reject/do not enter a trade. `[EXPLICIT]` / `[INTERPRETATION / DEFAULT]`
* **IF** `ai_module.enabled` is `True` **AND** `ai_filter_passed` is `False` **THEN** reject signal (`REJECT_AI_FILTER`). `[INTERPRETATION / DEFAULT]`
* **IF** HTF bias is `BULLISH` **AND** a bullish liquidity sweep occurs **AND** (a bullish breaker closes OR single-candle confirmation is enabled and prints a bullish rejection candle) **AND** `rr >= min_rr` **AND** `lots > 0` **THEN** emit `LONG` signal. `[EXPLICIT]` / `[INTERPRETATION / DEFAULT]`
* **IF** HTF bias is `BEARISH` **AND** a bearish liquidity sweep occurs **AND** (a bearish breaker closes OR single-candle confirmation is enabled and prints a bearish rejection candle) **AND** `rr >= min_rr` **AND** `lots > 0` **THEN** emit `SHORT` signal. `[EXPLICIT]` / `[INTERPRETATION / DEFAULT]`
* **IF** both `LONG` and `SHORT` conditions trigger on the same evaluation **THEN** reject as `REJECT_CONFLICTING_SIGNALS`. `[INTERPRETATION / DEFAULT]`
* **IF** an open position reaches `>= 1.0R` and `partial_close_enabled` / `move_to_be_enabled` / `trail_stop_enabled` are enabled in config **THEN** execute the configured management step(s). `[EXPLICIT]` / `[INTERPRETATION / DEFAULT]`

---

## 7. Assumptions, Interpretations & Unresolved Questions

1. **Exact Price-Action Math (`[MISSING / CLARIFICATION]`):** The transcripts do not specify exact fractal lookback lengths, FVG minimum gap sizes, OB candle rules, sweep penetration thresholds, or rejection-candle wick ratios; current values in `config.yaml` (`3/3` swings, `2.0` pip FVG gap, `1.0` pip sweep, `0.5x` wick ratio) are `[INTERPRETATION / DEFAULT]` approximations.
2. **Breaker Close vs. Retest & Strict London Window Lock (`[MISSING / CLARIFICATION]`):** Whether entries should wait for a retest back into a breaker/zone vs. bar-close signal evaluation, and whether `LONDON` trades outside `±20` min of `12:00 PM PKT` should be hard-blocked (`REJECT_OUTSIDE_LONDON_WINDOW`) rather than merely flagged on `TradeSignal.in_london_window`, remain open for confirmation.
3. **Leverage vs. Per-Trade Risk (`[EXPLICIT]` contradiction between Day 2 & Day 16):** Day 2 warns that `100x` leverage can wipe small accounts on minor moves relative to exposure, whereas Day 16 states `10x–2000x` leverage does not blow an account if `1R` position sizing is enforced. Code enforces `1R` position sizing and broker margin/account checks (`[INTERPRETATION / DEFAULT]`).
4. **Partial Close / Breakeven Default State (`[MISSING / CLARIFICATION]`):** Day 16/19 discuss `50%` partial close and breakeven around `1R`, while v1 testing defaults these toggles to `false` until baseline backtest/demo results are reviewed.
5. **Truncated Transcripts & Visual Presets (`[MISSING / CLARIFICATION]`):** Several transcripts end mid-stream (`Day 2`, `Day 14` before `48:00` Fib settings, `Day 15`, `Day 16`, `Day 17`, `Day 18`), and exact visual indicator settings on screen are not present in text.