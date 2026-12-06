# Futures Specialist Research — Per-Symbol Autopsy

**Date:** 2026-12-01 · **Scope:** research only, no bot changes. **Data:** only existing local files in `~/workspace/futures-move-research/` — 5m candle zips (`data/`, 48 symbols, 1 Oct–27 Nov 2026), 1m candle zips (`data1m/`), `live_trades_enriched.csv` (80 live testnet trades, 28 Nov–1 Dec). All numbers below were recomputed with pandas 2.1.4 (script: `analyze_futures.py` in this folder; per-trade outputs: `futures_A_5m_trades.csv`, `futures_C_1m_filtered_trades.csv`, `futures_A_behaviour.csv`). All returns are **net of the standard 0.20% round-trip drag** used in rounds 2–8. Aggregate checks reproduce the earlier rounds exactly (see §1), so the per-symbol splits rest on verified code paths.

---

## 0. The headline finding — read this before the shortlist

**There is no symbol in the research data that passes the strict specialist bar** (positive in both Oct and Nov, with a sample large enough to trust) at the live config. Two structural reasons:

1. **The 5m/≥4% config barely fires per symbol.** Across all 48 research symbols over 58 days it produced only **44 trades total** (Dataset A) — 39 symbols have exactly **one** trade, the maximum is 3 (SANDUSDT). A "per-symbol win rate" at this config is mostly a coin flip recorded once.
2. **Worse: those 44 trades are not independent.** **38 of the 44 occurred at 13:55 UTC on a single day, 2026-11-23** — one market-wide spike candle hit almost every symbol at once (verified directly from the BTCUSDT/ADAUSDT 5m zips: both events are the identical timestamp `2026-11-23 13:55 UTC`). So the famous "+2.03%/trade, 89% win" for 5m/4% is, in large part, **one good market hour counted ~38 times**. The effective independent sample is a handful of event-days, not 44 trades. Any per-symbol ranking built on it would be ranking luck in a single candle.

The honest deliverable is therefore a **tiered watchlist** (§4) built from the larger filtered 1m dataset (Dataset C) and the 3% threshold — plus a firm blacklist (§5), which the data supports much more strongly than the shortlist.

---

## 1. Datasets and verification

| Dataset | Source files | Config | n | Net/trade | Win % | Oct | Nov |
|---|---|---|---|---|---|---|---|
| **A4** | `data/` 5m zips, round-4 method | 5m window ≥4%, TP3/SL2/30 min, unfiltered, 4h cooldown | 44 | **+2.025%** | 89% | +0.254% (n=5) | +2.253% (n=39) |
| A3 | same, ≥3% | as above | 74 | +1.060% | 68% | −0.918% (n=25) | +2.070% (n=49) |
| **C4** | `data1m/` 1m zips, round-7 method | 5m window ≥4%, round-3 filters*, TP3/SL2/30 min | 34 | **+2.064%** | 88% | −0.064% (n=4) | +2.348% (n=30) |
| C4 trailing | same events | trailing stop (arm +3%, trail 1.5% off peak close) instead of TP3 | 34 | **+2.485%** | 88% | — | — |
| C3 | same, ≥3% | TP3 / trailing | 65 | +1.412% / +2.014% | 74% | +0.167% (n=18) | +1.889% (n=47) |
| **Live** | `live_trades_enriched.csv` | actual bot, eras A/B/C | 80 | −0.025% (total **−2.00**) | — | — | — |

\* Round-3 filters: pullback ≤0.7%, prior-1h run-up ≤2%, 24h gain ≤10%.

Verification: A4 reproduces round 4 exactly (n=44, +2.025%, 89%); C4/C3 reproduce round 7 exactly (n=34, TP3 +2.064%, trailing +2.485%; n=65, +1.412%/+2.014%). Live total −2.00 and era split (A: 5 trades −1.10/trade; B: 24, +0.10; C: 51, +0.02, 39% win) reproduce the round-6 autopsy.

**Universe warning (from round 6, confirmed in the live file):** only **2 of the 80 live trades** were on the 48 research symbols. The live bot trades micro-caps (BULLA, ARIA, GWEI…) that the research never measured. Research shortlist and live blacklist below therefore come from *different universes* — that mismatch is itself the biggest live problem.

