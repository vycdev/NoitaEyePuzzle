# W062 — Separate ciphertext feedback from clock-phase effects (Codex worker, GPT-6.2 Sol, 2026-12-03T09:42:45Z–2026-12-03T10:28:02Z UTC)

## Result

The frozen residue-conditioned screen found the correct lag in all 12 feedback plants and flagged all 12 phase-only controls.
The intact-verse null with conservative cap bounds called 102 of 108 feedback lags and falsely flagged four controls under the stipulated source and clock models.
Off-grid clocks and lagged copying within the source produced false flags. Once source memory was allowed in the null, none of the 108 feedback plants cleared it.
The registered-pair tolerance mask passed on supplied copy positions with one-position errors.
An exact capacity check separated the synthetic cases under a 26-symbol source bound and periods 2–16, including a search with unknown body origins. Both Eye files stayed unopened.

## Test as fixed before running

Protocol recorded at 2026-12-03T09:44:43Z. W044's conditional collision screen ranked the true lag first in 12/12 plants, but it flagged all seven scorable history-blind controls and five control packets were capped. W044 pooled clock phases in the score and permuted across them in its null. Targeted searches of the idea ledger and research map located I2257-9, earlier fixed additive and cyclic ciphertext-autokey trials, and lag-four stateful-encoder work. None used this cross-split score within matched clock residues with a residue-preserving no-double null. [W044 report](WORK_W044.md) · [I2257-9 audit](../check/CHECK_2257.md) · [Earlier lag-four work](../LAG4_AND_ISOMORPH_PRECISION_20261024.md)

- **Inputs and design.** Use only the local English Kalevala file, with W044's rune parsing, W044's nominal body lengths 98, 102, 117, 101, 136, 123, 118, 119, 113, and its rune bands I–XVI, XVII–XXXII and XXXIII–L for lag/period 2, 4 and 8 respectively. Generate four fresh paired packets per lag/period, eight chart draws per lag across the two arms. Clock phase starts at zero in each body. Use separate Python random streams seeded by the string W062|20261203094245|purpose|lag|packet-number, with distinct shuffle purposes per arm. Chart sampling uses W044's independent uniform full permutations of 0–82. One arm selects its chart by the emitted glyph L positions back, with an iid uniform virtual history of length L per proposal. The other selects its chart by position mod L, with no virtual history needed.
- **No-double generation.** For each body draw uniformly among starts that fit within an eligible rune, rejecting any window that overlaps a previously accepted window for an earlier body in either arm of that pair. Both pending arms share each newly drawn window. After one accepts, the other redraws windows on its own if needed. A repeated candidate window for the current body is redrawn. Feedback also redraws the entire virtual history. Charts stay fixed at the packet level and a body takes its first adjacent-double-free proposal. Cap at 256 scored proposals per body per arm and 10,000 start draws per window. Capped bodies leave their packets unscorable and receive no replacements. An accepted window shared between arms at the same body is permitted. Pairs are sampled independently.
- **Statistic.** For each candidate lag d in 2–10, use observed positions t >= d and split bodies 1–6 versus 7–9. Count only cross-split position pairs whose two current positions have the same t mod 8. Count pairs matching both conditioner y[t-d] and output y[t], pairs matching the conditioner, pairs matching the output, and all eligible pairs. Sum each integer over the eight phases before calculating the first count divided by the second minus the third divided by the fourth. Use exact rational comparisons with ties retained. Use the true lag score for a plant's tail and the maximum for a phase-only arm.
- **Null and decision.** Draw 199 independent surrogate packets per complete packet. In each body independently permute its labels uniformly within each residue mod 8, reject any adjacent double in the assembled body, and abort the comparison if any surrogate body exhausts 10,000 full-body attempts. Check each accepted residue histogram and count distinct whole packets. Use the maximum of the nine scores for every null, with inclusive tail (1 + number of null maxima at or above the observed threshold) / 200. A zero pooled conditioner denominator anywhere or fewer than 100 distinct null packets makes that comparison incomplete. A full qualification requires at least 9/12 plants ranked uniquely at their true lag with tail at most .05, at most 1/12 phase-only flags (maximum with tail at most .05), and all 24 comparisons complete. Failed discrimination with complete calibration closes this statistic at the planned dose. Incomplete calibration is UNCLEAR, with any independently decisive bounds reported separately. A pass is a synthetic TOOL and does not authorize Eye access or a recovery run.
- **Verification.** Use W044's parser, constants and encoder where appropriate. Independently enumerate position pairs to reproduce all four observed score components, audit all accepted null residue histograms and adjacent inequalities, replay the given chart law and inverse on each accepted synthetic body, and regenerate the null maxima and inclusive tails using a second counting route. Use no Eye inputs, plaintext recovery, literal decryptions or readability rule.

## What was run

