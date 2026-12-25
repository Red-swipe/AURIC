# STRATEGY: London Gold Sweep, Version 1

This file is the rulebook. If code and this file disagree, the code is wrong. Nobody, human or AI, changes a rule without writing it in the Change Log at the bottom.

Every rule is marked one of two ways:

* **SOURCE**: taken from the HASAN TRADES (@hasanxbt) strategy blueprint.
* **CHOICE**: the blueprint did not define it, or defined it too loosely to code. We picked a value. It is a hypothesis, not Hasan's rule and not proven.

## 1. Scope

| Item | Value | Basis |
|---|---|---|
| Symbol | XAUUSD | SOURCE |
| Model | London gold session, Asian range sweep | SOURCE |
| Entry timeframe | M5 | CHOICE |
| Bias timeframes | H4 and D1 | SOURCE (CHOICE to drop W1 in v1) |
| Money | Backtest, paper, MT5 demo only. No live code path | CHOICE |

Out of scope for v1: forex, BTC, the full AMD model, range trading outside London, countertrend trades, AI filters, parameter optimisation.

## 2. Time

* Store every timestamp in UTC. CHOICE
* London window centre: **08:00 Europe/London**, tolerance 20 minutes, so 07:40 to 08:20. SOURCE for the window, CHOICE for the anchor.
  * The source says 12:00 PM PKT, 3:00 AM New York. That matches 08:00 London in summer. In winter, 08:00 London is **1:00 PM PKT**. Never hardcode PKT.
  * Test fixed 12:00 PKT separately as variant V1.
* Asian range: all candles from 00:00 UTC until 07:40 Europe/London. CHOICE
* Trading day for D1 and H4 candles rolls at 17:00 America/New_York. CHOICE
* Trade counters reset on the London calendar date. CHOICE
* Broker server time is usually not UTC. Convert it on the way in.

## 3. Candles

* Source data is M1. Build M5, H4 and D1 from it. CHOICE
* Only closed candles can create a signal. SOURCE for candle close confirmation.
* A swing high is a high strictly above the highs of 2 candles on each side. A swing low is the mirror. It exists only **after** the 2 right side candles close. CHOICE

## 4. Daily filters (all must pass)

1. Not a US or UK market holiday. SOURCE for avoiding holidays.
2. Asian data has no gap longer than 5 minutes. CHOICE
3. Asia is ranging: `abs(asia_close minus asia_open) / (asia_high minus asia_low) <= 0.50`. CHOICE. One sided days are logged and skipped, because the source gives no codable rule for the "internal move".
4. Spread at entry is 0.50 USD or less. CHOICE

## 5. Bias

On H4, take the last two confirmed swing highs and last two confirmed swing lows. CHOICE

* **Bullish**: both highs and lows are rising. SOURCE (higher highs, higher lows)
* **Bearish**: both are falling. SOURCE
* **None**: anything else. No trade.

D1, measured the same way, must not point the opposite direction. CHOICE

## 6. Long entry

Every step in order.

1. Bias is bullish. SOURCE
2. **Sweep**: an M5 candle that opens inside the 07:40 to 08:20 window trades at least 0.30 USD below the Asian low. CHOICE for the size
3. **Reclaim**: that candle or one of the next 2 closes back above the Asian low. CHOICE
4. **Trigger**, one of:
   * **A, Breaker close** (primary). SOURCE for the idea, CHOICE for the geometry. Find the last confirmed M5 swing high before the sweep candle. The breaker level is the high of the last bullish candle at or before that swing high. An M5 candle closes above it.
   * **B, Rejection candle**. SOURCE for the idea, CHOICE for the ratios. A candle from the sweep or reclaim step has a lower wick of at least 50% of its range, closes in the top third of its range, and closes above the Asian low.
5. The trigger candle closes by 09:00 Europe/London. CHOICE
6. Enter at market on the next M1 open. CHOICE

A and B are tested as **separate strategies**. Never merge their results.

## 7. Short entry

Exact mirror: bearish bias, sweep at least 0.30 above the Asian high, close back below it, then a close below the bearish breaker level, or a rejection candle with a long upper wick closing in the bottom third.

## 8. Stop and target

| Item | Long rule | Basis |
|---|---|---|
| Stop, trigger A | Lowest low since the sweep, minus 0.50 USD | SOURCE for location, CHOICE for buffer |
| Stop, trigger B | Rejection candle low, minus 0.50 USD | SOURCE, CHOICE |
| Stop distance limits | Skip if under 1.50 or over 15.00 USD | CHOICE |
| Target | Asian high | SOURCE (liquidity target) |
| Minimum reward to risk | 2.0, otherwise skip | SOURCE |
| Maximum target | Cap at 4R | SOURCE (1:2 to 1:4) |
| Time exit | Close any open trade at 16:00 New York | CHOICE |

Shorts mirror this. The stop sits above the high, the target is the Asian low.

Baseline has **no partial close, no breakeven, no trailing**. The source calls this common but leaves it optional. Test it as variant V2: close 50% at 1R and move stop to entry. No trailing until "structure trailing" is defined.

## 9. Risk

| Rule | Value | Basis |
|---|---|---|
| Risk per trade | 0.5% of equity | CHOICE. Source examples use up to 5%, which is far too aggressive for an unproven system |
| Trades per day | 2 maximum | CHOICE |
| Open positions | 1 maximum | CHOICE |
| Daily loss stop | 1% | CHOICE |
| Demo kill switch | Stop all trading at 10% drawdown from peak | CHOICE |

Lot size:

```
risk_usd = equity * 0.005
lots_raw = risk_usd / (stop_distance_usd * contract_size + commission_per_lot)
lots     = floor lots_raw to broker volume_step
if lots < volume_min: SKIP the trade
```

**Never round up to the minimum lot.** Read `contract_size`, `volume_step` and `volume_min` from the broker.

## 10. Recorded, not filtered

Log these on every signal so we can later see whether they matter. They do not block trades in v1.

* **Fib**: entry inside 50% to 66% retracement of the last confirmed swing wave. SOURCE
* **FVG**: bullish when `low[i] > high[i-2]`, bearish mirrored. CHOICE for geometry
* **Order block**: last opposite candle before a candle whose range is at least 1.5 times ATR(14). CHOICE

## 11. Variants allowed

| ID | Change from baseline |
|---|---|
| A, B | The two triggers |
| V1 | Window fixed at 12:00 PKT all year |
| V2 | Partial at 1R plus breakeven |
| V3 | Require Fib flag |
| V4 | Require FVG or order block flag |

Change one thing at a time. Any new variant gets written here **before** it is run.

## 12. Change Log

| Date | Rule | Old | New | Reason |
|---|---|---|---|---|
