# lane 2 pending rows — step 2249 (gathering: plaintext scoring and short-text language identification)

Folded by lane 1 into `notes/IDEAS.md`. Do not edit lane-1 files from here. This was a reading step: no
test, solver, statistic on the Eyes, fit or render was run, and no Eye input was read, hashed or searched.
Final counts: **8 sources, 25 information items, 5 ideas** (all ideas unrun). Five further bodies named by
the task are already credited in the record (`S2214-14` Friedman IC, `S2158-32` the 1993 Ganesan–Sherman
guide, `S2136-17` Dhavare et al., `S2151-3`/`S2151-4` Nuhn et al., plus `S2151-1` and `S2132-39`), and five
named works were not obtainable: Sinkov and Beker–Piper (archive.org lending-only), Sibun–Reynar (no public
copy found), Botha–Barnard and Forsyth–Savi-Naini (paywalled).

## Two-sentence summary (plain English)

This step read the published literature on how one scores a candidate plaintext and how one recognises a
language in a short text, and nothing was decrypted or fitted. The finding is that the published calibration
is almost entirely against random noise, where a 1994 statistic is already perfect at a thousand characters,
while the record's real question — telling prose from a word salad that keeps the letter frequencies — has
no published power curve at any length; and the length curves that do exist say a language can be named at
25–35 characters but that accuracy at 5–9 characters is only about 63%.

## Tier 1 rows (gathering only — no experiment)

| Tier | Idea | Hypothesis / expected observation | Test | Result |
|---|---|---|---|---|
| gather | 2249-SCORE | Plaintext-scoring and short-text language-identification sources carry published power curves, length thresholds, failure modes and null controls that decide what a readability judge for a 1,027-glyph decode could be trusted to say. | Reading only: 8 source rows, 25 information items, 5 ideas (none run); arithmetic only on two published acceptance criteria (χ² expected cell counts, IC normal approximation). No solver, no glyph count, no fit. | READING COMPLETE, negative on the central null: the classical statistics are perfect against uniform noise by 1,024 characters (Ganesan–Sherman 1994), the index of coincidence is the weakest at 16 characters (power 0.0477 at 0.1 against 0.9350 for χ²), and **no source publishes a power curve against frequency-matched non-prose**, which is the record's actual null. |
| 1 | 2249-SALADNULL | A readability judge must be calibrated against 0th-order text with the decode's own letter histogram and the no-double rule, not against uniform noise; that null is the one every published curve omits. | Generate 10,000 matched salads and 10,000 real 1,027-letter strings; ROC for χ², ML, S, IC and a smoothed 3-gram log-likelihood. | UNRUN (3–5 h). Prediction: IC false-accepts ≥50% of matched salads; a 3-gram LM gets below 5% only if its book-to-book threshold spread is smaller than the prose/salad gap. |
| 1 | 2249-CELLCHECK | At m = 83 the χ² expected-cell rule needs ~34,445 bigrams and the paper's own χ² normalisation held only for 128 ≤ n ≤ 1,024, so any asymptotic p-value quoted at 1,027 glyphs is an extrapolation. | Simulate each statistic's null at m = 83, n = 1,027; compare the empirical 95th percentile with the asymptotic value. | UNRUN (2–4 h). Prediction: the asymptotic χ² p-value is anti-conservative by at least an order of magnitude. |
| 1 | 2249-REJECTTEST | A trustworthy judge needs an explicit "neither language" answer with a held-out threshold; forced choice among two languages always returns one of them. | Train on books A, threshold on books B, evaluate on books C plus matched salads; report false-reject and false-accept separately. | UNRUN (4–6 h). Prediction: no scalar threshold reaches 1% false-accept on matched salads without rejecting ≥10% of real prose. |
| 1 | 2249-BOOKSPREAD | If the book-to-book spread of the true-prose score exceeds the prose/salad gap, a single global threshold cannot be both sensitive and specific. | 3-gram LM over ten public books per language; within-book and between-book perplexity spread at 1,027 letters versus the salad distribution. | UNRUN (2–3 h) |
| 1 | 2249-LADDER | Every short-text source reports accuracy still climbing at the top of its range, so the judge's decision should be measured on truncated decodes. | Truncate at 32/64/128/256/512/1,027 glyphs; report decision and margin at each rung. | UNRUN (2 h). Prediction: below ~300 glyphs no statistic separates matched salads at 1% false-accept. |