Run from the repository root with Python 3.9.6 and `-B`. The table gives paths under `scripts/work/W062/`. The base and follow-up protocols below fix seeds, caps and qualification thresholds.

| Command after `python3 -B` | UTC interval or duration | Work and receipt |
| --- | --- | --- |
| `scripts/work/W062/phase_lag.py` | 09:46:14–09:49:17, 183.07 s | 24 complete synthetic packets, 199 nulls each. [Base receipt](../../results/work/W062/BASE.json) |
| `scripts/work/W062/audit_base.py` | 09:56:03–09:58:18, 134.33 s | Independent source parse, chart replay and regeneration of all 4,776 null packets. [Base replay](../../results/work/W062/BASE_AUDIT.json) |
| `scripts/work/W062/source_null.py reference` and `evaluate` | 115.47 s and 11.42 s | 1,791 reference pairs and 108 separate held-out pairs. [Reference](../../results/work/W062/SOURCE_NULL_REFERENCE.json) · [Evaluation](../../results/work/W062/SOURCE_NULL_EVALUATION.json) |
| `scripts/work/W062/bounded_ref.py` | 0.77 s | Exact bound audit on all 216 held-out observations. [Bound receipt](../../results/work/W062/SOURCE_NULL_BOUNDS.json) |
| `scripts/work/W062/copy_stress.py reference` and `evaluate` | 817.25 s and 53.33 s | 1,791 reference groups and 108 held-out groups of three arms each. [Reference](../../results/work/W062/COPY_REFERENCE.json) · [Evaluation](../../results/work/W062/COPY_EVALUATION.json) |
| `scripts/work/W062/off_grid.py` | 15.49 s | 84 fresh phase-only packets across seven clocks. Fifteen-period capacity check on those and the 108 feedback plants. [Clock and capacity receipt](../../results/work/W062/OFF_GRID.json) |
| `scripts/work/W062/source_memory.py` | 100.60 s | 864 paired packets, two phase-only chart laws, three source lags and six doses. [Memory receipt](../../results/work/W062/SOURCE_MEMORY.json) |
| `scripts/work/W062/widen_null.py` | 0.20 s | Recalculated the 108 held-out feedback tails against the nine original and 36 additional phase models. [Power receipt](../../results/work/W062/WIDENED_NULL.json) |
| `scripts/work/W062/audit_cap.py` | 14.78 s | Exhaustive audit of two capped bodies and 144 tiny capacity instances. [Cap and capacity replay](../../results/work/W062/CAP_AUDIT.json) |
| `scripts/work/W062/pair_mask.py reference` and `evaluate` | 190.36 s and 22.75 s | Fresh pair-mask reference and evaluation groups. [Reference](../../results/work/W062/PAIR_MASK_REFERENCE.json) · [Evaluation](../../results/work/W062/PAIR_MASK_EVALUATION.json) |
| `scripts/work/W062/variable_clock.py` | 77.40 s | Paired clock-origin stress, finite phase support searches and independent frontier replay. [Clock-origin receipt](../../results/work/W062/VARIABLE_CLOCK.json) |
| `scripts/work/W062/powered_copy.py` | 166.69 s | 1,152 fresh width-32 groups and exact binomial classification. [Power audit](../../results/work/W062/POWERED_COPY.json) |
| `scripts/work/W062/jitter_mask.py reference` and `evaluate` | 60.80 s and 88.36 s | 597 new reference groups and 576 held-out groups with bounded registration error. [Reference](../../results/work/W062/JITTER_REFERENCE.json) · [Evaluation](../../results/work/W062/JITTER_EVALUATION.json) |
| `scripts/work/W062/finnish_transfer.py reference` and `evaluate` | 131.49 s and 74.53 s | 1,791 Finnish reference pairs and 576 held-out Finnish pairs. [Reference](../../results/work/W062/FINNISH_REFERENCE.json) · [Evaluation](../../results/work/W062/FINNISH_TRANSFER.json) |
| `scripts/work/W062/audit_receipts.py` | 22.18 s | Recomputed stored score ranks, bounds and protocol hashes, with literal finite replay of selected follow-up packets. [Receipt audit](../../results/work/W062/RECEIPT_AUDIT.json) |

The source datasets were the pinned local [English Kalevala transcription](../../data/reference_texts/kalevala_english_pg5186.txt) and, for the final transfer test, the [Finnish Kalevala transcription](../../data/reference_texts/kalevala_finnish_pg7000.txt). At most two compute processes ran concurrently. The 20 compact receipts total 3,626,124 bytes and the largest is 700,258 bytes. The independent receipt audit reproduced the score decisions, verified the protocol and source hashes, and directly replayed selected finite cases. [Receipt audit](../../results/work/W062/RECEIPT_AUDIT.json)

### Follow-up A — Intact-verse phase null

