# Polyester Specialist-Pair Autopsy — RSI(14) Mean Reversion

**Date:** 2026-12-01 · **Research only — no bot code changed, nothing deployed.**
**Strategy under test:** RSI(14) 5m, buy < 30, sell > 55 (sell > 60 also tested),
falling-knife guard ON (skip buy if close >3% below SMA200 or trailing 24h return < −5%).
Long-only spot, one position per pair, entries/exits on candle closes.

## Sources and what is re-computed vs taken from prior notes

| Window | Source | Data | Status |
|---|---|---|---|
| **W1** — 2.5 days, ~24–27 Nov 2026 | `STRATEGY_RESEARCH.md` (Round 1) | Kraken XBT/ETH/SOL-USD, 720 × 5m candles | Prior notes (BTC/ETH/SOL only) |
| **W2** — 14 days, ~14–28 Nov 2026, market down ~12% | `STRATEGY_RESEARCH_2.md` + `research2_results.json` (Round 2/3) | Coinbase 5m | Prior notes (BTC/ETH/SOL per-pair; XRP/DOGE/ADA/LINK/AVAX/LTC only as a +29.24% aggregate, 148 RTs, 71.6% win, 5/6 pairs positive — per-pair numbers were printed by `research3.py` but never saved) |
| **W3** — ~7.6 days, ending 28 Nov 2026 (2,185 aligned candles) | `RESEARCH4_DIVERSIFICATION.md` + `research4_results.json` (Round 4) | Coinbase 5m, 18 pairs aligned | Prior notes (full per-pair) |
| **W4** — 14 days, ~17 Nov – 1 Dec 2026 (4,033 aligned candles) | **RE-COMPUTED for this report** — `research4.py` re-run unchanged on 2026-12-01 in a scratch copy; raw output saved as `polyester_rerun_20261201_research4_results.json` in this folder | Coinbase 5m, 18 pairs aligned (TRX fetch failed again — no Coinbase data) | **Re-computed** |

All windows use **0.1%/side fees (0.20% per round trip)**. ⚠️ The live bot's own
v5.3 notes put Polyester's actual fee at **0.15%/side (0.30% RT)** — so every
avg %/RT below is ~0.10 points optimistic versus live execution. Pairs with a
backtest avg under ~+0.10%/RT are effectively breakeven live.

Totals are simple sums of per-RT % (per unit of notional, not compounded).
W4 overlaps W2/W3 heavily (it is a rolling update, **not** a clean
out-of-sample window) — treat cross-window agreement as "survived a regime
that kept falling," not as independent confirmation.

## 1. Per-pair table (sell > 55, guard ON)

W3 = Round 4 (~7.6d to 28 Nov) · W4 = re-run (14d to 1 Dec). BTC/ETH/SOL also
show W1 (2.5d) and W2 (14d to 28 Nov) totals.

