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
| Blue / red / green lines | Recommended entry, stop, TP1, and TP2 |
| Top-right table | Bias, structure, confluence count, overnight range, opening range, and active levels |

Gray chart background marks bars outside the selected session.

## How a setup is scored

A long recommendation needs long bias and a bullish confirmation candle. A short recommendation needs short bias and a bearish confirmation candle.

**Bias**
- Long: close above session VWAP, and structure is higher high plus higher low
- Short: close below session VWAP, and structure is lower high plus lower low

**Confluences** (each can be turned off)
- Price reacts at an open FVG in the trade direction
- Price reacts at support or resistance, including session high/low, previous-day levels, overnight high/low, opening-range high/low, and optional round numbers
- VWAP hold or reclaim for longs; VWAP reject or loss for shorts
- Structure agrees with the trade
- Higher-timeframe VWAP agrees with the trade
- Price reacts at a Fibonacci retracement of the latest swing

Default minimum is 4 confluences. If you disable some toggles, the script lowers the required count so it never asks for more confluences than are enabled.

**Quality filters** (on by default)
- Wait until the opening range finishes before a new RTH setup
- Require a reaction at an FVG or S/R location, including overnight and opening-range levels
- Require higher-timeframe VWAP alignment: longs above it, shorts below it
- Skip the lunch window, `1200-1330` America/New_York
- Allow one recommended setup per session day

These filters are meant to cut the chart down toward one higher-quality idea per day. Turn any of them off if a market is too quiet.

**Fibonacci**
- Anchored to the latest confirmed pivot high and pivot low
- Up swing: retracement is measured down from the swing high; a long counts when price tags an enabled level and closes back above it
- Down swing: retracement is measured up from the swing low; a short counts when price tags an enabled level and closes back below it
- Default levels are 0.382, 0.500, 0.618, 0.66, and 0.702; 0.236 and 0.786 are optional
- Reaction tolerance defaults to 4 ticks

**Levels**
- Entry: confirmation close, or the tagged FVG midpoint if that input is on
- Stop: at least the **Stop risk** dollar amount away from entry, default `$100` for the selected **Contracts**. If the tagged FVG or S/R stop is closer than that, the stop is widened to the dollar distance. If the structure stop would risk more than that amount, the setup is skipped. Set **Stop risk** to `0` to use the structure stop only, which is still skipped when wider than 1× ATR(14)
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
- Default **Stop risk** is `$100` for the selected contract count. On 1 contract that is 50 MNQ points, 20 MES points, or 10 MGC points. On 2 contracts those distances are halved. Commission and slippage are extra, so a stopped trade can print a little over `$100`
- Set **Contracts** on both the indicator and the strategy to the size you trade, or the drawn stop and the backtest stop will not match
- Set **Stop risk** to `0` to use the structure stop only. Then set **Maximum stop distance** to `0` to allow wider stops, or raise it above `1.0` if too many setups are skipped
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
4. Wait for a LONG or SHORT label and confirm Entry, SL, TP1, and TP2 print in the table.
5. Confirm the table marks **Day setup** as Used after that label, and that no second setup prints the same session.
6. Load the strategy on the same symbol and inputs, then run Strategy Tester.
7. Repeat on MGC and MES after adjusting minimum FVG ticks if the chart is too busy or too empty.

## Limits

- Pine cannot see order flow or resting liquidity. FVG and S/R are price-structure approximations.
- Higher-timeframe VWAP uses `request.security` without lookahead. The current higher-timeframe bar can still update until that bar closes.
- Previous-day levels use the completed prior daily bar.
- Overnight high/low need overnight bars on the chart. An RTH-only chart leaves those levels empty.
- Drawings are capped so the script stays inside TradingView object limits. Leave **Keep mitigated FVGs** off unless you need the history.