Protocol recorded at 2026-12-03T09:49:31Z, after the first eight base pairs exceeded the false-flag limit and before generating any follow-up packet. For a history-blind period dividing 8, equal current residues imply equal chart indices for both current and lagged positions, at every candidate lag. Bijective charts then preserve both equality tests. Each of the four cipher counts must equal the corresponding count on the accepted verse. The residue shuffle keeps the inventory while breaking serial structure. Test a separate reference null that preserves intact verse, paired window selection and the adjacent-double rejection.

- Cross periods 2, 4 and 8 with all three W044 rune bands I–XVI, XVII–XXXII and XXXIII–L. In each of the nine cells generate 199 new reference pairs with the base generator and keep their phase-only menu maxima. Use the same packet pairing mechanism even though the reference uses one arm. Use seeds of the base form with namespace W062-source-null-reference-band-<0–2> and pair numbers 1–199. Publish the reference receipt first. If any reference phase packet is incomplete, report incomplete calibration and keep its row without replacement.
- Generate a separately seeded, held-out set of 12 new pairs per cell using namespaces W062-source-null-evaluation-band-<0–2> and pair numbers 1–12. For a phase observation use its nine-lag maximum. For a feedback plant use its true-lag score and also require that lag to rank uniquely first. Compare either threshold to the 199 nine-lag reference maxima in each of the nine cells with the same inclusive rank tail. Use the largest of the nine tails for every decision, since any one of the source-band and period models can explain a phase observation. For the declared null family the matched cell is included, so this rule inherits the matched-cell rank test's conservative size for one fresh phase draw. No independence across decisions sharing those reference pools is assumed.
- Require all reference and evaluation comparisons complete, at least 9/12 qualifying feedback plants and at most 1/12 phase flags in each cell, and at most 5/108 phase flags overall, all at the composite tail at most .05. A pass establishes a diagnostic conditional on the declared source and clock models. A full null-model failure or incomplete comparison stays scoped to this follow-up. Audit all component equality counts by complementary counting, and verify exact score invariance on the known source for every complete phase reference and evaluation packet. Keep the two follow-up receipts separate from the base outcome.

### Follow-up B — Bounds for a capped reference draw

Protocol recorded at 2026-12-03T09:51:29Z, after a reference generator reported a cap and before scoring the held-out pairs. The completeness rule in Follow-up A remains fixed. For a separate decision under incomplete calibration, use the same reference maxima and the as-yet-unseen held-out scores. For each of nine reference cells and each threshold, compute a lower inclusive tail treating every missing reference maximum as below it and an upper tail treating every missing maximum as at or above it. Divide both by 200 with the same plus one. Take the largest lower and largest upper tail across cells. This bounds the composite result under every completion of the missing maxima. Equivalently, the upper-tail test assigns infinite score to unavailable null draws and declines to call unavailable observations. Report definite and possible plant passes and phase flags. A robust pass requires the lower bound on true-lag passes and upper bound on false flags to satisfy every threshold from Follow-up A. A robust fail requires that even the most favorable bounds fail one threshold. Otherwise the result remains incomplete. Any unavailable held-out arm also leaves this follow-up incomplete. No reference or held-out packet is replaced.

### Follow-up C — Shared-verse stress and known-copy masking

Protocol recorded at 2026-12-03T09:54:35Z after the intact-verse comparison. A phase-only control can reuse a source passage across the split even while its charts ignore output. Stress that nuisance and test whether excluding known copied cells retains lag discrimination.

- Cross periods 2, 4 and 8 with copy widths 8, 24 and 32. Use the corresponding W044 rune band for each period. A group has one feedback arm and two phase-only arms. Draw independent feedback and phase charts, sharing the full phase charts between the two controls. At fixed phase charts draw a donor verse window, at most 256 proposals, whose interior encrypts without adjacent doubles at both starting residues 0 and 1. For train bodies 1, 3 and 5 replace an equal-length source span starting at zero-based 24, 40 and 56 respectively, and for test bodies 7, 8 and 9 at 32, 48 and 64. Use these starts for feedback and one phase arm. In the other phase arm shift the three test-body starts by one. Draw the nine background windows with the base paired rejection algorithm and exclude the donor from eligible backgrounds. Redraw feedback histories on doubles and keep charts and the donor fixed. No cap is replaced.
- Generate 199 reference groups per period/width and 12 separately seeded evaluation groups per cell. Use namespaces W062-copy-reference-width-<width> and W062-copy-evaluation-width-<width>, with the base seed form and distinct chart, background, donor and history purposes. Compare all arms with the intact-verse reference of Follow-up B, retaining its conservative handling of caps. Predeclare stress vulnerability at three or more definite false flags in any 12-packet phase cell, and report aligned/shifted differences and counts for all cells.
- In the same reference groups, freeze two copy-aware nulls. The full null uses all eligible position pairs. The masked null excludes a position event if its current or lagged coordinate lies inside the supplied copy interval for that body. Keep physical residues and do not close gaps. Each reference value is the maximum across lags and both phase arms of its group. For each width, take the largest of the three period-specific inclusive tails, with unavailable maxima bounded as in Follow-up B. Each variant qualifies separately with at least 9/12 definite feedback passes, at most 1/12 possible flags per phase arm in every cell, at most 5/108 possible flags per phase arm overall, and every held-out arm scorable. Report power and flag bounds for every variant. Copy positions and widths are supplied to this synthetic masking test.
- Audit exact forward/inverse checks, literal source copies and masked score counts by two routes. In the full phase arms also count the same-offset copy pairs whose two lagged coordinates remain inside the donor. For the aligned controls there must be 9 times max(width minus d, 0) such pairs at lag d, all joint matches. For the shifted controls no such pair shares the current clock residue. Report this as a contribution to the count, without rescoring retrospectively.

