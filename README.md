# Specialist Bot v1 — README

**STATUS: ARCHIVED / STOPPED (2026-12-06).** Ahmad stopped this research line
and removed the bot from his server. This repository is the sole archive of the
bot and its research (see `research/`). Not running, not maintained.

One bot, two researched strategies, a small studied universe, shared risk
control. Built from `~/workspace/specialist-research/` (see DESIGN.md).
**PAPER ONLY.** There is no live-order code anywhere in this project and no
API keys are used or needed. Existing bots (futures-pump-bot, polyester-bot)
are untouched.

## Run paper mode (live public prices, fake trades)

```bash
cd ~/workspace/specialist-bot
python3 specialist_bot.py --once     # one poll cycle, then exit
python3 specialist_bot.py            # loop, poll every 60s (POLL_SECONDS to change)
```

- Prices come from Binance **public** REST (futures klines for the pump
  module, spot klines for the RSI module). Only configured symbols are polled.
- Module switches: `FUTURES_MODE=OFF` or `SPOT_MODE=OFF` (default PAPER).
- Safety tripwire: if `DRY_RUN` is set to anything but `true`, the bot
  refuses to start.
- Telegram (optional): set `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` to
  receive entry/exit notifications. Without them every Telegram call no-ops
  and the bot runs normally.
- State lands in `state/`: `positions.json` (restart-safe open positions),
  `journal.csv` (closed trades: module, symbol, entry/exit, reason, PnL),
  `risk_state.json` (daily counters + guardrail blocks).

## Run the replay (offline)

```bash
python3 replay.py                       # full futures trade list, Oct–Nov data
python3 replay.py --symbols TIA SAND    # subset
python3 replay.py --out /tmp/r.csv      # choose the journal output
```

Reads 5m zips from `~/workspace/futures-move-research/data/`. Model: an entry
triggers when a candle's high reaches +4% vs the previous close (fills at the
trigger price, approximating the live bot's 1-minute polling); exits fill at
their SL/TRAIL/TP lines when crossed, TIME exits at the close after 30 min;
4h cooldown per symbol. Latest full run: **16 closed trades, 9 wins, summed
PnL +16.30%** across the six futures trade symbols — a smoke result, not a
performance claim (the research showed most of the period's signal came from
one market-wide spike on 2026-11-23).

## Config layout

- `universe.json` — the single source of truth: per-module trade/watch lists,
  per-coin params, blacklists, and the shared `risk` block (max concurrent
  positions, per-module daily trade caps, daily loss cap, notional per trade,
  guardrail: 2 stop-outs in 24h → symbol blocked 24h).
- `config.py` — loader **plus hard-coded blacklists**. The loader strips any
  blacklisted symbol from the trade/watch lists (with a warning), and the
  paper engine refuses blacklisted symbols again at open time. Editing
  `universe.json` can never un-blacklist a symbol.
- Futures per-coin rules: entry ≥4%/5m capped at 5%, SL −2%, max hold 30 min,
  4h cooldown; trailing (arm +3%, trail 1.5%) for TIA/MANA/SAND/NEAR/UNI;
  **1000PEPE trailing OFF, fixed TP +3%**; AXS watch-only (logs 3%-tier
  signals, never trades).
- Spot per-coin rules: Wilder RSI(14) on 5m, buy <30, falling-knife guard ON
  (entry blocked if the last candle fell more than 1%); sell >60 for BCH/AVAX,
  >55 for the rest; exits also need ≥ +0.40% profit (profit floor). ETH, XRP,
  WLD, POL, BONK and HYPE are watch-only (signals logged, never traded).

## Code layout

| File | What it does |
|---|---|
| `specialist_bot.py` | main loop, per-module polling, env switches |
| `config.py` | universe loader + hard blacklist enforcement |
| `strategies.py` | pure strategy functions (pump entry/exits, RSI, spot exits) |
| `engine.py` | paper positions, journal CSV, positions.json persistence |
| `risk.py` | daily caps, daily loss cap, repeat-loser guardrail (persisted) |
| `feeds.py` | Binance public REST close prices (read-only, keyless) |
| `telegram_stub.py` | optional Telegram notifications; no-op without a token |
| `replay.py` | offline futures replay over local candle zips |
| `tests/test_specialist.py` | acceptance + unit tests (`python3 -m unittest discover -s tests`) — 13 tests, all passing |

## What v1 does NOT do

- **No live trading of any kind** — no order placement, no signed requests,
  no API keys, no testnet either. Paper journal only.
- **Not deployed** anywhere (not on the Oracle server), not pushed to GitHub.
- Does not touch or replace the running futures-pump-bot / polyester-bot.
- No inbound Telegram command polling — `/status`, `/positions`, `/closeall`
  are recognised and their reply text is built, but v1 does not poll Telegram
  for commands; notifications are outbound only.
- Spot module has no stop-loss/max-hold in v1 (the design specifies only the
  RSI exit + profit floor for spot); the shared daily loss cap still stops
  new entries for the day.
- MANA's `filters: true` flag is carried in its config from the research, but
  v1 applies no extra entry filter beyond the 4–5% window — no filter was
  validated strongly enough to encode.
- No new strategy research (ADA/LINK/TRX reads, uptrend validation) — that
  feeds a v2 universe update.
