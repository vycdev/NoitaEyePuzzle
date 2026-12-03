# W199 — Try Toxic Gold and Magnum Opus as digraph matrices (Codex worker, GPT-6.2 Sol, 2026-12-03T23:24:49Z–2026-12-03T23:39:33Z UTC)

## Result

Neither TOXICGOLD nor MAGNUMOPUS yielded sustained English or Finnish. I read all 180 distinct Eye body outputs in full.
All 24 declared settings re-encrypted all nine panels exactly, including their physical orientations. The 39 prefix- and histogram-matched packets completed under the same menu.
The six matrix forms require at least 80–82 source ranks across the nine bodies even when panel phases vary and the common additive vector is free.
The result closes the stated literal transforms and the bounded source variants below. Other keys and transforms remain open.

## Test as fixed before running

Frozen at 2026-12-03T23:26:29Z, before either canonical Eye data file was opened for W199. Named inputs are the canonical messages JSON and trigram CSV, the two gathered facts and their checker, the W004 alphabet and the W118 physical replay helper. Use W060's two local Kalevala editions as supplied-text controls only. All writes are confined to this work item's note and its script, results and generated directories.

F2213-55 gives Magnum Opus at ten orbs and F2213-56 identifies the Toxic Gold material. The checker distinguishes the design-sheet wording from the shipped name and qualifies the orb-name list. These facts motivate the spellings only. [Gather 2213](../gather/GATHER_2213.md#information) · [Checker 2213](../check/CHECK_2213.md#information)

The targeted ledger and map searches found earlier Two-Square and Four-Square chart trials, an F5 affine coordinate test, and FAMDIV2's exhaustive Hill-83 necessary-condition screen. FAMDIV2 assumes a common 27-rank source inventory, no additive vector, phase zero and an unchanged singleton. W118 tests keyed rectangle coordinates with a sentinel. W199 instead tests two fixed affine matrices on W004's full 83-character alphabet with a nonzero offset, both phases and a translated singleton. Neither targeted search found a prior test of these two exact recipes. [Ledger](../IDEAS.md) · [Research map](../../data/research-map.json) · [FAMDIV2](../FAMDIV2_20261106.md) · [W118](WORK_W118.md) · [W004](WORK_W004.md)

- Use E1,W1,E2,W2,E3,W3,E4,W4,E5 in canonical forward order. Hold raw glyph index 0 as the external frame. Rank the pooled body inventory in increasing trigram value. The plaintext chart is zero-based A–Z, Å, Ä, Ö and space, followed by unused printable ASCII in code-point order through 83 entries.
- Use exactly TOXICGOLD and MAGNUMOPUS. Take their first four ranks as the matrix in row-major order and ranks five and six as the vector. Use the same rule and the same phase in all panels, resetting the pair boundary at each panel. In phase 0 pair from body cell 0. In phase 1 copy the fixed glyph 66 at body cell 0 and pair from cell 1. Treat the indicator as framing, outside the plaintext. Encrypt source columns by matrix multiplication and vector addition modulo 83. For an unpaired final plaintext letter add vector entry 0. Use the forward sign only for encryption. Reject determinant zero explicitly.
- Cross both words, matrix and transpose, both phases and three arms. The arms are the full matrix, the diagonal-only matrix, and the full matrix with each source digraph reversed before multiplication. The transpose duplicates the diagonal arm. Record all 24 declared settings and their 20 distinct transforms, and read each distinct Eye output once in full. Read the alias only once because equality is checked on every stream.
- Before Eye input, compare direct forward evaluation, determinant inverse and a separate two-equation modular elimination on every rank pair under every distinct pair transform. Check every singleton rank under both phases and both vectors, singular rejection and the nonzero off-diagonal pivot case. Pin hand-derived ciphertext for NO under both words and both orientations, including the two arms. Round-trip literal English and Finnish phrases and two nine-body supplied-text packets for every distinct setting. Use the canonical lengths 98, 102, 117, 101, 136, 123, 118, 119, 113, with one packet per language. Use W060's normalized held-out rune half. For body i zero-based, take the contiguous window from floor(half length × (i+1)/10) of length body length minus phase. In phase 1 prepend rank 66 as the wire indicator. Generate the plants using the separate forward module and compare every source cell, head, pair and tail. The fixed lengths ensure both final parities in both phases. Require all qualification checks before decoding the Eyes.
- Draw 39 distinct no-double packets under Python Random seed 20261203199. Keep the 25-cell body head, external frame, full per-body rank histogram and length. In packet order then natural body order, draw a fresh shuffle of the original suffix for each attempt, rejecting any equal adjacency including the prefix seam. Cap at 4,096 attempts per body. Validate every retained packet against these conditions. A cap, duplicate packet, qualification failure or replay disagreement makes the affected result unresolved. Apply the full menu to each retained null. Null outputs supply matched diagnostics and no p-value for literal readability.
- Independently solve the two linear equations for every decoded pair and re-encrypt by direct multiplication. Derive physical ordering from the orientation rows with W118's column-driven helper, verify against the CSV and JSON metadata, and rebuild the raw frame, indicator where applicable, final singleton and all raw orientation rows. A lead needs two complete coherent bodies and at least one full coherent sentence or multi-clause continuation elsewhere in sustained Finnish or English under one setting, plus exact arithmetic and physical re-encryption of all nine panels. Isolated words do not count. Read every complete Eye candidate without stripping or renaming any characters. If a credible lead appears, halt any widening and record and independently verify the text. If every fixed Eye setting completes and none meets the rule, the result is NOTHING within the specified literal menu. This is a fixed-key trial with no owner recovery-gate credit.

## What was run

Reproduce the trials from the repository root with Python 3.9.6. A qualification run prepared the controls, then the pinned code and protocol were checked before the literal Eye/null run. The two processes used one after the other for the main run took 2.790 and 12.649 seconds. Follow-ups A, B and C took 28.276, 278.659 and 30.099 seconds. No more than two CPU-heavy processes ran at once.

```sh
python3 -B scripts/work/W199/trial.py controls
python3 -B scripts/work/W199/trial.py eye
python3 -B scripts/work/W199/support.py
python3 -B scripts/work/W199/source_census.py
python3 -B scripts/work/W199/robust.py
```

[Trial](../../scripts/work/W199/trial.py) · [Independent pair replay](../../scripts/work/W199/equations.py) · [Support certificate](../../scripts/work/W199/support.py) · [Source census](../../scripts/work/W199/source_census.py) · [Exception bound](../../scripts/work/W199/robust.py)

### Follow-up A — Alphabet-size certificate with free offsets and panel phases

Frozen at 2026-12-03T23:30:48Z after reading the literal candidates and before this calculation. Keep only the W199 literal matrices and their transpose, diagonal and input-reversal arms. Ignore singleton and indicator positions. For each complete pair of rank ciphertext values, project it onto each row of the zero-offset inverse matrix. An arbitrary additive vector translates each lane by a constant and cannot change its number of distinct values. A common invertible affine recoding of ciphertext ranks also scales and translates each projected lane and preserves its cardinality. A common source inventory must accommodate at least the larger projected lane support. This is a lower bound because aligning the lane sets by relative translation need not attain it.

Compute that lower bound for each globally common phase and for all 512 assignments of phase 0 or 1 to nine bodies. In the latter test take the minimum over assignments for each fixed matrix. Also compute a within-panel lower bound when each panel can have its own additive vector and phase. Report pooled phase bounds, counts of phase masks by lower bound, and the per-panel minima. The full and swapped arms exchange lane counts and transpose duplicates each diagonal. Compute and verify the aliases explicitly. The effective menu is six distinct matrix forms and the full 512 assignments per form. No vector or chart is fitted or selected and no candidate plaintext is rendered. A bound above 69 excludes every common source inventory with 69 or fewer ranks under the stated model, regardless of how its ranks are assigned. The illustrative size 69 is W118's mixed-case letters, digits, space and ordinary punctuation inventory. A lower bound above 69 in a matched packet has the same compatibility interpretation. No tail probability is used.

Compute each projection as a direct modular row expression with bit sets and independently with the two-equation solver and set unions. Check both routes over all 512 assignments on the Eyes and on the two matched cohorts, and compare the phase witness cardinalities. Supply eight F83 positive packets per matrix form, alternating 30 and 69 possible source ranks, with panel phases and additive vectors declared in the witness. Use seeds 20261204199 for plants and 20261205199 for the second null. The positive test requires the bound to be no higher than the supplied inventory under common offset and to hold within each panel even when offsets differ. Supply a phase-zero complete-pair stress plant that visits all 83 ranks in each source lane and require support 83 at the planted phases.

Use the 39 original prefix-histogram shuffles and 39 prefix- and directed-bigram-matched Euler draws using W060's last-exit sampler, with the trail starting at original cell 24. Preserve length, endpoints, whole body histogram, exact 25-cell head, directed bigram counts and zero doubles. Reject a packet if a duplicate of the original or another retained Euler packet, and cap at 128 packet proposals per accepted draw. The draws are conditional comparison sets. Their results describe support requirements and have no statistical significance rule. Cap the follow-up at 300 seconds of execution. A control or independent replay failure leaves the affected certificate unresolved.

### Follow-up B — Exact no-double and indicator census on two supplied sources

Frozen at 2026-12-03T23:30:48Z before running this census. The literal transforms currently have a full chart, so arithmetic legality does not test whether ordinary examples generate the target adjacency pattern. Use W060's normalized first and second rune halves of both local Kalevala editions, separately. In each half test both the original normalization and its A–Z/ÅÄÖ-only projection. Try every contiguous window of source length equal to each canonical body length minus phase, at every source start without wrap. For all 24 declared settings (20 distinct), count no-adjacent-double emissions and the joint count with initial wire rank 66. Count the phase-one seam from the fixed 66 to the first paired emission and check the translated singleton seam in both phases. Include the two controls in the full menu. No Eye strings or unknown parameters enter this census. A zero joint count for one length across both halves is an exact contradiction to sourcing all nine bodies under that setting from contiguous windows of that particular edition and normalization. A nonzero count at every length is only compatibility with these two necessary conditions.

Derive the first route by looking up the next same-parity within-pair or between-pair collision and checking the indicator and singleton seams separately. Independently form masks of excluded starts by shifting the pair- and seam-collision masks, then intersect with the leading-66 restriction. Require agreement in counts and first and last surviving starts for every cell. Compare both routes with direct encoding of all windows in a tiny control corpus with known within-pair, between-pair, indicator and singleton collision cases. Independently re-encode sample surviving windows at the first and last accepted starts of each nonempty cell. Report counts by edition, normalization, arm, and body length, and retain exact per-setting results. These are exact finite source checks with no p-value and no universal natural-language or cipher-family claim. Cap at 360 seconds of execution.

### Follow-up C — Lower bound on exceptional source cells and wire substitutions

Frozen at 2026-12-03T23:35:21Z after Follow-up A's support bounds and before scoring rank frequencies. Test whether a small number of exceptional symbols could explain those bounds. Retain the same six matrix forms, the indicator and singleton exclusions, and all 512 phase assignments. For source inventories of size 30, 43 and 69, count the mass outside the most frequent K ranks in each projected lane. Allow an independent set of K ranks in each lane as a relaxation. Any actual K-symbol inventory and any common additive vector must leave at least the sum of those two tails outside the inventory. This holds under the common affine chart recoding in Follow-up A because frequency multisets are unchanged. Compute the minimum bound over phase assignments and report the two fixed-phase bounds too.

One altered ciphertext cell can change at most one source cell in each projected lane. Taking the maximum lane tail instead of their sum gives a lower bound on physical wire substitutions needed for a fully in-inventory decode. This assumes unchanged lengths, pair boundaries chosen from the two fixed phases and no coordinate insertion or deletion. Also compute a weaker lower bound for panel-specific additive vectors by minimizing within each panel separately and summing. The success rule is an exact positive lower bound. Zero only means this relaxation found no obstruction. No repair, candidate inventory, key or decoded text is selected. Use both Follow-up A null cohorts as descriptive comparisons, with no tail probability.

Independently recompute the pooled Eye histograms via the equation solver and explicit addition of panel counts. Check the rank-tail calculation by both sorting counts and reading a histogram of count frequencies. First validate both tail calculations against enumeration of every small inventory subset in 128 seeded toy cases. For the six matrix forms, generate four fresh supplied-chart packets each, using a declared 30- or 69-rank inventory with legal additive vectors and phases. Check that the bound is zero at the planted phases. Then corrupt exactly eight wire positions inside complete pairs. At the planted phases require the projected-cell bound to be at most 16 and the wire-substitution bound at most eight. Replay under nonzero affine recodings on these same plants and require identical histograms of rank counts. Use seed 20261206199. Cap at 300 seconds.

## Results

The literal matrix entries and additive vectors use zero-based letter ranks. Every matrix and transpose is invertible. Diagonalizing Toxic Gold changes its determinant to 69. The Magnum Opus diagonal retains determinant 73.

| Keyword | Row-major matrix | Vector | Determinant modulo 83 |
|---|---|---|---:|
| TOXICGOLD | (19, 14, 23, 8) | (2, 6) | 79 |
| MAGNUMOPUS | (12, 0, 6, 13) | (20, 12) | 73 |

The controls passed 75,779 exhaustive pair checks, including 6,889 with a zero leading pivot, 24 hand-derived answers, 1,660 singleton checks and 40 literal phrase round-trips. Both arithmetic routes rejected all three singular controls. The 40 nine-body plant packets recovered 360/360 bodies and all 40,900 source characters. They produced 7–28 total adjacent doubles per packet before any conditioning. [Qualification receipt](../../results/work/W199/qualification.json)

The pooled Eye chart was exactly 0–82. The external frames were 50, 80, 36, 76, 63, 34, 27, 77 and 33. The base trial independently solved 12,216 Eye digraphs and replayed all 74,592 orientation cells over the 24 declared settings. All 216 setting–body instances were exact, including the four verified diagonal aliases. Phase 0 decoded 1,027 characters per packet and phase 1 decoded 1,018. I read the 20 distinct nine-body outputs in full and found zero coherent bodies or sustained passages. [Complete Eye candidates](../../results/work/W199/eye_candidates.txt) · [Trial receipt](../../results/work/W199/trial.json)

| Keyword and orientation | Phase | Full filler count | Diagonal filler count | Swapped filler count |
|---|---:|---:|---:|---:|
| TOXICGOLD matrix | 0 | 613 | 685 | 613 |
| TOXICGOLD matrix | 1 | 636 | 623 | 636 |
| TOXICGOLD transpose | 0 | 679 | 685 | 679 |
| TOXICGOLD transpose | 1 | 613 | 623 | 613 |
| MAGNUMOPUS matrix | 0 | 707 | 685 | 707 |
| MAGNUMOPUS matrix | 1 | 642 | 644 | 642 |
| MAGNUMOPUS transpose | 0 | 646 | 685 | 646 |
| MAGNUMOPUS transpose | 1 | 650 | 644 | 650 |

Here filler means a character from the 53 appended ASCII slots. These counts played no role in reading. All 39 shuffles preserved all declared properties and passed the independent arithmetic replay in 936 setting–packet runs. They took 947 body proposals, at most 14 for any retained body, and changed 773–790 body cells per packet. Filler counts across their settings ranged from 605 to 724. The null checks were numerical.

**Follow-up A.** The 48 positive packets passed under common and panel-specific offsets. Six stress packets attained both lane supports of 83 at the planted phase. The two implementations agreed at all 512 assignments for each form. All 39 Euler draws passed the exact prefix, count, endpoint and adjacency checks on the first packet proposal. The Eye bounds exclude source inventories of 69 or fewer ranks for all six forms with a common additive vector. Each panel separately still requires at least 36 ranks across the forms even when the additive vector may vary by panel. [Support receipt](../../results/work/W199/support.json)

| Matrix form | Eye phase 0 / 1 | Eye minimum across panel phases | Histogram shuffle minima | Directed Euler minima |
|---|---:|---:|---:|---:|
| TOXICGOLD matrix | 83 / 83 | 82 | 81–82 | 81–82 |
| TOXICGOLD transpose | 83 / 83 | 82 | 81–83 | 82–83 |
| TOXICGOLD diagonal | 83 / 83 | 82 | 81–82 | 81–83 |
| MAGNUMOPUS matrix | 83 / 83 | 81 | 81–82 | 80–82 |
| MAGNUMOPUS transpose | 82 / 83 | 80 | 81–83 | 81–82 |
| MAGNUMOPUS diagonal | 83 / 83 | 82 | 81–82 | 81–83 |

**Follow-up B.** The two census routes agreed on every individual start flag. They covered 415,659,440 window/setting combinations across 1,440 distinct edition-half/projection/setting/length cells. Including the diagonal aliases gives 498,791,328 combinations across 1,728 declared cells. All 14,712 toy windows agreed with direct encoding. Direct sample replay verified 3,741 first and last starts across the distinct census cells. [Source census and per-length counts](../../results/work/W199/source_census.json)

| Edition and projection | Joint hits, full | Joint hits, diagonal | Joint hits, swapped | Settings with hits at all nine lengths |
|---|---:|---:|---:|---:|
| EN normalized | 7,335,795 | 5,363,432 | 8,491,271 | 16/20 |
| EN letters only | 5,955,525 | 2,913,139 | 5,078,105 | 16/20 |
| FI normalized | 3,930,520 | 1,402,461 | 4,291,332 | 16/20 |
| FI letters only | 2,904,588 | 2,158,679 | 3,101,544 | 16/20 |

All ten phase-one settings admitted joint hits at every length in all four source modes. Six of ten phase-zero settings did as well. The same four phase-zero settings failed every length in every mode. A separate first-equation check over all 83 possible second wire cells explains the zeros. The Toxic Gold diagonal requires rank 82 (`o`) at the first source cell. The Magnum Opus diagonal and untransposed full and swapped arms require rank 73 (`f`) at the source cell feeding the first output. The normalized editions contain 34 and 31 distinct ranks and lack both lowercase symbols. The joint-hit counts assess generation of two wire conditions. The source-inventory certificate in Follow-up A still applies to both editions.

**Follow-up C.** All 128 toy histograms agreed with exhaustive subset enumeration. All 24 supplied-chart packets passed before and after the eight wire changes. The alternate affine chart recoding preserved every planted lane's sorted histogram. The Eyes gave the following ranges across the six matrix forms. Each bound is already minimized over all 512 phase assignments.

| Source inventory size | Eye exceptional source cells, common offset | Eye wire substitutions, common offset | Eye exceptional cells, separate panel offsets | Eye wire substitutions, separate panel offsets |
|---:|---:|---:|---:|---:|
| 30 | 441–463 | 221–236 | 179–195 | 100–108 |
| 43 | 280–303 | 142–154 | 6–14 | 5–10 |
| 69 | 52–59 | 28–31 | 0 | 0 |

For size 69, the 39 shuffles gave 47–64 exceptional cells and 25–33 wire substitutions across forms. The 39 Euler controls gave 45–66 and 24–35. The Eye bounds are compatibility certificates. The zero at size 69 with separate offsets leaves that case unresolved by this relaxation. [Exception and substitution bounds](../../results/work/W199/robust.json)

## Limits

The direct negative applies to the two spellings, the W004 chart, forward encryption, two starts, fixed indicator convention and translated singleton here. Exact replay for a bijective rule verifies the implementation and framing. Plaintext readability supplied the acceptance test.

The support and exception bounds use complete digraphs with one of two phases per panel. The packet bounds require a common additive vector. The per-panel bounds have less information. The no-double census covers unedited, contiguous windows from the two frozen books and projections. Arbitrary charts, other matrices, nonlinear encoders and edited sources lie outside the corresponding tests. These runs carried no unknown-key recovery fit or owner gate result.

## Next

The literal menu, its framing and ordering controls, the common-offset and panel-phase relaxations, and every canonical-length window in the two source projections have been checked. The work finished early because another run on these inputs would repeat a completed check. A distinct recipe would need independent evidence specifying a new key derivation or chart.

WORK_SUMMARY id=W199 verdict=NOTHING readable=no gate=none eye_data=yes minutes=15