### Follow-up D — Clock periods outside the calibration grid

Protocol recorded at 2026-12-03T09:57:50Z before generating these phase controls. Hold the source model and chart law fixed and change only the true clock period. Use 12 fresh paired draws each at periods 3, 5, 6, 7, 9, 10 and 16, four per rune band. The generator and double-rejection caps are those of the base test, with namespace W062-off-grid-clock-band-<0–2> and pair numbers 1–4. Score only the phase arm. Charge the nine-lag maximum against the conservative intact-verse tails from Follow-up B, still using modulus 8. Treat at least three definite false flags in any 12-packet period as evidence that the intact-verse calibration does not transfer to that clock menu. Report capped results as incomplete. On the same controls replay the entire score with the true period as the modulus and require equality to score counts computed directly on the source. Also compare ciphertext and source counts under modulus 8 to isolate the part that the wrong clock grouping introduces.

For these packets and the existing 108 intact-verse feedback plants, enumerate candidate phase periods 2–16. With a fixed chart per phase and a source inventory of at most 26 labels, a necessary condition is at most 26 distinct pooled glyphs in each residue. For this relaxed arbitrary-source model the condition is also sufficient: map 26 source indices to the supported glyphs plus unused labels, extend to legal 83-permutations, and verify exact full-body re-encryption. Check every admitted clock this way. Report feasibility and the least required source inventory by period. This exact check assumes a known cardinality bound and unrestricted source assignments, so passing it does not identify a natural source or the true clock.

### Follow-up E — Source memory without output feedback

Protocol recorded at 2026-12-03T10:00:01Z before generation. The collision score identifies reproducible dependence of output on a lagged label. To test the strongest remaining source explanation, put the dependence upstream of the cipher and generate no common passage across bodies. Use clock period 4 and memory lag 2, 4 or 8. At source position t draw a uniform letter on the 26-symbol inventory, except that with probability alpha at t at least the memory lag, copy the source symbol one memory lag back instead. Start each body independently. Use doses alpha in 0, .10, .20, .25, .30 and .40, with 48 fresh packets per lag/dose and two paired chart arms. One uses W044's independent uniform full charts and redraws only the source on adjacent doubles, at most 256 proposals per body. The second uses a uniformly drawn disjoint 26-glyph palette for even and odd chart phases, with a fresh ordering and full permutation extension at each phase. This legal phase-only arm guarantees no doubles and accepts the first shared proposal. Use W062-source-memory-lag-<d>-dose-<integer percent> namespaces and pair numbers 1–48.

At each candidate lag, the four integer score components on either phase arm must equal the corresponding counts on its source. For the parity-separated arm the population excess at a positive multiple k of the memory lag is alpha raised to 2k times 25/26, and at other lags it is zero. Verify the formula by enumerating the finite conditional distribution. Compare each observed nine-lag maximum against Follow-up B's bounded intact-verse tails, counting ties among flags but requiring a unique rank for memory-lag calls. Call the counterexample reproducible in a complete cell if at least 36/48 packets give a definite call at the synthetic memory lag. Report the lowest qualifying dose by arm and lag, all lower-dose results, and any caps. Scope this as a check of source misspecification, using the synthetic clock and phase assumptions already fixed.

### Follow-up F — Power with the source-memory countermodel admitted

Protocol recorded at 2026-12-03T10:02:24Z after the low-lag source-memory stress result and before making this comparison. Add all 36 phase-only lag/dose/chart cells from Follow-up E to the intact-verse composite null. Within each new cell, rank a feedback plant's true-lag score against the 48 observed nine-lag phase-only maxima, use the inclusive plus-one tail with denominator 49, and bound any unavailable maximum as in Follow-up B. Take the largest tail across the new and intact-verse cells. Replay the 108 already evaluated feedback scores from their four component counts and retain the original unique-winner rule. Report the surviving possible and definite calls and whether the 9/12-per-cell power rule can still be met. This deliberately reuses the already reported feedback cohort to measure power loss relative to its earlier result. It supplies no fresh qualification or fitted recovery and does not tune the source-memory menu.