| Pair | W3: RTs / win% / avg%/RT / total% | W4: RTs / win% / avg%/RT / total% | Earlier windows | Verdict |
|---|---|---|---|---|
| **SOL** | 11 / 81.8 / +0.69 / **+7.61** | 28 / 71.4 / +0.20 / **+5.66** | W1 +3.48 (6 RT, 83%); W2 +6.67 (22 RT, 68%) | **KEEP** |
| **BCH** | 12 / 83.3 / +0.64 / **+7.65** | 24 / 75.0 / +0.37 / **+8.96** | — | **KEEP** |
| **SHIB** | 12 / 83.3 / +0.67 / **+8.06** | 28 / 67.9 / +0.39 / **+10.80** | — | **KEEP** |
| **ETC** | 11 / 81.8 / +0.73 / **+8.01** | 25 / 60.0 / +0.11 / **+2.71** | — | **KEEP** |
| **HYPE** | 10 / 80.0 / +0.93 / **+9.30** | 19 / 68.4 / +0.15 / **+2.91** | — | **KEEP** |
| **AVAX** | 10 / 70.0 / +0.52 / **+5.24** | 26 / 69.2 / +0.10 / **+2.51** | In W2 extra-pairs aggregate (positive group) | **KEEP** |
| **DOGE** | 12 / 91.7 / +0.84 / **+10.02** | 25 / 56.0 / +0.05 / **+1.12** | In W2 extra-pairs aggregate (positive group) | **KEEP (weakest)** |
| **ARB** | 6 / 66.7 / +1.07 / **+6.41** | 13 / 46.2 / +0.18 / **+2.30** | — | **KEEP (provisional, small n)** |
| ETH | 11 / 63.6 / −0.01 / −0.07 | 24 / 54.2 / −0.10 / −2.36 | W1 +2.61 (6 RT, 83%); W2 +1.18 (25 RT, 68%) | WATCH |
| XRP | 14 / 78.6 / +0.65 / +9.15 | 22 / 59.1 / −0.01 / −0.13 | In W2 extra-pairs aggregate (positive group) | WATCH |
| WLD | 8 / 62.5 / +0.78 / +6.21 | 18 / 55.6 / −0.01 / −0.18 | — | WATCH |
| POL | 8 / 75.0 / +0.34 / +2.74 | 25 / 56.0 / −0.02 / −0.56 | — | WATCH |
| BONK | 6 / 66.7 / +0.76 / +4.55 | 16 / 56.2 / +0.06 / +0.89 | — | WATCH |
| ADA | not tested in W3/W4 | not tested in W3/W4 | W2 aggregate only — individual result never saved | WATCH (unmeasured) |
| LINK | not tested in W3/W4 | not tested in W3/W4 | W2 aggregate only — individual result never saved | WATCH (unmeasured) |
| TRX | no Coinbase data (both runs) | no Coinbase data | — | WATCH (unmeasured) |
| BTC | 12 / 66.7 / −0.18 / −2.12 | 23 / 30.4 / −0.30 / **−6.85** | W1 +1.83 (5 RT, 80%); W2 −5.99 (20 RT, 45%) | **DROP** (from this strategy) |
| LTC | 10 / 70.0 / +0.23 / +2.31 | 21 / 57.1 / −0.20 / **−4.20** (sell>60: −8.25) | W2 note: the one slightly-negative pair of the extra six | **DROP** |
| BNB | 12 / 58.3 / +0.19 / +2.22 | 21 / 47.6 / −0.04 / −0.91 | — | **DROP** |
| ZEC | 7 / 57.1 / −0.08 / −0.54 (sell>60: −5.24) | 12 / 41.7 / −0.72 / **−8.62** (sell>60: −12.37) | — | **DROP** |
| XAUT (~PAXG proxy) | 12 / 50.0 / −0.47 / **−5.67** (sell>60: −5.95) | 24 / 41.7 / −0.32 / **−7.56** (sell>60: −6.89) | — | **DROP** |
| USDC | never backtested | never backtested | — | **DROP** (structural, see §2) |

## 2. Specialist shortlist (7 core + 1 provisional)

**SOL, BCH, SHIB, ETC, HYPE, AVAX, DOGE** — plus **ARB as a provisional 8th**.

Reasoning, pair by pair:

- **SOL** — the only pair positive in *every* window tested (W1 +3.48, W2 +6.67,
  W3 +7.61, W4 +5.66) at both sell thresholds in W4. The anchor of the list.
- **BCH** — strongly positive in both per-pair windows (+7.65 / +8.96), best
  W4 avg/RT of the liquid names (+0.37 at 55, +0.54 at 60), and only 17–21%
  entry sync with BTC, so it doesn't just duplicate a BTC position.
- **SHIB** — positive and large in both windows (+8.06 / +10.80), lowest BTC
  correlation of the crypto keeps after BONK (0.67 → 0.58), worst RT in W4
  only −0.77% at sell 55 — its dips snap back instead of cascading.
- **ETC** — positive in both windows (+8.01 / +2.71) with the **lowest entry
  sync vs BTC (8% in W3, 16% in W4)** — the best genuine diversifier on the list.
- **HYPE** — best avg/RT in W3 (+0.93), still positive in W4 (+2.91); shallow
  worst RTs (−0.66 / −1.60). Thinner history than the others — sized as a
  normal member, watched closely.
- **AVAX** — positive everywhere it appears (W3 +5.24, W4 +2.51, and in the
  positive W2 extra-pairs group); one of only two pairs where sell>60 beat
  sell>55 in *both* W3 and W4.
- **DOGE** — positive in both windows, but it decayed hard (W3 +10.02 / 91.7%
  win → W4 +1.12 / 56.0% win, avg +0.05 — below the live-fee breakeven line).
  Kept on its two-window record, flagged as first candidate for demotion.
- **ARB (provisional)** — positive in both windows (+6.41 / +2.30) and the
  lowest W4 entry sync (8%), but only 6 + 13 RTs and a 46.2% W4 win rate —
  its total rests on a few big wins. Include only with the understanding that
  the next window decides it.

**Explicit drops:**

- **XAUT** — loses in every window and at both thresholds (−5.67/−5.95 in W3,
  −7.56/−6.89 in W4). Gold trends too smoothly for 5m mean reversion. Its 0%
  entry sync makes it a perfect *timing* diversifier that loses money —
  diversification into a negative-expectancy pair is just a second way to lose.
