# Specialist-Universe Research — Combined Summary (2026-12-01)

Question (Ahmad): instead of analysing/trading the whole market, specialise in a few
tokens — study how they move and what triggers them — to maximise profit with
minimal losses. Verdict: the direction is right, and the strongest immediate gains
come from the BLACKLISTS, not the shortlists. Both legs agree on ZEC as a loser.

Details: FUTURES.md and POLYESTER.md in this folder.

## Futures pump bot (5m / >=4% pump-follow)

- Headline correction: only 44 research trades across 48 symbols in 58 days, and
  38 of 44 are ONE candle (2026-11-23 13:55 UTC, market-wide spike). The pooled
  +2.03%/trade, 89% win is largely one hour counted ~38 times. No symbol passes
  "positive both months + trustworthy n".
- Watchlist (forward paper-track only, all small-n): TIA, MANA, 1000PEPE, SAND,
  NEAR, UNI, AXS (tiered in FUTURES.md).
- Per-coin rule found: trailing stop helps TIA/SAND/NEAR/UNI but HURTS 1000PEPE
  (keep fixed TP3 for PEPE). Pooled trailing conclusion does not hold per-coin.
- Blacklist (firm): BULLAUSDT (live: 6 trades, 0% win, -10.78; ex-BULLA the live
  bot is +8.78 instead of -2.00), ZEC (n=7, -0.71/trade, 29% win), COMP
  (negative both months), live repeat stop-outs ARIA / ICNT / GWEI / AKE.
- Pooled behaviour: median dip before a win -1.02% — stops tighter than ~1.5%
  shake out winners.

## Polyester spot RSI (5m, buy <30, sell >55, guard ON)

- KEEP (positive at sell>55 in both per-pair windows): SOL (only pair positive in
  every window), BCH, SHIB, ETC, HYPE, AVAX, DOGE (decayed, weakest keep),
  ARB (provisional, 19 RTs total).
- DROP: XAUT (loses every window/threshold), ZEC (worst in fresh W4 window),
  BTC (positive only in the tiny 2.5-day founding window; negative in all three
  longer windows, W4 win 30.4%), LTC, BNB, USDC (structural, no range vs fees).
- WATCH: ETH (decaying +2.61 -> -2.36 across windows), XRP, WLD, POL, BONK;
  ADA/LINK/TRX never measured per-pair.
- Per-pair sell thresholds supported: BCH -> 60, AVAX -> 60, SHIB -> 55;
  everything else stays 55. Portfolio-level 55-vs-60 flips by window (regime noise).
- Caveats: all windows are the same falling November regime; backtests use 0.20%
  RT fees vs 0.30% live, putting DOGE/AVAX/ETC within noise of breakeven on W4
  alone. Proper validation (POLYESTER.md §4): frozen 60-90 days, hard
  in/out-of-sample split + an uptrend sub-period, live fees + profit floor,
  pre-stated confirmation rule.

## Cross-bot agreement

- ZEC loses on BOTH strategies — drop everywhere, highest confidence.
- Specialist edge so far = removing known losers. Shortlists are hypotheses for
  forward paper-tracking, not sizing-up lists.

## Recommended next step (needs Ahmad's go-ahead; nothing changed yet)

1. Apply the blacklists only: futures bot excludes BULLA/ZEC/COMP (+ live repeat
   losers via the existing guardrail), Polyester excludes XAUT/ZEC/BTC/LTC/BNB/USDC.
   This is the low-risk, evidence-backed half.
2. Forward paper-track the watchlists (futures TIA/MANA/PEPE/SAND/NEAR/UNI;
   Polyester ETH/XRP/WLD/POL/BONK + first per-pair reads on ADA/LINK/TRX).
3. Revisit sizing/specialist-only trading after 30+ forward trades per name.