### Follow-up G — Exhaustive cap and capacity checks

Protocol recorded at 2026-12-03T10:03:47Z before these checks. On the capped intact-verse reference, replay its chart and previous accepted window restrictions. Enumerate every allowed start for each capped body twice, by direct phase encoding and by a collision prefix count for each possible start residue. Report how many starts can emit without doubles. Keep the 256-proposal cap and all earlier qualification decisions intact. On the capacity rule, exhaust every two-body no-double packet of length three over three symbols, with a two-letter source and period two, and compare the pooled support condition with literal search over both full permutations. Require agreement in every case. Reconstruct the stored tail decisions by exact fractional arithmetic as a separate closeout check.

### Follow-up H — Exclude only the registered pair

Protocol recorded at 2026-12-03T10:11:02Z after the whole-interval comparison and before generating any new group for this test. Whole-interval masking discards events whose counterpart is unrelated to the donor. Keep the copy generator and period/width menu from Follow-up C. For each lag, exclude only the cross-split position pairs that share the same donor offset and whose preceding positions at that lag are both inside the registered copy. Retain the residue rule and subtract all four components using the actual glyphs. In particular a feedback arm can have a copied source offset with different emitted symbols.

Freeze 199 new reference groups and 12 separately seeded evaluation groups per period and width. Use namespaces W062-pair-mask-reference-width-<width> and W062-pair-mask-evaluation-width-<width>. The reference value is the maximum over nine lags and both phase arms in its group. Take the largest bounded inclusive tail across the three periods at each supplied width. In addition to reference cap bounds, count every unavailable held-out feedback arm as a possible true-lag call and each unavailable held-out phase arm as a possible false flag. Require at least 9/12 definite feedback passes, at most 1/12 possible flags per phase arm in every cell, and at most 5/108 possible flags per phase arm overall. Keep the earlier whole-interval verdict fixed. Replay the excluded-pair counts from a separate enumeration and directly enumerate all eligible pairs for the first held-out group in each cell. The copy sites remain supplied.

### Follow-up I — Unknown body clocks and exact alphabet capacity

Protocol recorded at 2026-12-03T10:12:38Z before generation. A common origin is a strong premise of both modulus-8 conditioning and the capacity check. Use 12 fresh paired source packets at each clock period 2, 4 and 8, four per rune band. The two arms use identical phase charts. One starts every body at phase zero. The other draws and fixes a uniform independent phase origin per body, with the first origin set to zero and the all-zero vector rejected. Use the paired source-rejection algorithm of the base experiment, holding chart and origin fixed. Seeds use W062-variable-clock-band-<0–2> and pair numbers 1–4. Compare the nine-lag maximum against Follow-up B as before, and use three definite flags per 12-packet period as the same stress limit. Replay the integer counts on the known source using the supplied physical clock origins.

For any hypothesized period 2–16, permit each body an arbitrary phase rotation and require pooled support of at most 26 in each actual phase. Enumerate phase rotations exactly up to 150,000 attempted partial placements per period and packet. A global phase relabelling allows fixing the longest body's rotation at zero. A support union can only grow, so reject a partial placement exceeding 26 in any phase. Test each variable-clock control at its true period and the 108 regenerated intact-verse feedback plants on all fifteen periods. Reconstruct full phase permutations and independently re-encrypt any witness. Independently replay each negative with a breadth-first union enumeration and a separate equal cap. Count a cap or a capped replay as UNKNOWN. On 72 tiny packets compare the solver with literal exhaustive rotations. The exact conclusion applies only to the arbitrary-source alphabet bound and the stated phase mechanism.

### Follow-up J — Larger holdout at width 32

Protocol recorded at 2026-12-03T10:16:22Z after the pair mask missed its power requirement. At width 32, draw 384 fresh evaluation groups per period 2, 4 and 8, using namespaces W062-pair-mask-powered-width-32 and numbers 1–384 with the same copy generator. Reuse the already frozen width-32 reference maxima and pair mask. Record unique true-lag ranks separately from tail qualification. Use the same cap bounds for observed and reference draws as in Follow-up H.

The target rates are at least 3/4 definite true-lag calls and at most 1/12 definite flags for each phase arm. Conditional on the fixed reference, evaluate the exact binomial upper tail at the definite count and the lower tail at the possible count, at the relevant target rate. For each of nine period/arm cells classify a rate as above or below target only if its corresponding one-sided tail is at most 1/360. This covers both directions in all nine cells at total .05 by a union bound. Otherwise report unresolved relative to target. This changes the estimation question using fresh inputs. The earlier finite-sample verdict remains fixed. For the first group in each cell check the mask by direct cross-pair enumeration. The test still receives exact copy registration.