---

## 2. Per-symbol table — current live config (Dataset A4: 5m, ≥4%, TP3/SL2/30 min, 5m candles)

Every symbol with ≥1 trade. **n=1 rows are anecdotes, not statistics** — shown in full so nothing is hidden.

| Symbol | n | Win % | Avg net %/trade | Total net % | Oct (n, avg) | Nov (n, avg) |
|---|---|---|---|---|---|---|
| SANDUSDT | 3 | 67% | +1.41 | +4.23 | 3, +1.41 | 0, — |
| INJUSDT | 2 | 50% | +0.94 | +1.88 | 0, — | 2, +0.94 |
| AVAXUSDT | 2 | 50% | +0.88 | +1.76 | 0, — | 2, +0.88 |
| ATOMUSDT | 2 | 50% | +0.24 | +0.49 | 1, −0.76 | 1, +1.24 |
| TRXUSDT | 1 | 0% | −2.20 | −2.20 | 1, −2.20 | 0, — |
| 1000BONKUSDT, 1000PEPEUSDT, AAVEUSDT, ADAUSDT, APTUSDT, ARBUSDT, CRVUSDT, DOGEUSDT, DOTUSDT, FETUSDT, FILUSDT, HBARUSDT, LDOUSDT, LTCUSDT, NEARUSDT, OPUSDT, SNXUSDT, SUIUSDT, UNIUSDT, WIFUSDT, XLMUSDT, XRPUSDT, ZECUSDT | 1 each | 100% | +2.80 (TP hit) | +2.80 each | 0 | 1, +2.80 |
| 1000FLOKIUSDT | 1 | 100% | +2.31 | +2.31 | 0 | 1, +2.31 |
| SEIUSDT | 1 | 100% | +2.22 | +2.22 | 0 | 1, +2.22 |
| DASHUSDT | 1 | 100% | +1.99 | +1.99 | 0 | 1, +1.99 |
| 1000SHIBUSDT | 1 | 100% | +1.92 | +1.92 | 0 | 1, +1.92 |
| LINKUSDT | 1 | 100% | +1.89 | +1.89 | 0 | 1, +1.89 |
| BCHUSDT | 1 | 100% | +1.84 | +1.84 | 0 | 1, +1.84 |
| AXSUSDT | 1 | 100% | +1.75 | +1.75 | 0 | 1, +1.75 |
| SOLUSDT | 1 | 100% | +1.73 | +1.73 | 0 | 1, +1.73 |
| BNBUSDT | 1 | 100% | +1.27 | +1.27 | 0 | 1, +1.27 |
| ETHUSDT | 1 | 100% | +1.20 | +1.20 | 0 | 1, +1.20 |
| BTCUSDT | 1 | 100% | +0.43 | +0.43 | 0 | 1, +0.43 |

Notes: 38 of the 39 Nov trades above are the single 2026-11-23 13:55 UTC candle (§0). The only A4 stop-out in 44 trades is TRXUSDT. At the 3% threshold (A3, n=74) the picture inverts for the busiest symbols: SANDUSDT n=8, −0.04/trade (Oct n=7, −0.40); TIAUSDT n=6, +0.20 (Oct n=5, −0.32); ZECUSDT n=3, −0.15; COMPUSDT n=2, **−2.20/trade (two Oct stop-outs)**; MANAUSDT n=3, −0.31.

**Trailing variant per symbol (Dataset C4, filtered 1m):** trailing beat TP3 on most Nov single-trade symbols (e.g. UNIUSDT +6.35 vs +2.80; ARBUSDT +5.76 vs +2.80; FETUSDT +4.64 vs +2.80) and on the only both-months symbol, 1000PEPEUSDT (+3.28 avg vs +2.03). But these are the same single-candle Nov events — trailing harvesting more of one spike is not per-symbol evidence.

---

## 3. Behaviour profiles (top candidates + overall)

