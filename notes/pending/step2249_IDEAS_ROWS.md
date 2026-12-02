# lane 2 pending rows — step 2249 (gathering: plaintext scoring and short-text language identification)

Folded by lane 1 into `notes/IDEAS.md`. Do not edit lane-1 files from here. This was a reading step: no test,
solver, statistic on the Eyes, fit or render was run, and no Eye input was read, hashed or searched. It ran in
five sessions (07:49–08:33, 08:32–08:58, 08:56–09:18, 09:18–09:26 and 09:26–09:56 UTC, 2026-12-02); the
counts below are for the whole step.

Final counts: **34 sources, 54 information items, 15 ideas** (all ideas unrun). Twelve further bodies named by
the task are already credited in the record (`S2214-14` Friedman IC, `S2158-32` the 1993 Ganesan–Sherman
guide, `S2136-17` Dhavare et al., `S2151-3`/`S2151-4` Nuhn et al., `S2151-1` Ravi–Knight, `S2132-39`
Kambhatla, `S2132-30` Kullback, `S2137-13` Lindemann–Bowern whose §4.2 is quoted but not counted, and the
three annealing bodies `S2158-1`/`S2158-24`/`S2158-25`). Seven
named works were not obtainable: Sinkov and Beker–Piper (archive.org lending-only, re-checked), Sibun–Reynar
(no copy on CiteSeerX or in the Wayback Machine), Dunning's 1994 memo, Botha–Barnard, Forsyth–Savi-Naini
(paywalled) and the Ganesan–Sherman technical report TR CS-93-03.

The item count is 54 against the guide's "about 25". If a reviewer wants the guide honoured, the ten least
load-bearing rows are F2249-17, -19, -22, -30, -33, -35, -41, -43, -44 and -45, each drawn from a body read for
other rows or taken as a methodological rule from another field. The fourth session's four rows (F2249-47 to
-50) are all load-bearing: they are the only published α, power and predictive-value figures in the step, and
the fifth session's four (F2249-51 to -54) are the only ones that state a length ceiling for a closed
two-language question (50 characters), a 10-character accuracy that includes Finnish, and a measured
**reject-class recall** (28.7–34.2%) — the number a "this is not a message" call actually stands on.

The fourth session's new finding is that the two families the earlier sessions had marked *uncalibrated* do
have published operating points: Friedman's most-frequent-letters test was calibrated in 1918 with both error
rates and a predictive value at ten and twenty letters, and word-list coverage was measured in the 2018–2026
garbage-text literature at a 4–7% false-accept rate against random strings and a 20% miss on hand-written
junk. The one-line consequence is that a frequency-family judge is provably blind to the record's own
frequency-matched null, which is why the record's threshold tuning has never converged.

The fifth session added the two numbers the earlier sessions could only point at. First, **length**: over 20
Latin-script languages that include Finnish, Estonian and Hungarian, 10 characters already give 86.9% and 91.4%
acc@1 (96.1% and 98.1% acc@3) for the best published model, against 61.7% and 53.5% for langid.py on the same
strings, and the production system behind that model reports it gains nothing past **50 characters**. So the
"25–35 characters" rule in the survey was a statement about 285 languages, not about text; for a closed
English-versus-Finnish choice the length a judge needs is tens of characters, and extra length buys only the
many-language case. Second, **the reject direction**: on real Finnish corpora the identifier's "unknown" class
has recall **28.70%** and **34.23%** at precision ~99–100%, i.e. it declines to name about a third of the
strings a human annotator also could not name; and Finnish's misidentifications go to Karelian, Ingrian and
Estonian, never to English. The record's own two arms show the same trade from the other side: the English
rule keeps 30/32 real but accepts 13–14/32 salads, while the Finnish rule accepts 2/32 salads and keeps only
10/32 real windows.


## Two-sentence summary (plain English)

**Corrected at the fifth session:** the four sessions before it covered 97 minutes, not the 115 the earlier
version of this file claimed (its session-3 and session-4 spans were written prospectively and ran past their
commits); the five sessions now cover 127 minutes, 89 reading and 60 writing with 22 overlapping.

This step read the published literature on how one scores a candidate plaintext and how one recognises a
language in a short text, and nothing was decrypted or fitted. The finding is that the published calibration
is almost entirely against random noise, where a 1994 statistic is already perfect at a thousand characters,
while the record's real question — telling prose from a word salad that keeps the letter frequencies — has no
published power curve at any length; the length curves that do exist say a language can be named at 25–35
characters, that human-made meaningless text passes as language on all 42 statistics a 2020 experiment tried,
and that the only published way to get a guaranteed false-accept rate (conformal prediction, or a detector's
Cllr below the do-nothing reference of 1) needs a calibration set the record has never built. The worked
precedent is the Bible-code reanalysis: an equally defensible rival word list scored one in a million on a
secular text of the same length, so the decisive control is a matched different text under the same rule.

