# Specialist Bot — Design (v1, 2026-12-01)

One bot, two proven strategies, a small studied universe, shared risk control.
Built from: ~/workspace/specialist-research/{SUMMARY,FUTURES,POLYESTER}.md
Replaces nothing yet — both existing bots keep running untouched.
v1 is PAPER-ONLY (DRY_RUN default true, no API keys, no live orders, no deployment).

## Why this shape

- Scanning 124 futures symbols / 20 spot pairs meant most trades were on coins
  never researched (only 2 of 80 live futures trades were on researched symbols).
- The provable edge so far is subtraction: blacklists are firm, shortlists are
  hypotheses. So v1 trades the keep/watch lists in paper, hard-excludes the
  blacklist, and journals everything for the 30+ forward-trades verdict.

## Universe (config-driven, one file: universe.json)

### Futures pump module (Binance USDT perps, paper on public fapi feed)
Trade list: TIA, MANA, 1000PEPE, SAND, NEAR, UNI (AXS watch-only at 3% tier — log, don't trade)
Hard blacklist (never trade, even if added to trade list by mistake):
BULLA, ZEC, COMP, ARIA, ICNT, GWEI, AKE

### Spot RSI module (paper on public spot klines)
Trade list: SOL, BCH, SHIB, ETC, AVAX, DOGE, ARB (HYPE only if a public feed
lists it; otherwise watch-only), 
Hard blacklist: XAUT, ZEC, BTC, LTC, BNB, USDC
Watch-only (log signals, no trades): ETH, XRP, WLD, POL, BONK

## Per-coin rules (from the research, not pooled defaults)

Futures (entry: >=4% in 5m, entry cap 5%, SL -2%, max hold 30 min, 4h cooldown):
- Trailing stop ON (arm +3%, trail 1.5% off peak): TIA, SAND, NEAR, UNI
- Trailing OFF, fixed TP +3%: 1000PEPE (trailing flipped it negative)
- MANA: keep filters on, do not raise entry above 4%
- No stop tighter than 1.5% anywhere (median winner dip is -1.02%)

Spot RSI (14, 5m, buy <30, falling-knife guard ON, profit floor 0.40% on exits):
- Sell >60: BCH, AVAX
- Sell >55: SOL, SHIB, ETC, DOGE, ARB

## Shared core (the "efficient" part)

- One process, one poll loop, ~13 traded symbols total instead of ~144.
- universe.json = single source of truth for lists, per-coin params, blacklist.
  Blacklist check runs BEFORE any strategy logic and cannot be overridden by config.
- Risk manager shared by both modules: max concurrent positions, per-module
  daily trade cap, daily loss cap (stop new entries), repeat-loser guardrail
  (2 SL exits on a symbol in 24h -> blocked 24h, persisted).
- positions.json persistence (restart-safe), trade journal CSV with module,
  symbol, entry/exit, reason, PnL — the forward-test evidence trail.
- Telegram: notifications + /status /positions /closeall, chat-id locked,
  optional (bot runs fine with no token configured).
- Modes: PAPER (default) / OFF per module via .env. Live adapters are out of
  scope for v1 — no order-placement code paths to real accounts.

## Tests v1 must pass

- Blacklist symbols can never open a position (both modules, even if misconfigured).
- PEPE futures position exits at fixed TP and never trails; TIA position trails.
- RSI sell thresholds differ per pair (BCH needs >60, SHIB exits >55).
- Profit floor blocks a spot exit below +0.40%.
- Guardrail blocks a symbol after 2 stop-outs in 24h and persists across restart.
- Replay smoke test on local futures candle data produces a sane journal.

## Not in v1

- Live trading of any kind, deployment to the Oracle server, GitHub push.
- New strategy research (ADA/LINK/TRX per-pair reads, uptrend-regime validation)
  — those feed v2's universe update.