Overall A4 behaviour (44 events, from `futures_A_behaviour.csv`): median entry move **+4.5%**; median best excursion in 30 min (MFE) **+3.12%**; median worst excursion (MAE) **−1.11%**; TP (+3%) was hit in **61%** of events; among trades that went on to hit TP, the **median dip before TP was −1.02%** — i.e. winners typically dip ~1% first, so a stop tighter than ~1.5% would shake them out (consistent with round 6's live finding: TP trades' median worst dip −0.78%). Continuation vs reversal at this config: 89% of trades finished positive, only 1/44 hit the −2% stop — but again, dominated by one event day.

Per candidate (Datasets C3/C4 filtered 1m unless stated; hours are UTC event hours):

- **TIAUSDT** — C3: n=2, **both months hit TP exactly (+2.80 Oct, +2.80 Nov)** — the only symbol positive in both months at both TP3 and trailing. Trailing did even better: Oct +4.71, Nov +3.73 (avg +4.22 vs TP3 +2.80) — its pumps keep running past +3%. Event hours 02 and 13 UTC. Caution: in unfiltered A3, TIA had n=6 at +0.20 with Oct −0.32 — the filters are doing the work; and n=2 is n=2.
- **MANAUSDT** — C3: n=4, positive both months (Oct n=3, +0.44; Nov n=1, +2.25), TP3 avg +0.89, trailing +0.80 (no benefit). Hours 13, 13, 15, 17 — afternoon-UTC cluster. At 4% (C4) it has only one event, an Oct loser (−0.56): its edge, if any, lives at 3% *with* filters. Unfiltered A3 disagrees (Oct −1.36, n=2) — filter-dependent, fragile.
- **SANDUSDT** — the highest-variance candidate. A4: n=3, all Oct, +1.41 avg, with enormous MFE — median **+12.35%** best excursion (two events ran +12.8% and +12.3% within 30 min) against MAE ≈ −1.8%. But A3 (n=8) is −0.04/trade with 37.5% win and Oct −0.40: SAND pumps often, and most of them fail; the few that go, go huge. C3 (filtered) flips it positive both months (Oct +1.39 n=2, Nov +2.80 n=1; trailing +2.28 avg vs TP3 +1.86). Event hours scattered (0, 1, 4, 7, 13, 15) — no session pattern.
- **NEARUSDT** — C3: n=5 (largest candidate sample), 80% win, +0.90/trade TP3 — but **Oct is negative** (n=3, −0.37) and Nov carries it (n=2, +2.80). Trailing helps overall (+1.30) entirely via Nov (+3.80). Hours 2, 13, 18, 21, 23 — no clustering. A "least-bad with a pattern" candidate, *not* a both-months pass.
- **1000PEPEUSDT** — most events of any candidate: C3 n=5, positive both months but barely (Oct +0.24, Nov +0.30; TP3 avg +0.26). **Trailing destroys it**: −0.10/trade overall (Oct +0.08, Nov −0.36) — PEPE's filtered pumps reach +3% then snap back, so giving back 1.5% from the peak hands the profit away. C4 n=2 is stronger (+2.03 TP3; Oct +1.25, Nov +2.80). Median entry move at C3 only 3.24% — it lives at the threshold edge. Hours 13, 14, 14, 15, 22.
- **UNIUSDT** — Nov-only (C3 n=2, +1.67; C4 n=1) but the single biggest trailing capture in the whole dataset: **+6.35% vs +2.80 TP3** on its C4 trade, C3 trailing avg +4.08 vs TP3 +1.67. Both events at 13 UTC. Watchlist, not a proven candidate.
- **AXSUSDT** — C3 n=2, technically positive both months (Oct +0.01 — a trade that went nowhere and time-exited at breakeven; Nov +2.34). Trailing changes nothing (+1.17 either way). The Oct "+0.01" is not an edge; treat as Nov-only.

---

## 4. Shortlist — tiered, with honest flags

**No symbol earns an unqualified place.** The list below is a *forward-test watchlist* — symbols to study and paper-track first — ranked by how much of the strict bar they meet. All n are small; treat every number as a hypothesis.