## Tier 1 rows (gathering only — no experiment)

| Tier | Idea | Hypothesis / expected observation | Test | Result |
|---|---|---|---|---|
| gather | 2249-SCORE | Plaintext-scoring and short-text language-identification sources carry published power curves, length thresholds, failure modes and null controls that decide what a readability judge for a 1,027-glyph decode could be trusted to say. | Reading only: 28 source rows, 46 information items, 11 ideas (none run); arithmetic only on two published acceptance criteria (χ² expected cell counts, IC normal approximation), one trial ratio, one binomial bound and one n-gram table size. No solver, no glyph count, no fit. | READING COMPLETE, negative on the central null: the classical statistics are perfect against uniform noise by 1,024 characters (Ganesan–Sherman 1994), the index of coincidence is the weakest at 16 characters (power 0.0477 at 0.1 against 0.9350 for χ²), and **no source publishes a power curve against frequency-matched non-prose**; the one published human-made gibberish control reproduces real text on all 42 statistics it tested (Gaskell–Bowern 2022/23). |
| 1 | 2249-SALADNULL | A readability judge must be calibrated against 0th-order text with the decode's own letter histogram and the no-double rule, not against uniform noise; that null is the one every published curve omits. | Generate 10,000 matched salads and 10,000 real 1,027-letter strings; ROC for χ², ML, S, IC and a smoothed 3-gram log-likelihood. | UNRUN (3–5 h). Prediction: IC false-accepts ≥50% of matched salads; a 3-gram LM gets below 5% only if its book-to-book threshold spread is smaller than the prose/salad gap. |
| 1 | 2249-CELLCHECK | At m = 83 the χ² expected-cell rule needs ~34,445 bigrams and Dunning 1993 shows the small-count error is anti-conservative (significance overestimated by 40× at np = 0.1), so any asymptotic p-value quoted at 1,027 glyphs is an extrapolation in the dangerous direction. | Simulate each statistic's null at m = 83, n = 1,027; compare the empirical 95th percentile with the asymptotic value. | UNRUN (2–4 h). Prediction: the asymptotic χ² p-value is anti-conservative by at least an order of magnitude. |
| 1 | 2249-REJECTTEST | A trustworthy judge needs an explicit "neither language" answer with a held-out threshold; forced choice among two languages always returns one of them. | Train on books A, threshold on books B, evaluate on books C plus matched salads; report false-reject and false-accept separately. | UNRUN (4–6 h). Prediction: no scalar threshold reaches 1% false-accept on matched salads without rejecting ≥10% of real prose. |
| 1 | 2249-BOOKSPREAD | If the book-to-book spread of the true-prose score exceeds the prose/salad gap, a single global threshold cannot be both sensitive and specific. | 3-gram LM over ten public books per language; within-book and between-book perplexity spread at 1,027 letters versus the salad distribution. | UNRUN (2–3 h) |
| 1 | 2249-LADDER | Every short-text source reports accuracy still climbing at the top of its range, so the judge's decision should be measured on truncated decodes. | Truncate at 32/64/128/256/512/1,027 glyphs; report decision and margin at each rung. | UNRUN (2 h). Prediction: below ~300 glyphs no statistic separates matched salads at 1% false-accept. |
| 1 | 2249-HUMANNULL | The right null is not a shuffle but **human-made meaningless text**, which keeps word shape and word-length structure; Gaskell–Bowern's 42 transcribed gibberish documents are public data (36 KB zip, no login) and can be cut to 1,027 characters and rank-mapped onto 83 glyphs. | Score 42 gibberish documents × 10 windows of 1,027 characters against the same number of real English and Finnish windows, with the record's best judge. | UNRUN (2–3 h). Prediction: a frequency-only or OOV-ceiling judge accepts imitated text at ≥90% of the real-text rate, so the record's nulls have been measuring the easier difficulty. |
| 1 | 2249-ENTROPYBIAS | The record's unicity arithmetic divides by `log2(41) − H` with an empirical H, and the published sampling curve for h2 (mean 2.62 against 3.45 at 50-word windows, sd 0.13; convergence only near 10,000 words) says that estimate is biased low at our length. | Sample public English and Finnish at 200/500/1,027/10,000-character windows, 1,000 draws each; measure bias and scatter; recompute the unicity and cap figures with the corrected H. | UNRUN (1.5–2 h). Prediction: 0.2–0.8 bits low at 1,027 characters, so the unicity/cap arithmetic is optimistic by several percent. |
| 1 | 2249-SEGJOINT | The word-list family needs word boundaries, which a 1,027-glyph decode does not have; scoring segmentations jointly adds a fresh chance to fit and therefore inflates false accepts. | Joint {English, Finnish, neither} × segmentation scorer, segmentation prior fixed on held-out books; false-accept on matched salads with and without supplied boundaries. | UNRUN (3 h). Prediction: the joint search accepts a large multiple of the supplied-boundary rate. |
| 1 | 2249-CLLRAUDIT | A judge's failure is either a ranking failure or a threshold failure, and published detection evaluation separates them (Cllr against a do-nothing reference of 1, split into discrimination and calibration loss by isotonic regression). | Recast the frozen 4-gram/OOV judge as an LLR, calibrate on half the 384 real and 512 NONE packets, test on the rest plus salads; report Cllr, Cllr − Cllr_min and ECE at 50/50 and 1:10 mixes. | UNRUN (2–3 h). Prediction: Cllr > 1 on a balanced mix with the excess in the calibration term, so no threshold move can rescue it. |
| 1 | 2249-EASYNEG | Published open-set false-accept figures are measured against other natural languages, which are easy negatives; a salad is the hard negative. | Score four negative classes (nine other languages, matched no-double salads, human gibberish cut to length, real windows) at one operating point; report precision/recall per negative class. | UNRUN (2 h). Prediction: other-language false accepts are at least an order of magnitude rarer than salad false accepts. |
| 1 | 2249-CONFBATTERY | A guaranteed false-accept rate needs a conformal calibration set and the exchangeability premise; the standard battery's arithmetic says ~1/α null strings (100–1,000) and a p-value-uniformity check, not one pass. | Calibrate on 1,000 nulls (500 salads, 500 real windows), form conformal p-values, check the pass proportion (p̂ ± 3σ) and the p-value histogram on 200 held-out queries, then swap books. | UNRUN (2–3 h). Prediction: coverage holds for the salad direction and fails book-held-out; the p-value histogram spikes at 1, the signature of an uninformative score. |
| 1 | 2249-MFLCALIB | Friedman's most-frequent-letters test has the best published calibration of any plaintext judge here (67% power at α 2.4% at ten letters, 90% at α 1.9% at twenty, checked on 2,000 real chunks at 68%), but it is a function of the letter histogram, so a null matched on that histogram must return only its nominal α. | Implement the published score with a 27-symbol English set; calibrate T on real prose at 1,027 letters to α = 1%; measure power against uniform random and against 0th/1st-order strings from the same histogram at 100/300/1,027 letters. | UNRUN (1.5–2 h). Prediction: ≈99% power against uniform random at every rung, ≈α against the matched null at every rung — the best-calibrated family is provably blind to the record's null, and no length gains on it. |
| 1 | 2249-PREVALENCE | An accept/reject judge is useless for a solver that emits hundreds of candidates, because at a 2.4% α one accepted ten-letter string in four is noise; the published fix is to report predictive value at the real prevalence. | No new data: compute the posterior that an accepted string is real text for the 1042 judge's rates as the salad prior moves 1:1 → 1:1000; report the priors where it falls below 1/2 and 1/10. | UNRUN (1 h). Prediction: below 1/2 near a 1:1 salad prior and below 1/10 near 1:9, so prevalence correction is mandatory, not a refinement. |
| 1 | 2249-EARLYGATE | At a fixed 10-character rung over 20 Latin-script languages that include Finnish and Estonian the best published model is at 86.9–91.4% acc@1 (96.1–98.1% acc@3), and the production system behind it gains nothing past 50 characters; so the judge's first decision belongs at tens of glyphs, not 1,027. | Rank-map the alphabet so letter identity is unknown, fit a 2-language model on held-out books, and score public English/Finnish windows at 10/20/50/1,027 characters plus the Eye's own 24-glyph isomorph prefixes once mapped. | UNRUN (1.5–2 h). Prediction: ≥85% at 10 mapped glyphs for English versus Finnish (they are in different families and outside every published confusion cluster), so a decode's first 24 glyphs can prune a branch at 1/40 of a full read — valid only if the plaintext is a continuous letter stream. |
| 1 | 2249-REJECTRECALL | The published reject class on real Finnish corpora has recall 28.7–34.2% at ~99–100% precision, and the record's Finnish judge arm buys 2/32 salad acceptance by keeping only 10/32 real windows; a "not text" call is therefore a recall claim, not a precision claim. | Build 500 genuinely unassignable strings (proper-name lists, numeral strings, OCR-mangled fragments, matched salads) and report the existing judge's reject recall at the threshold that keeps 99% of real prose. | UNRUN (1.5 h). Prediction: reject recall lands in the published 30–35% band, so the 13–14/32 salad acceptance is the expected recall of that class at that operating point rather than a tuning failure. |

## Not run, and not to be read as a result

No statistic was computed on the Eyes; no judge was fitted; no decode was scored. The only arithmetic is on
two published acceptance criteria and is labelled as such in the note.