- **ZEC** — negative in W3, worst pair in W4 (−8.62 at 55, −12.37 at 60,
  worst RT −7.02%). Its dips keep dipping; the guard does not save it.
- **BTC** — the uncomfortable one. Positive only in the tiny 2.5-day W1
  (+1.83 on 5 RTs); negative in W2 (−5.99), W3 (−2.12) and W4 (−6.85, win rate
  collapsing to 30.4%). In a falling market BTC's oversold dips are the start
  of legs down, not bounces. Dropping BTC *from this RSI strategy* is not a
  view on BTC — it's what three consecutive longer windows say.
- **LTC** — slightly negative in W2 (the one loser of the extra six), barely
  positive in W3, clearly negative in W4 (−4.20 / −8.25 at 60). Two of three
  reads negative and the trend is worsening.
- **BNB** — never meaningfully positive (+2.22 → −0.91), and with 0.91 BTC
  correlation and 43–50% entry sync it adds clustering, not diversification.
- **USDC** — structural drop, no backtest needed or possible: the bot trades
  USDT-quoted pairs, and a stablecoin has no 5m range to mean-revert — its
  RSI dips are smaller than the 0.30% live round-trip fee by construction.
  (The venue's USDC-quoted pairs are already out of scope for the same
  USDT-sizing reason.)

**Watch list** (not in the specialist set, not written off): ETH (decaying:
+2.61 → +1.18 → −0.07 → −2.36 across W1–W4 — one more negative window drops
it), XRP (W3 star +9.15, W4 flat −0.13), WLD and POL (negative at sell 55 in
W4 but positive at sell 60 — threshold-sensitive, unresolved), BONK (positive
in both windows but tiny avg and meme-coin regime risk), and ADA / LINK / TRX
(**never measured per-pair** — ADA and LINK were inside the positive W2
aggregate but their individual numbers were never saved; TRX has no Coinbase
series at all).

## 3. Per-pair notes: character, BTC correlation, sell threshold

Character labels are *inferred* from how the pair treated a mean-reversion
strategy (snap-back vs fall-through, worst RT) plus its BTC correlation —
not from a direct trend/range statistic (ADX/Hurst). That measurement is
still owed; see §4.

| Pair | Corr vs BTC (W3 → W4) | Character (inferred) | Sell 55 vs 60 |
|---|---|---|---|
| SOL | 0.88 → 0.88 | High-beta **range/snap-back** in chop; the strategy's most reliable pair | Mixed: W3 strongly 55 (+7.61 vs −0.04), W4 favours 60 (+8.22 vs +5.66). Keep **55** — the W3 collapse at 60 (worst RT −4.52) shows the risk |
| BCH | 0.81 → 0.77 | **Range/snap-back**, semi-independent timing (17–21% entry sync) | **60** — better in both windows (+13.12/+11.83 vs +7.65/+8.96) |
| SHIB | 0.67 → 0.58 | **Range/snap-back**, most independent of the keeps; shallow worst RTs | **55** — better in both windows (+8.06/+10.80 vs +7.67/+6.09) |
| ETC | 0.71 → 0.66 | **Range**, trades on its own clock (8–16% entry sync) | Either (55: +8.01/+2.71; 60: +7.75/+2.70 — a wash). Keep **55** |
| HYPE | 0.74 → 0.74 | **Range/snap-back**, shallow drawdowns (worst −0.66/−1.60) | **55** (W3 marginally 60, W4 clearly 55: +2.91 vs +1.57) |
| AVAX | 0.85 → 0.85 | **Range** with fuller recoveries — rewards patience | **60** — better in both windows (+8.59/+5.98 vs +5.24/+2.51) |
| DOGE | 0.87 → 0.86 | Meme **range** in W3, drifting trendier in W4 (win 91.7% → 56.0%) | **55** — W4 favours 60 on total, but W3's 60 run had a −8.79% worst RT; 55 is the safer read |
| ARB | 0.70 → 0.69 | Low-sync, lumpy — few, larger wins (46% win in W4 yet positive) | 60 better in both windows but n is tiny (5–13 RTs) — keep **55** until n grows |
| ETH | 0.92 → 0.92 | Near-BTC clone (highest corr, 36–42% sync) that **trends** with BTC | 60 less bad in W4 (+0.31 vs −2.36) and better in W2's core test — moot while on watch |
| BTC | 1.00 | The market itself; in falling regimes its dips **trend through** | Neither works (both negative in W2–W4) |
| XRP | 0.84 → 0.85 | Range in W3, **flat/dead** in W4 — edge switched off | 55 was the W3 winner; W4 is ~0 at both |
| XAUT | 0.47 → 0.43 | Smooth **trend** (gold) — the anti-mean-reversion asset | Loses at both — dropped |
| ZEC | 0.73 → 0.72 | **Fall-through / knife** character — worst RTs −4.6 to −8.4 across windows | Loses at both, worse at 60 — dropped |