### Tier 1 — positive in both months in the filtered dataset (still small-n)
1. **TIAUSDT** — C3 n=2 (1 Oct + 1 Nov), +2.80/trade TP3 both months; trailing +4.22. ⚠️ n=2; unfiltered data disagrees.
2. **MANAUSDT** — C3 n=4 (3 Oct + 1 Nov), +0.89/trade, both months positive. ⚠️ Filter-dependent; fails at 4%.
3. **1000PEPEUSDT** — C3 n=5 + C4 n=2, positive both months in both, but C3 avg only +0.26. ⚠️ Edge is thin at 3%; trailing is harmful (see tweak).
4. **SANDUSDT** — C3 n=3, both months positive (+1.86 TP3 / +2.28 trailing); A4 n=3 all-Oct +1.41 with 12%+ MFE. ⚠️ Contradicted by unfiltered A3 (n=8, −0.04) — highest variance on the list.

### Tier 2 — least-bad with a clear pattern (fail one leg of the bar, named explicitly)
5. **NEARUSDT** — C3 n=5, +0.90/trade, 80% win; ❌ Oct −0.37. Pattern: works in Nov-type regimes, bleeds slowly in Oct-type.
6. **UNIUSDT** — ❌ Nov-only (n=2–3 across sets). Pattern: when it goes, it runs far past TP3 (trailing +6.35 single trade).
7. **AXSUSDT** — ⚠️ Oct "positive" is +0.01 (breakeven time-exit). Effectively Nov-only, n=2.

**Explicitly NOT shortlisted despite good Nov numbers:** the ~30 symbols with a single Nov TP trade in §2 — they are one shared candle, not 30 discoveries. BTCUSDT/ETHUSDT/SOLUSDT etc. have no per-symbol evidence at this config at all (n=1, from that candle).

---

## 5. Blacklist — symbols the data says to stop trading

Research universe (from `data/` + `data1m/`):
- **ZECUSDT** — the largest negative research sample: C3 **n=7, −0.71/trade, 29% win** (Nov n=6, −0.94); trailing makes it worse (−0.80). (One A4 Nov TP trade exists — the shared candle — but the bigger filtered sample overrides it.)
- **COMPUSDT** — negative in **both months** in C3 (−0.92 Oct, −2.20 Nov) and two straight −2.20 stop-outs in A3 Oct; total across sets ≈ −7.5. The only symbol that loses everywhere it appears.
- **TRXUSDT** — ⚠️ n=1, but the single A4 event was a stop-out with MAE **−4.72%** (it kept falling through the stop zone). Thin evidence; listed as avoid-until-more-data, not proven-bad.

Live universe (from `live_trades_enriched.csv`, all eras; Era C = current 5m/4% config):
- **BULLAUSDT** — **6 trades, 0% win, −10.78 total** (Era C alone: 5 trades, −8.78) against a whole-bot net of −2.00. Excluding BULLA, the bot would be **+8.78**. Its enriched rows show why: MFE on its Era C trades was only +0.62/+0.68/−0.35/+0.70 — its "pumps" never continue at all — and two stopped trades later ran +21.8%/+8.5% within the hour (post60_max), i.e. it pumps *after* dumping first. The single worst symbol in either universe, by a wide margin.
- **ARIAUSDT** (2 trades, −4.00, both Era C stop-outs), **ICNTUSDT** (2, −4.00), **GWEIUSDT** (2, −3.81, 0% win), **AKEUSDT** (Era C: 2, −4.00) — repeat Era C stop-outs; exactly the pattern the bot's new repeat-loser guardrail (2 SLs/24h → 24h block) targets, but as *permanent* exclusions these four have earned a longer ban than 24h.

---

## 6. One concrete rule tweak per shortlisted symbol (to test next, not to deploy)

Each tweak is a *test proposal* for a future backtest round, derived from the numbers above — none is proven.