### Follow-up K — One-position registration errors

Protocol recorded at 2026-12-03T10:19:27Z before generation. Test whether the registered-pair mask can tolerate a known bound on position error. Use width 32 at periods 2, 4 and 8. At each copied body independently shift its supplied start and stop by an integer chosen uniformly from minus one, zero and plus one. Share that error vector across feedback and phase arms of a group. Keep the true source and chart generator from Follow-up C. Generate 199 new reference groups and 192 new held-out groups per period under W062-jitter-reference-width-32 and W062-jitter-evaluation-width-32. Draw jitter from the separate registration seed purpose.

Score the exact pair mask using the erroneous registration against Follow-up H's reference as a transfer check. Also test a tolerance mask. Extend each supplied interval by one in both directions. Omit a cross-split pair only when both current and prior positions lie in their expanded intervals and their two registered donor offsets differ by at most two. Apply the original clock-residue condition. Any true registered pair is then omitted because the two start errors differ by at most two. With modulus 8, there is at most one permissible offset difference for any two supplied start residues. Audit this guarantee directly and replay the integer components by enumeration on the first held-out group per period.

Build a new reference distribution for the tolerance mask, taking the maximum over lags and both phase arms and the largest bounded tail over the three period cells. Keep the cap rules from Follow-up H. The transfer and tolerance comparisons are separate finite stress tests. Require at least 144/192 definite feedback calls and at most 16/192 possible phase-only flags in each arm and each period. The inference addresses bounded start error with every copied body known. It does not cover missing registrations or a different clock model.

### Follow-up L — Finnish source transfer

Protocol recorded at 2026-12-03T10:23:15Z before generation. Test whether the intact-verse calibration is specific to the English translation. Use the fixed local Finnish Kalevala, Project Gutenberg 7000. Take the verse after each of its 50 runo headings up to the next heading or the end-of-ebook line. Decompose accents and keep ASCII letters only so that both languages use the same 26 possible source symbols. Keep the W044 rune bands, lengths, chart laws, source selection, lags and caps. Use namespaces W062-Finnish-reference-band-<0–2> and W062-Finnish-evaluation-band-<0–2>.

Generate 199 new Finnish reference pairs and 64 separate Finnish evaluation pairs per clock-period/rune-band cell in the same nine-cell crossing as Follow-up A. Preserve the cap bounds from Follow-up H. Compare the Finnish observations both to the strongest English reference tail and to the strongest Finnish reference tail. Require at least 48/64 definite true-lag calls and at most 5/64 possible phase flags in each cell, and at most 26/576 possible phase flags overall, for each comparison. As a secondary transfer check apply the Finnish reference to the existing English scores with the earlier Follow-up B thresholds. Keep the base and earlier follow-up verdicts fixed. Verify the source parser by counting headings and reread the score components by the supplied phase-only source equality.

## Results

### Fixed screen and intact-verse follow-ups

| Lag / period | Base correct lag calls | Base phase flags | Intact-verse correct lag calls | Intact-verse phase flags |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 4/4 | 4/4 | 35/36 | 2/36 |
| 4 | 4/4 | 4/4 | 32/36 | 0/36 |
| 8 | 4/4 | 4/4 | 35/36 | 2/36 |
| **Total** | **12/12** | **12/12** | **102/108** | **4/108** |

The frozen experiment completed every comparison and failed its phase-only limit. Plant inclusive menu tails ranged from .005 to .030 and phase-only tails ranged from .005 to .020. The feedback excess at the correct lag ranged from 1.92 to 8.55 percentage points. The phase-only maxima ranged from 1.78 to 3.22 points. Eleven phase controls chose lag 2 and one chose lag 7.

All 24 comparisons had 199 distinct null packets. The independent replay matched all 42,984 null lag scores, 216 observed lag scores, and 24,648 emitted synthetic glyphs. It verified all 42,984 accepted body histograms and adjacent inequalities. The sampler took 206,865 whole-body proposals with a maximum of 235 for one accepted null body. In the exhaustive shuffle check over nine positions, all five accepted sequences had equal multiplicity across 216 index-permutation proposals.

For a period that divides 8, equal residues fix both charts compared by each pair. The four counts are exactly those of the source. The base phase controls verified this at all 108 observed lag scores. The failed shuffle comparison preserves symbol counts in those residues and loses serial information between positions.

The intact-verse reference had 1,790 complete packets and one packet with two capped bodies. The original complete-reference rule in Follow-up A is therefore incomplete. The prospectively bounded rule in Follow-up B passed, with 10–12 correct calls and 0–1 flags per 12-pair cell. Every classification agrees at both cap bounds. Exhaustive replay found 1,102 double-free starts among 182,879 eligible starts for the first capped body and 2,095 among 182,045 for the second. Both bodies keep their original 256-proposal cap. [Cap and capacity replay](../../results/work/W062/CAP_AUDIT.json)

