# Futures Trading

TradingView Pine Script v6 tools for mapping MGC, MNQ, and MES. The scripts draw session VWAP, fair value gaps, support/resistance, Fibonacci retracement, overnight high/low, and the opening range, then recommend an entry, stop, and two targets when a higher-quality confluence setup appears.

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

Keep overnight bars visible on the chart so the overnight high and low can form. On futures charts that usually means leaving electronic / extended hours on.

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
| Orange step lines | Overnight high / low (`1800-0930` America/New_York) |
| Blue step lines | Opening range high / low (default first 30 minutes of RTH) |
| Dotted silver lines | Optional round numbers |
| Yellow / orange / fuchsia / white Fib lines | Retracement of the latest confirmed swing; 0.618 is emphasized, 0.66 and 0.702 are white |
| LONG / SHORT label | Confirmed confluence setup, with the score |
| CHoCH / BOS label | Change of character or break of structure |
| Blue / red / green lines | Recommended entry, stop, TP1, and TP2 |
| Top-right table | Bias, structure, last BOS / CHoCH, confluence count, overnight range, opening range, and active levels |

Gray chart background marks bars outside the selected session.

## How a setup is scored

A long recommendation needs long bias and a bullish confirmation candle. A short recommendation needs short bias and a bearish confirmation candle.

**Bias**
- Long: bullish structure state after a bullish BOS or CHoCH, or higher high plus higher low before the first shift
- Short: bearish structure state after a bearish BOS or CHoCH, or lower high plus lower low before the first shift
- BOS means price closed through the latest swing in the direction of the current trend
- CHoCH means price closed through the latest swing against the current trend, which marks a possible reversal
- Session VWAP and higher-timeframe VWAP add confluence. They do not decide the trade direction by themselves

**Confluences** (each can be turned off)
- Price reacts at an open FVG in the trade direction
- Price reacts at support or resistance, including session high/low, previous-day levels, overnight high/low, opening-range high/low, and optional round numbers
- VWAP hold or reclaim for longs; VWAP reject or loss for shorts
- Structure agrees with the trade, including the current BOS / CHoCH trend state
- Higher-timeframe VWAP agrees with the trade
- Price reacts at a Fibonacci retracement of the latest swing

Default minimum is 4 confluences. If you disable some toggles, the script lowers the required count so it never asks for more confluences than are enabled.

**Quality filters**
- Wait until the opening range finishes before a new RTH setup
- Require a reaction at an FVG or S/R location, including overnight and opening-range levels
- After a BOS or CHoCH, wait for a later bar before a new setup. The shift bar itself is not an entry
- Allow a continuation setup only when price retests the opening range, overnight high/low, previous-day high/low, or prior session high/low and closes back beyond that level
- Higher-timeframe VWAP alignment is optional and off by default. Leave it off when that VWAP is far from price
- Skip the lunch window, `1200-1330` America/New_York
- Allow one recommended setup per session day
- After that setup is stopped out, or after an opposite CHoCH, allow one opposite-direction setup the same session

These filters are meant to cut the chart down toward higher-quality ideas. Turn any of them off if a market is too quiet.

**Fibonacci**
- Anchored to the latest confirmed pivot high and pivot low
- Up swing: retracement is measured down from the swing high; a long counts when price tags an enabled level and closes back above it
- Down swing: retracement is measured up from the swing low; a short counts when price tags an enabled level and closes back below it
- Default levels are 0.382, 0.500, 0.618, 0.66, and 0.702; 0.236 and 0.786 are optional
- Reaction tolerance defaults to 4 ticks

**Levels**
- Entry: confirmation close, or the tagged FVG midpoint if that input is on
- Stop: beyond the tagged FVG or S/R zone that justified the entry, plus a tick buffer. The latest swing is used only when no FVG or zone was tagged. A setup is skipped if that stop is wider than 1× ATR(14)
- TP1 / TP2: next opposing FVG, S/R, overnight level, or opening-range level that is at least 50 / 100 points from entry; otherwise those fixed point targets. Set a point minimum to `0` to fall back to the R multiple of the stop

Only one recommended setup stays active at a time. It ends at stop, TP2, session flatten (strategy), or the max-age input. With **One setup per session day** on, a finished setup does not free the chart for a second recommendation that same session.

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

- Default size is 2 contracts so TP1 can scale out 50% and TP2 can take the rest. Set **Contracts** to `1` if you trade one micro, and set **TP1 exit percent** to `100` if you do not want a partial exit
- Default targets are at least 50 points for TP1 and 100 points for TP2, independent of the stop. On 1 contract that is `$100` / `$200` on MNQ, `$250` / `$500` on MES, and `$500` / `$1,000` on MGC
- Default setup max age is 80 bars so a 5-minute trade can stay open through most of the cash session. **Flatten at session end** still closes any open strategy trade at the session close
- Stops sit beyond the entry FVG or zone. Set **Maximum stop distance** to `0` to allow wider stops, or raise it above `1.0` if too many setups are skipped
- Default starting capital is `$25,000`
- Default leverage is 20× (`margin_long` / `margin_short` = 5). In **Properties**, that shows as **Long leverage** and **Short leverage**. Leave those at `20` for a `$25,000` micro backtest. Do not enter `0`; TradingView rejects that value
- Default commission is `$0.62` per contract per side; default slippage is 1 tick
- Change commission and slippage in Strategy Tester **Properties** if your costs differ
- Pyramiding is off; one position at a time
- Orders process on bar close so the fill matches the confirmation close
- Optional flatten at session end cancels working orders and closes the position
- If stop and target are both inside the same bar, the tester fill depends on TradingView’s bar magnifier / OHLC path
- Strategy Report needs simulated fills. If it says trades are required, confirm the strategy is on the chart, leverage is high enough for the micros, and the quality filters still allow a setup

Backtest MNQ, MES, and MGC separately. A setting that is quiet on MES can be noisy on MNQ. Judge the result by profit factor and average win versus average loss, not win rate alone.

## Manual check

1. Load the indicator on MNQ 5-minute with overnight bars visible.
2. Confirm session VWAP, open FVGs, S/R zones, Fib levels, overnight high/low, and opening range draw.
3. Confirm no LONG or SHORT label prints during the opening range or lunch window.
4. Wait for a BOS or CHoCH, then a later pullback into an FVG or S/R reaction. Confirm the LONG or SHORT label prints after that pullback, with Entry, SL, TP1, and TP2 in the table.
5. In Strategy Tester, read **Total trades** together with the setup count. With 2 contracts, a stop before TP1 usually appears as two losing trades.
6. Confirm the table marks **Day setup** as Used after that label. If that setup stops out, or an opposite CHoCH prints, **Day setup** should show Reversal, and one opposite setup may print later in the same session. The **Shift** row should show the latest BOS or CHoCH.
7. Load the strategy on the same symbol and inputs, then run Strategy Tester.
8. Repeat on MGC and MES after adjusting minimum FVG ticks if the chart is too busy or too empty.

## Limits

- Pine cannot see order flow or resting liquidity. FVG and S/R are price-structure approximations.
- Higher-timeframe VWAP uses `request.security` without lookahead. The current higher-timeframe bar can still update until that bar closes.
- Previous-day levels use the completed prior daily bar.
- Overnight high/low need overnight bars on the chart. An RTH-only chart leaves those levels empty.
- Drawings are capped so the script stays inside TradingView object limits. Leave **Keep mitigated FVGs** off unless you need the history.