1. **TIAUSDT — test trailing (arm +3%, trail 1.5%) instead of fixed TP3.** Justification: on its filtered events trailing averaged **+4.22 vs +2.80** TP3, better in *both* months (Oct +4.71, Nov +3.73) — its pumps extend past +3% more than the pooled average.
2. **MANAUSDT — test keeping the entry at 3% *with filters on*, explicitly NOT raising it to 4%.** Justification: all 4 of its positive filtered trades are at 3% (C3 +0.89); its only 4% filtered event lost (−0.56). Raising the threshold deletes its sample.
3. **1000PEPEUSDT — test fixed TP3 and explicitly disable trailing for this symbol.** Justification: trailing turns its C3 result from **+0.26 to −0.10/trade** (Nov +0.30 → −0.36) — its pumps snap back from the peak faster than a 1.5% trail allows.
4. **SANDUSDT — test trailing (arm +3%, trail 1.5%) instead of TP3.** Justification: A4 median MFE **+12.35%** vs the +3% TP3 banks; C3 trailing already shows +2.28 vs +1.86 TP3. SAND is the one symbol where the fixed target provably leaves the most on the table.
5. **NEARUSDT — test trailing (arm +3%, trail 1.5%).** Justification: C3 trailing +1.30 vs TP3 +0.90 overall, driven by Nov (+3.80 vs +2.80) with Oct unchanged (−0.37 both ways) — upside where it already works, no added Oct damage in-sample.
6. **UNIUSDT — test trailing (arm +3%, trail 1.5%).** Justification: largest TP3-vs-trailing gap in the dataset (C4: **+6.35 vs +2.80**; C3: +4.08 vs +1.67). ⚠️ Nov-only, n≤2 per set — this is the most overfit-prone tweak on the list.
7. **AXSUSDT — test a 3% entry threshold with filters (i.e. keep it in the 3% filtered universe) rather than the live 4%.** Justification: its only both-months presence is at C3 (Oct +0.01, Nov +2.34); at 4% it has a single Nov time-exit trade (+1.75, never reached TP) — there is no 4% evidence for it at all.

Note the pattern: 4 of 7 tweaks are "test the trailing exit" — that mirrors round 7's pooled result (trailing +2.485 vs TP3 +2.064 at 4%), but the per-symbol split adds one genuinely new piece of information: **PEPE is the exception** — trailing is pooled-good but PEPE-bad.

---

## 7. Honest limits

- **Sample sizes are tiny everywhere.** The largest per-symbol research sample at any config is ZEC n=7 / SAND n=8 (both negative-leaning). Every Tier-1 symbol rests on 2–5 filtered trades. A 2–0 record (TIA) has a ~13% chance of occurring by luck alone at a 50% base rate — across 48 symbols, several such "perfect" symbols are *expected* by chance. This is a multiple-comparisons minefield.
- **Correlation:** the Nov 2026-11-23 13:55 UTC candle (§0) means Nov "confirmation" for most symbols is the same event. Oct/Nov splits here are closer to "two regimes, one shared spike" than to 58 independent days.
- **Regime dependence is the known killer:** every pooled config in rounds 2–5 was Oct-negative/Nov-positive at 3%, and even 4% is only Oct-positive on n=4–5. A symbol "positive in both months" on n=1+1 has not survived a regime test in any meaningful sense.
- **Dataset disagreement is common** (SAND, TIA, MANA all flip sign between filtered-1m and unfiltered-5m). Where sets disagree, the report says so; the shortlist leans on the filtered 1m set because it matches the live bot's actual entry logic (filters on, 1m evaluation).
- **Live ≠ research:** the live blacklist (BULLA etc.) comes from a different, unresearched universe and 3 days of trading. BULLA's 0/6 with −10.78 is strong evidence anyway; ARIA/ICNT/GWEI/AKE at n=2 are "repeat stop-out" flags, not proof.
- **What would actually settle this:** forward paper-tracking of the Tier-1/2 symbols (they are named in advance, above — that pre-registration is what makes the next sample honest), plus more event-days. Until a symbol has ~15+ *independent-day* trades positive in two regimes, "specialist" should mean "watched closely", not "sized up".

*Files behind this report (all in `~/workspace/specialist-research/`): `analyze_futures.py` (computation), `futures_A_5m_trades.csv`, `futures_C_1m_filtered_trades.csv`, `futures_A_behaviour.csv`. Sources: `~/workspace/futures-move-research/RESEARCH.md`, `data/`, `data1m/`, `live_trades_enriched.csv`, rounds 4/7 scripts for method.*