### Shared-verse stress

The intact-verse calibration flagged 99 of 107 scorable aligned phase packets and 5 of 107 shifted packets. The frozen stress limit failed at every aligned period/width cell. Both phase arms of the same period-2, width-24 group capped. Three of the 1,791 reference groups were unavailable.

| Donor width | Aligned definite flags under intact-verse null | Shifted definite flags under intact-verse null | Correct feedback calls with full copy-aware null | Correct feedback calls with whole-interval mask |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 28/36 | 0/36 | 18/36 | 31/36 |
| 24 | 35/35 | 2/35 | 3/36 | 32/36 |
| 32 | 36/36 | 3/36 | 1/36 | 28/36 |
| **Total** | **99/107** | **5/107** | **22/108** | **91/108** |

The unmasked copy-aware null had one definite aligned flag and two possible aligned flags among the scorable arms, with zero shifted flags. The whole-interval mask yielded three aligned and two shifted flags, all definite. The predeclared completeness rule left both variants incomplete. Their scorable results also fell short of the power rule. Whole-interval masking reached only 8/12 feedback calls in the period-8, width-32 cell. Every aligned control had exactly 9 times the positive part of width minus lag same-offset joint matches. The reported counts include zero such pairs in each shifted control. [Shared-verse evaluation](../../results/work/W062/COPY_EVALUATION.json)

The narrower mask produced 90/108 qualifying feedback calls, two aligned false flags and one shifted false flag on a fresh holdout. All arms were scorable. The two unavailable reference groups were both period 2, width 8. Bounding those maxima left all decisions the same at both endpoints. Among the feedback plants, 107/108 true lags ranked uniquely first. The period-2, width-32 cell ranked 12/12 correctly and cleared the tail cutoff in only 8/12, so the pair mask missed its fixed power requirement. Independent pair enumerations matched every excluded component. [Pair-mask evaluation](../../results/work/W062/PAIR_MASK_EVALUATION.json)

The larger width-32 holdout ranked all 1,152 feedback lags uniquely first. The exact inference below compares power to 75% and phase flag rates to 1/12, conditional on the fixed pair-mask reference. A two-phase-arm cap in each of two period-2 groups widens those flag counts.

| Period | Correct calls out of 384 | Power relative to 75% | Aligned definite–possible flags | Shifted definite–possible flags |
| ---: | ---: | --- | ---: | ---: |
| 2 | 327 (85.2%) | Above | 6–8 | 9–11 |
| 4 | 301 (78.4%) | Unresolved | 13–13 | 10–10 |
| 8 | 298 (77.6%) | Unresolved | 16–16 | 17–17 |

The one-sided tail for period-2 power was 0.000000864. Both other power tails exceeded the corrected cutoff of 1/360. All six phase flag rates were below 1/12 at that cutoff, even with caps placed in the unfavorable category. This larger cohort did not reproduce a power deficit at period 2. It also left the power target unsettled at the other two periods. [Power audit](../../results/work/W062/POWERED_COPY.json)

The exact pair mask lost specificity with one-position registration errors. It falsely flagged 573/576 aligned phase controls. The tolerance mask passed its fixed synthetic thresholds. All reference and evaluation groups were scorable.

| Period | Correct calls with tolerance, of 192 | Aligned false flags, of 192 | Shifted false flags, of 192 |
| ---: | ---: | ---: | ---: |
| 2 | 155 | 7 | 5 |
| 4 | 155 | 7 | 6 |
| 8 | 164 | 7 | 5 |
| **Total** | **474/576** | **21/576** | **16/576** |

Direct enumeration verified the omitted cells. Enlarging each supplied interval by one and allowing its reported relative offset to differ by at most two removed every true copied pair whose lagged coordinates were within the known donor. The fresh matched reference also accounts for nearby pairs removed by the tolerance rule. [Registration-error evaluation](../../results/work/W062/JITTER_EVALUATION.json)

### Clock misspecification and exact alphabet capacity

| True clock period | 3 | 5 | 6 | 7 | 9 | 10 | 16 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Definite phase-only flags out of 12 | 8 | 7 | 6 | 6 | 3 | 5 | 7 |

The intact-verse calibration failed to transfer at every tested off-grid period, with 42/84 false flags. All categories were complete. Under the true modulus, all 756 four-component lag scores equalled their source counterparts.

A shared chart at a fixed clock phase can emit at most as many distinct glyphs as its source inventory. Conversely, pooled phase support of at most 26 suffices to construct a legal chart and an arbitrary source over 26 letters. All 84 phase-only packets admitted their true period. The script re-encrypted all 180 admitted clock witnesses across the fifteen-period menu. None of the 108 feedback plants admitted any period 2–16 under the same bound. The least alphabet size across the menu ranged from 46 to 53 over those feedback plants. The tiny exhaustive search agreed on all 144 packets, of which 96 admitted at least one key. [Clock receipt](../../results/work/W062/OFF_GRID.json) · [Exhaustive check](../../results/work/W062/CAP_AUDIT.json)

