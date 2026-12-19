# Futures Confluence Scripts

TradingView Pine Script v6 tools for mapping MGC, MNQ, and MES. The scripts draw session VWAP, fair value gaps, support/resistance, and Fibonacci retracement, then recommend an entry, stop, and two targets when enough of those confluences line up.

These scripts do not place broker orders. They are chart tools for review and alerts. They are not financial advice.

## Files

- [`pine/confluence_indicator.pine`](pine/confluence_indicator.pine) — live overlay, labels, table, and alerts
- [`pine/confluence_strategy.pine`](pine/confluence_strategy.pine) — same rules, plus Strategy Tester entries and exits

Use the same inputs on both scripts if you want the chart recommendation and the backtest to match.

## Add a script in TradingView

1. Open the chart for `MGC1!`, `MNQ1!`, or `MES1!` (or the continuous contract you trade).
2. Open **Pine Editor**.
3. Create a new indicator or strategy, delete the placeholder text, and paste the matching `.pine` file.
4. Click **Save**, then **Add to chart**.
5. Open the script settings to change session, timeframe filters, and risk inputs.

The indicator can fire alerts for a new long setup, a new short setup, stop hit, TP1 hit, TP2 hit, and setup expiry.

## What the chart shows

| Drawing | Meaning |
| --- | --- |
| Orange line | Session VWAP |
| Orange / gray bands | VWAP ±1 and ±2 volume-weighted standard deviations |
| Aqua step line | Higher-timeframe VWAP (default 60-minute) |
| Teal box | Bullish fair value gap, still open |
| Maroon box | Bearish fair value gap, still open |
| Green / red zone | Pivot support / resistance |
| Green / red step lines | Session low / high |
| Circles | Previous day high, low, and close |
| Dotted silver lines | Optional round numbers |
| Yellow / orange / fuchsia Fib lines | Retracement of the latest confirmed swing; 0.618 is emphasized |
| LONG / SHORT label | Confirmed confluence setup, with the score |
| Blue / red / green lines | Recommended entry, stop, TP1, and TP2 |
| Top-right table | Bias, structure, confluence count, and active levels |

Gray chart background marks bars outside the selected session.

## How a setup is scored

A long recommendation needs long bias and a bullish confirmation candle. A short recommendation needs short bias and a bearish confirmation candle.

**Bias**
- Long: close above session VWAP, and structure is higher high plus higher low
- Short: close below session VWAP, and structure is lower high plus lower low

**Confluences** (each can be turned off)
- Price reacts at an open FVG in the trade direction
- Price reacts at support or resistance, including session high/low, previous-day levels, and optional round numbers
- VWAP hold or reclaim for longs; VWAP reject or loss for shorts
- Structure agrees with the trade
- Higher-timeframe VWAP agrees with the trade
- Price reacts at a Fibonacci retracement of the latest swing

Default minimum is 3 confluences. If you disable some toggles, the script lowers the required count so it never asks for more confluences than are enabled.

**Fibonacci**
- Anchored to the latest confirmed pivot high and pivot low
- Up swing: retracement is measured down from the swing high; a long counts when price tags an enabled level and closes back above it
- Down swing: retracement is measured up from the swing low; a short counts when price tags an enabled level and closes back below it
- Default levels are 0.382, 0.500, and 0.618; 0.236 and 0.786 are optional
- Reaction tolerance defaults to 4 ticks

**Levels**
- Entry: confirmation close, or the tagged FVG midpoint if that input is on
- Stop: beyond the FVG, zone, or swing that invalidates the idea, plus a tick buffer
- TP1 / TP2: next opposing FVG or S/R that still pays at least 1.5R / 2.5R; otherwise the fixed R fallback

Only one recommended setup stays active at a time. It ends at stop, TP2, session flatten (strategy), or the max-age input.

## Suggested starting inputs

Tick size defaults to `syminfo.mintick`. MNQ and MES are 0.25. MGC is 0.10. Override tick size only if the chart symbol reports the wrong minimum tick.

| Market | 1–5 min | 15 min |
| --- | --- | --- |
| MNQ | Session RTH or Globex, min FVG 4 ticks, zone width 8 ticks, pivot 5/5 | Same, pivot 4/4, min FVG 6 ticks |
| MES | Session RTH or Globex, min FVG 4 ticks, zone width 6 ticks, pivot 5/5 | Same, pivot 4/4, min FVG 4 ticks |
| MGC | Session RTH or Globex, min FVG 5 ticks, zone width 8 ticks, pivot 5/5 | Same, pivot 4/4, min FVG 6 ticks |

Round-number steps, when enabled with step `0`, default to 100 for MNQ, 25 for MES, and 10 for MGC.

Session choices:
- **RTH**: `0930-1600` America/New_York
- **Globex**: `1800-1700` America/New_York
- **Custom**: any TradingView session string

## Strategy tester notes

- Default size is 2 contracts so TP1 can scale out 50% and TP2 can take the rest
- Default commission is `$0.62` per contract per side; default slippage is 1 tick
- Change commission and slippage in Strategy Tester **Properties** if your costs differ
- Pyramiding is off; one position at a time
- Orders process on bar close so the fill matches the confirmation close
- Optional flatten at session end cancels working orders and closes the position
- If stop and target are both inside the same bar, the tester fill depends on TradingView’s bar magnifier / OHLC path

Backtest MNQ, MES, and MGC separately. A setting that is quiet on MES can be noisy on MNQ.

## Manual check

1. Load the indicator on MNQ 5-minute.
2. Confirm session VWAP, open FVGs, S/R zones, and Fib levels draw.
3. Wait for a LONG or SHORT label and confirm Entry, SL, TP1, and TP2 print in the table.
4. Load the strategy on the same symbol and inputs, then run Strategy Tester.
5. Repeat on MGC and MES after adjusting minimum FVG ticks if the chart is too busy or too empty.

## Limits

- Pine cannot see order flow or resting liquidity. FVG and S/R are price-structure approximations.
- Higher-timeframe VWAP uses `request.security` without lookahead. The current higher-timeframe bar can still update until that bar closes.
- Previous-day levels use the completed prior daily bar.
- Drawings are capped so the script stays inside TradingView object limits. Leave **Keep mitigated FVGs** off unless you need the history.