**On 55 vs 60 globally:** the two aggregate tests disagree — W2's 14-day core
test favoured 60 (+7.63% vs +1.86% for the core-3 aggregate) while W3's
aligned window favoured 55 for the planned-7 mix (+32.14% vs +15.72%).
W4's mixes were only printed at 60. Conclusion: it is regime noise at the
portfolio level; the only per-pair signals consistent across both per-pair
windows are **BCH → 60, AVAX → 60, SHIB → 55**. Everything else stays at the
live default of 55. (Note the live bot also has the v5.3/v5.4 minimum-profit
floor and latched exits, which none of these backtests model — realised live
behaviour will differ from every number here.)

**Settled strategy facts (all windows agree):** RSI < 35 entry loses
(W2: −6.93% vs +1.86% at <30); 15m RSI loses (W1: all-negative; W2 resample:
−2.10%); the guard is worth ~10 points (W2: +1.86% with vs −8.19% without)
and at 60m it removed every −8…−12% knife-catch in W1. None of these need
re-testing.

## 4. Honest caveats and what a proper validation run needs

1. **The founding window is tiny.** The strategy exists because of W1: 17
   round trips over 2.5 days in one range-bound regime, with 80–83% win
   rates that no window since has reproduced (W4 win rates: 30–75%).
2. **Every window is the same falling/choppy November market.** BTC fell
   ~12% across W2 and kept falling into W4. Mean reversion has never been
   tested here in a sustained *uptrend*, where it is expected to underperform
   and where the guard matters most. There is no October-style split yet —
   no window in this research starts before ~14 Nov.
3. **W4 is not independent.** It overlaps W2/W3 by roughly half. Cross-window
   agreement between W3 and W4 is weaker evidence than it looks; the genuinely
   independent reads are W1 vs W2 vs W3.
4. **Fees are understated** (0.20% modelled vs 0.30% live RT). At live fees,
   W4 sell-55 avg/RT becomes roughly: SHIB +0.29, BCH +0.27, SOL +0.10,
   ETC +0.01, HYPE +0.05, AVAX ~0.00, DOGE −0.06. The shortlist survives
   that adjustment on W3+W4 combined, but DOGE/AVAX/ETC are within noise
   of breakeven in W4 alone.
5. **Proxy data throughout.** Kraken/Coinbase USD pairs stand in for
   Polyester USDT pairs; XAUT is proxied by PAXG. Prices tracked closely in
   November spot checks (~0.3%), but Polyester's own candle history has
   never been backtested.
6. **Selection bias is the central risk of this whole exercise.** 18 pairs ×
   2 thresholds × 4 overlapping windows — some pairs will look good by luck.
   The defence used here (positive in *both* per-pair windows, at the live
   threshold) is reasonable but not proof.

**A proper validation run needs:**

- **Window:** ≥ 60 days of 5m candles per pair, ideally ~90, fetched once
  and frozen — not rolling re-runs that keep re-using November.
- **Split:** a hard in-sample / out-of-sample split in the Oct/Nov style —
  e.g. tune nothing on the final 30 days; report per-pair results for each
  half separately, plus a separate uptrend sub-period (any 14-day stretch
  where BTC rises >10%) since no such regime exists in the current data.
- **Per-pair completeness:** run ADA, LINK and TRX (TRX needs a non-Coinbase
  source) so the watch list is measured, not inherited from an aggregate.
- **Live-fee modelling:** re-run at 0.15%/side, and with the v5.3 profit
  floor + v5.4 latched exit approximated, so backtest and bot match.
- **Character measurement:** add a direct trend/range statistic (e.g. ADX or
  variance-ratio) per pair per window to replace the inferred labels in §3.
- **Decision rule stated in advance:** a shortlist pair is confirmed only if
  it is positive in *both* halves of the new window at sell 55 after live
  fees, with ≥ 20 RTs per half; anything else goes back to watch/drop
  without further threshold tuning (to stop the 55/60 flip-flopping).

## Bottom line

Specialising is supported by the data — but the specialist list is not the
current core. **SOL is the only original core pair that survives; BTC and
ETH do not.** The evidence-backed specialist set is **SOL, BCH, SHIB, ETC,
HYPE, AVAX, DOGE (+ ARB provisional)**, with **XAUT, ZEC, LTC, BNB, BTC and
USDC dropped** from this strategy. Every number behind that rests on one
falling November regime and modelled fees below the live ones — the 60–90
day split-window run in §4 is the test that would make this a decision
rather than a well-documented hypothesis.