On the paired origin stress test, 17/35 scorable variable-origin phase packets flagged, compared with 1/35 common-origin packets. The period-specific variable-origin counts were 4/11, 8/12 and 5/12. The two capped arms came from a period-2 group. When the score used the supplied actual origins, all observed integer counts for scorable arms equalled those on the source.

Permitting arbitrary body rotations still admitted no phase-only chart under the 26-symbol source bound on any of the 108 feedback packets. A depth-first bitmask search and a separate set-valued frontier each exhausted all 1,620 period/packet combinations. The largest completed enumeration required 5,488 attempted placements in each route. All 35 scorable variable-origin controls admitted a witness at their true period and re-encrypted exactly. Exhaustive rotation search agreed on all 72 tiny controls, including 23 with witnesses. [Clock-origin receipt](../../results/work/W062/VARIABLE_CLOCK.json)

### Transfer between English and Finnish verse

The comparison used a second fixed edition of the same poem, with Finnish accents folded to the 26-symbol source inventory. The Finnish reference had 1,790 scorable packets. One Finnish evaluation phase control capped. Its status contributed one possible flag to both comparisons.

| Held-out source | Reference | Definite correct calls | Definite–possible phase flags | Decision |
| --- | --- | ---: | ---: | --- |
| Finnish | English | 573/576 | 3–4/576 | Passed |
| Finnish | Finnish | 576/576 | 12–13/576 | Passed |
| English, previously evaluated | Finnish | 108/108 | 15–15/108 | Failed |

Transfer was asymmetric for these two editions. The English reference transferred to this normalized Finnish source. The Finnish reference produced 15 false flags on the earlier English set and exceeded the fixed limit. Those English scores were reused for transfer assessment. [Finnish transfer receipt](../../results/work/W062/FINNISH_TRANSFER.json)

### Source memory and broadened null

Each entry gives definite unique calls at the source's lag out of 48 phase-only packets. All 1,728 comparisons were complete. At the two lowest doses there were also zero non-unique or wrong-lag flags.

| Source carry probability | Independent uniform charts, lags 2 / 4 / 8 | Parity-separated charts, lags 2 / 4 / 8 |
| ---: | ---: | ---: |
| 0 or .10, each | 0 / 0 / 0 | 0 / 0 / 0 |
| .20 | 24 / 29 / 24 | 27 / 27 / 25 |
| .25 | 47 / 47 / 45 | 48 / 45 / 48 |
| .30 or .40, each | 48 / 48 / 48 | 48 / 48 / 48 |

At .25 or above the source-memory counterexample passed the reproducibility rule for every tested lag and both chart laws. For the parity-separated control, a multiple k of the memory lag has conditional source distribution consisting of a retained letter with probability alpha to the k plus a uniform redraw. Squaring those probabilities and subtracting the unconditional collision probability 1/26 gives alpha to the 2k times 25/26. Other lags have zero population excess. Adding all 36 memory reference cells left **0/108** definite or possible true-lag calls on the earlier feedback cohort. The largest inclusive tail was 1 for each plant even at the favorable cap bound. [Memory receipt](../../results/work/W062/SOURCE_MEMORY.json) · [Broadened power comparison](../../results/work/W062/WIDENED_NULL.json)

No Eye statistic, decoder or readable output was produced. Every re-encryption used supplied synthetic material.

## Limits

The base failure applies to lag candidates 2–10, the frozen paired W044 chart laws and the per-residue no-double shuffle. It leaves ciphertext feedback on the Eyes unresolved. The intact-verse result depends on the specified source selection, chart priors and aligned clock periods. The copy masking experiment uses supplied physical intervals and the source-memory model is a controlled counterexample. Actual source dependence, clock alignment and any use of these mechanisms in the Eyes remain unknown.

The exact capacity result assumes one chart per phase and a stated upper bound on the alphabet. Its second search permits a separate fixed clock origin for every body. With an unrestricted 83-symbol source, any observed packet fits an arbitrary-source phase-only law by assigning its labels to source symbols within each phase. The scope ends at these synthetic distinctions. Further resampling of the same score cannot establish the source inventory or distinguish output feedback from source dependence when their lag scores overlap. Capped draws retain their original status.

## Next

- Test the copy mask with omitted or falsely linked intervals on fresh synthetic packets. Estimated cost 45–60 minutes.
- Validate capacity and score together on a declared broader source alphabet and period range before using the pair mask on a new corpus. Estimated cost 60 minutes.

WORK_SUMMARY id=W062 verdict=TOOL readable=no gate=none eye_data=no minutes=45
