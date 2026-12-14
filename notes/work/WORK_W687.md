# W687 — Does the order of the undealt cards predict the openings? (Codex worker, GPT-6, 2026-12-14 07:41:25–09:41:09 UTC)

## Result

The last 73 swaps did not predict the body openings. The full deck D scored 120 of 179 and the nine-swap deck D9 scored 119, both ordinary among shuffles preserving the deal (Holm p = .8376 each).
The screen detected 128 of 128 planted decks with one control flag. Searching every prefix length from 1 through 136 also found no lead.
In fresh small-move simulations the correct deck always scored higher than either Eye order. Larger moves sometimes erased that distinction.
This challenges the specific steady-advance model with small space moves. It leaves the c0 match intact and gives no plaintext or general exclusion of deck ciphers.

## Test as fixed before running

Fixed at 07:43:06 UTC before generating any test packets or scoring the Eyes. This is the structural screen in Batch 35. The public opening lengths, tree, copy geometry and c0 match are known. The untested prediction is that the **remaining swaps** make the early body reads concentrate in D more strongly than in D9 and exceptionally strongly among orders with that deal.

* Rebuild both decks by the queue's rounded descending swaps on 0…82, starting at 234899046, multiplying by 16807 mod 2147483647 before each swap. Compare with modular powers and nearest-integer rounding, and with `results/work/W671/deck.json`, including all draws and final state 278659395. Require both tails to equal c0 in natural order. Do not select any deck, starting phase or reader.
* Drop only c0. For every distinct nonempty body prefix of length ≤32 keep one terminal card c at t = length − 1. Require 179 observations. For each of d = 1…82, histogram (slot_B(c) − td) mod 83 and sum the largest 27 counts. Keep only the maximum score. Use `scripts/kf2088_score.cpp`, replay with physical list rotations and sorted counts plus an independent prefix traversal. Change only c0 as a negative check. Do not store advances, bin identities or inferred readers.
* Use Batch 35's Python Random(687), EN then FI, support 8 then 16 within language, 32 pairs per cell. Allocate independent seeds from this stream for each pair and the Eye test. Use the batch Kalevala texts (pg5186 and pg7000), uppercase, ÅÄÖ → AAO, collapse non-A–Z runs to spaces. Sample from the middle half. Use the step 2088 P tree, nine lengths, 18 trimmed copies and minimum space-edit projection (no initial/adjacent space, ≤12 letters per word, fork inequalities). Use an exact local solver for the same clauses since Python here lacks PySAT. Ties may differ. Use the step 2088 uniform separated 27-reader law, space-only derangement on a uniform subset of the specified size, rejection for universal no doubles, uniform advance 1…82. Reset per body. Give both arms identical text, readers, advance and move. Use D and an independent uniform permutation of its first 74 cards with its last nine fixed. Verify the physical deck through `scripts/dr2012_model.py`, decoded text, coordinate re-encryption, lengths, tree, copies, no doubles and the exact label map between arms.
* Score both arms **against D**, including 999 shared independent uniform head shuffles of the candidate per pair. For score x and m nulls take (1 + #scores ≥ x)/(1 + m). Require p ≤ .005 for at least 26/32 plants and at most 2/32 controls in **each** cell. On a miss stop at calibration, UNCLEAR. No replacement of difficult cases or tuning.
* Only on a pass, reconstruct `data/derived/messages.json` independently from `data/derived/trigrams.csv`, E1 W1 E2 W2 E3 W3 E4 W4 E5. Compare D and D9 with the same 9,999 independent uniform head permutations, fixing the deal, each using its full 82-advance maximum. Holm at .01 for two decks (smaller p ≤ .005, then larger ≤ .01). Credit D only with rejection and strict superiority over D9. A D9-only rejection would favor the short deal separately. Neither rejected means NOTHING in this scope. Failed checks or an unresolved tie for attribution leave that question open.
* Prior overlap checked in `notes/IDEAS.md` and `data/research-map.json` under 2088, 2091, keydeck, separated readers and undealt cards. Steps 2086 and [2088](../KEYDECKFULL_20261129.md) tested other menus with global relabelling (2088 maximum 132/179, p≈.160). Step 2091 collection missed its control bar. W671/W677 concern the deal. Here both specific orders come from that same deal and every randomization preserves it. No old pool, fitted recovery, plaintext trial or owner gate.

### Follow-up 1 — measure the incremental gain directly

Fixed before the Eye comparison, while calibration runs. Conditional on the original gate passing, test the signed gap score(D) − score(D9) with 9,999 common random label permutations of the 74 undealt cards applied to **both** decks. This holds their entire relative permutation fixed. Also condition on the two known common body symbols (66, 5) by fixing their labels as well as the deal, so even reads of these symbols later in the tree cannot contribute a randomized advantage. Use another 9,999 paired draws for this second null. In each ensemble compute both individual inclusive upper tails as diagnostics and both one-sided gap tails (D ahead, D9 ahead). Use Holm .01 across all eight follow-up tails. Check the same values by instead relabelling the observations inversely and by list rotation and sort. Use Random(687) after the 129 primary seed allocations, two more 128-bit allocations in the order above. These checks assess attribution only and cannot rescue a failed primary detection.

### Follow-up 2 — how low would a true-deck score be?

Fixed before seeing the Eye scores. A non-detection may mean that this score often looks ordinary even with the true initial deck. For each language, freeze a new empirical text distribution on 64 fresh step 2088 projected packets drawn from the outer quarters of the normalized poems (alternate first and last, do not cross a splice). For each language × support 8, 12, 16, 24, 32, draw 1,023 independent uniform text indices with replacement, fresh separated banks, space moves and advances. Use the same draws across sizes within a language (resample support-specific move, share bank). Score against the true deck. A simultaneous relabelling of deck and emissions leaves its score identical, so these lower reference tails serve either true reset. Check this by paired physical encryption on D and D9 for the first 32 per cell. Check physical encryption and score replay on all runs. Draw the next two 128-bit seeds from the same master after Follow-up 1, EN then FI. No case selection.

If the primary gate passes, locate each of the two fixed scores in these distributions with inclusive plus-one **lower** ranks. For the union of the two decks, both languages and sizes 8, 12 and 16 use the largest component p as the intersection-union test, at .01. Extend separately to size 24 then 32 only in fixed nested order while all preceding unions pass. This asks whether even the easiest component to reconcile with the observations gives a small lower tail. State each cell's counts regardless. No distribution-free exclusion, no competing-deck discovery claim and no changes to the primary rule. The conditional conclusion applies to these specified text mixtures and key laws only. A failed gate leaves only synthetic results.

### Follow-up 3 — could the 32-clock cutoff hide a real effect?

Fixed while the primary synthetic checks are running and before any Eye comparison. An early window can lose information by stopping before enough branches separate. A later one can lose concentration as space moves accumulate. Keep the two decks, opening origin, node definition, score, matched null and all 82 advances fixed. Test **every** prefix length 1…136, including the final truncated levels, with one familywise test per deck. Do not select or optimize a starting offset.

For a deck and its m nulls, rank all m+1 rows symmetrically at each width (number tying or exceeding, including self). Take each row's minimum rank across widths. Its global p is the fraction of all rows with minimum no larger, including ties and self. Under the uniform-head null the rows are exchangeable, and ties make this conservative. Apply Holm .01 across two deck-level tests. Report the first minimizing width and the other deck's score there. The extension requires a corrected rejection and a strict advantage at that width, and cannot grant 32-clock credit. For context on testing the two window strategies, report Holm over all four primary and extended p-values too. Only consider a new width lead if it also clears this combined correction.

First rerun the calibration packets under this entire width menu with the **same** 999 heads and .005, ≥26 and ≤2 rules in all four cells. Run on Eye data only if both calibrations pass. Check width 32 against the primary run, independently replay the maximizing scores and null correction, and verify all width counts and the constant-score small widths. Use a fresh set of 9,999 shared Eye nulls from the next (134th) master seed. Only scores are retained.

### Follow-up 4 — what can this statistic possibly resolve?

Fixed before Eye scores. Compute a deterministic bound from the 179 observations without inferring any reader. If an event would emit from one of ≤27 fixed sites under a pure advance, its residue belongs to those sites. Thus at least 179 − score events need an emission different from this baseline, even allowing any nonzero advance and any sites. This counts events on distinct paths, not moves. Also count permutations of the 74 labels preserving their complete vectors of per-clock multiplicities (including zeros). They give identical histograms for **all** advances. Recount via a second prefix traversal. Check the bound on plants against actual baseline mismatches, including a pure advance control. These are resolution bounds, with no further hypothesis test.

## What was run

Reproduce in a clean checkout from the repository root with Python 3.9.6 (standard library) and Apple clang 21, without Python optimization. Each native call uses one worker. Run sequentially or at most two independent stages at once, honoring the checks above. The scripts use elapsed seconds, which may overlap.

```sh
export PYTHONDONTWRITEBYTECODE=1
w=scripts/work/W687
sh "$w/build.sh" && sh "$w/width.sh" && sh "$w/extra.sh"
python3 "$w/sparse.py"
python3 "$w/low.py" calibrate
python3 "$w/reference.py" build
python3 "$w/more.py" reference
# Only with successful primary calibration
python3 "$w/low.py" eyes
python3 "$w/more.py" gap evaluate resolution width
# Only with successful width calibration
python3 "$w/more.py" extend
python3 "$w/audit.py"
```

The master generator is Python Random(687) as specified by Batch 35. Each allocation is getrandbits(128). Each primary pair's local stream supplies a 128-bit label component for the repository's independent source, reader and move seeds, then the advance, control head, and 999 null heads in sequence. A head shuffle samples without replacement from D's first 74 cards and appends the unchanged tail. Full provenance, per-case upper counts, ties and score histograms are in [calibration.json](../../results/work/W687/calibration.json). The calibration and reference scripts use local checkpoints. Reproduce scores from an empty `generated/work_W687/`. The transient session interruption left no completed calibration result. I restarted both calculations with the same seeds, keeping the already generated outer-quarter texts. Interrupted work earns no additional cases.

Reported elapsed seconds from the successful stages were 884.65 for the primary calibration continuation, 104.98 for the Eye screen, 508.08 for the two paired nulls, 8.13 for the outer texts, 328.46 for the reference continuation, 2,597.59 and 297.29 for the width calibration and Eye comparison, and 96.37 for the discrepancy checks. Continuation times exclude the cached prefixes. The wall interval in the heading includes the interruption, restart, stalled-worker diagnosis, compilation and reporting. It exceeded 90 minutes because of the interruption and reduced CPU rate. The [manifest](../../results/work/W687/manifest.json) records script and generated file sizes and hashes. The obsolete ARM library is recorded for provenance and is unnecessary for regeneration. No executable or bulk text is included in the compact results.

### Implementation checks

* `source.py` imports only named pure definitions from the historical scripts by AST, including the step 2088 key factory, the step 2011 clauses and the physical encryption, trace and replay routines from step 2012. A compatibility function supplies strict equal-length zip on Python 3.9. The original PySAT dependency was unavailable. The local solver starts with the cheaper space flag for each copy group, adds violated clauses, and solves independent components exactly by branching on the first flag flipped in a violated clause. Its lower bound charges each violation at most the smallest remaining flip cost and debits all its choices. No flag is charged twice beyond its cost. A feasible optimum of a clause subset proves optimality for all clauses. The solver matched exhaustive search on 640 tiny instances of sizes 1…10. An earlier unpartitioned development search reached its branch cap before completing source generation. No scored case was dropped.
* Each physical packet starts from the given order, emits before rotation, rotates left by the advance, and applies the same additional permutation only on a space. The second encoder uses unit advance in rescaled coordinates. The two outputs and the physical inverse must agree at all 1,027 positions. The checks include all 36 opening lengths and 18 trimmed copies. Editing the space flags and copying the windows makes these synthetic texts different from uninterrupted Kalevala excerpts.
* The published scorer receives one identity rank and one inverse deck map per draw. This returns one score per deck, without taking a maximum across candidate decks. The direct computation deduplicates prefix bytes. The independent computation takes only each sorted path's suffix beyond its common prefix with the preceding path, physically rotates a list, looks up the card, and sorts the counts. The c0 check increments each frame label modulo 83 and rescores. No frame changes enter the scoring input.
* For variable widths, one new count at height h contributes to the sum exactly when fewer than 27 bins previously reached h. This gives all successive scores in one pass per advance. Replay sorts the counts directly for the two fixed decks and uses counting sort for the Eye nulls. The rank code uses cumulative histograms, with checks by sorting. The short constant-score widths remain in the correction.

### A sparse-bin failure and its repair

An ARM-specific loop in `scripts/kf2088_score.cpp` can run indefinitely. With fewer than 27 occupied bins, lowering the threshold reaches h = 0. The next comparison passes −1 as an unsigned byte (255), so it counts zero bins. In fact no byte cutoff can produce 27 strictly larger counts on this input. This occurred on zero-based pair 87 and the fourth Finnish reference draw at support 8. Both had only 26 occupied bins at a maximizing advance. Their correct maximum is exactly 179. No row was replaced. See [the two witnesses and five threshold checks](../../results/work/W687/sparse.json).

The original scorer is unchanged in the repository. The W687 build selects its existing portable branch with `nth_element`. The two noninteractive ARM processes stalled after 87 complete pairs and 1,026 complete reference draws (five supports per draw). Only complete, independently checked rows entered the checkpoints. I verified the workers by their open W687 library. The sandbox denied a termination signal, so I reported the blocker and used a single throttled continuation with a target of 7% of one CPU. The published scorer still runs on all primary rows. For the continuation, `batch.cpp` rotates lists of original positions once and reuses these lookups across heads, then counting-sorts the occupancy counts. Fixed candidates are also checked directly by rotating the card list and sorting. The accelerated reference replay in `extra.cpp` advances the physical positions of each card and separately pulls the unit-advance deck. It checks every emission by decoding the physical position, with a Python cross-check for each deck and size.

## Results

### The 32-clock test

All 82 draws and swaps agreed with W671 and the second implementation. The ninth draw ended at 1465118639 and the 82nd at 278659395. Both tails in slots 74…82 were 50, 80, 36, 76, 63, 34, 27, 77, 33. Both derived files agreed on every event, including converting the CSV digit strings from base 5. There are 1,027 post-deal positions. The first 32 clocks contribute 288 observations before merging. Distinct paths contribute 1 node per level for 2 levels, then 2 for 3, 4 for 4, 5 for 11, 7 for 4 and 9 for 8. This gives 179 nodes. Removing repeated prefixes matters even though some glyphs coincide again after their paths split.

All 128 pairs had all 83 labels, and all 256 packets passed the physical and structural checks. At 999 null heads per pair the two arms required 256,000 deck scores (20,992,000 advance trials before replay). Every plant had p = .001. One EN16 control had p = .004. No change of c0 altered a score.

| Language, support | D detections / 32 | Control flags / 32 | Plant min / median / max | Control min / median / max |
|---|---:|---:|---:|---:|
| EN 8 | 32 | 0 | 151 / 166 / 171 | 113 / 118 / 127 |
| EN 16 | 32 | 1 | 137 / 146.5 / 157 | 113 / 117.5 / 123 |
| FI 8 | 32 | 0 | 161 / 171 / 179 | 115 / 121 / 128 |
| FI 16 | 32 | 0 | 140 / 157 / 167 | 114 / 117 / 124 |

Every cell passed. The [Eye comparison](../../results/work/W687/eye.json) covers 2 fixed decks and 9,999 matched nulls, or 820,082 deck-advance trials. The null median was 119, range 115–131.

| Deck | Score / 179 | Null greater | Null equal | Inclusive p | Holm p |
|---|---:|---:|---:|---:|---:|
| D | 120 | 2,415 | 1,772 | .4188 | .8376 |
| D9 | 119 | 4,187 | 2,274 | .6462 | .8376 |

D wins by one event but misses the significance rule. Neither order supports a concentration lead. Neither the comparison nor its controls generated candidate readings.

### Follow-up 1 — did the final swaps buy one point?

There were two separate paired nulls of 9,999 label permutations apiece. Each cell below is an inclusive p-value before adjustment. All eight Holm values were 1.

| Labels held fixed | Permutable | D | D9 | D − D9 ≥ 1 | D9 − D ≥ −1 |
|---|---:|---:|---:|---:|---:|
| Nine dealt | 74 | .4189 | .6407 | .4247 | .7206 |
| Dealt plus 66 and 5 | 72 | .4176 | .6364 | .4213 | .7240 |

The extra conditioning barely changes the comparison. Each joint table was checked by inverse relabelling of the observations. The first [gap receipt](../../results/work/W687/gap.json) mistakenly reported 179 permutable labels because a variable was reused for the observation vector after generating the permutations. I separated those names and replayed all 19,998 label permutations with `replay_gap_counts.py` to correct just the domain sizes. No score or tail changed.

### Follow-up 2 — comparison with a correct reset

The [lower-tail counts](../../results/work/W687/lower.json) use 1,023 new draws per cell. The counts in the last columns exclude the added one. Across the 10 cells, all 320 paired checks gave equal scores on the two correctly matched orders. For any global label permutation π, the substituted slot is (πB)⁻¹(πc) = B⁻¹(c), and the paths merge in exactly the same way. This is why the simulation needs only one matched score distribution per cell.

| Move support | EN min / median | FI min / median | EN ≤120 / ≤119 | FI ≤120 / ≤119 |
|---|---:|---:|---:|---:|
| 8 | 146 / 164 | 151 / 171 | 0 / 0 | 0 / 0 |
| 12 | 131 / 154 | 141 / 163 | 0 / 0 | 0 / 0 |
| 16 | 121 / 146 | 127 / 155 | 0 / 0 | 0 / 0 |
| 24 | 112 / 132 | 115 / 142 | 53 / 33 | 9 / 5 |
| 32 | 111 / 123 | 112 / 132 | 381 / 321 | 81 / 61 |

Neither fixed order scores as highly as the lowest correct reset in any support 8, 12 or 16 cell. The largest of the 12 lower-tail p-values is 1/1,024. To reject that union one has to reject **every** component, so if any component were true its own rank would also have to pass. Dependence across the shared draws does not invalidate this rule. The extension to include 24 misses at 54/1,024 = .0527. The 32 row is descriptive only. These are ranks under the specified empirical source distributions, with 64 texts per language reused across draws. The 6,138 small-move trials are not independent samples of new literature. This is evidence against a source-and-cipher combination, not a mathematical exclusion of a support size.

### Follow-up 3 — all starting-prefix lengths

[Calibration](../../results/work/W687/width_calibration.json) again detected 32/32 in each cell with 0/32 control flags per cell. All original 32-clock scores and null histograms matched. At full length, 918 distinct nodes remain. The 136 widths × 82 advances give 11,152 scores per order, 2,854,912,000 for the two synthetic arms and 111,531,152 on the two Eye orders plus the shared nulls. The [width receipt](../../results/work/W687/width_eye.json) retains the full fixed-deck score curves, pointwise ranks and minimum-rank histograms.

| Deck | First best width | Score / nodes | Other deck there | Pointwise p | All-width p | Holm over decks |
|---|---:|---:|---:|---:|---:|---:|
| D | 50 | 202 / 341 | 198 | .0285 | .3581 | .5852 |
| D9 | 83 | 327 / 638 | 319 | .0218 | .2926 | .5852 |

Both apparent peaks are ordinary after charging for the width search. Holm across the four primary and all-width p-values gives 1 throughout.

### Follow-up 4 — resolution and discrepancies

The [independent recount](../../results/work/W687/resolution.json) gives 159 events on the 74 undealt cards and 20 on the nine dealt ones. Seven undealt cards never occur. Among all 74, grouping by the vector of counts per clock gives 52 singletons, four pairs, one triple, one group of four and the unseen group of seven. Permuting inside these classes gives 2!⁴ × 3! × 4! × 7! = **11,612,160 orders** per candidate, including itself, with identical residue histograms at every advance. The single maximum can have still more ties.

In fact this counts the exact symmetry for the stronger object of all labelled histograms. Let X(t,r) be the difference of two clock-by-slot count arrays, padded with zero rows through t = 82. Each row sum is zero. Sum the histogram differences on all 82 nonzero slopes through (t,r). This counts X(t,r) 82 times and, on each other row, counts every entry except that in column r once. Thus the sum is 83 X(t,r) minus the column sum. Equal histograms force each column to be constant, hence zero because of the padding. Therefore every slot must carry the same clock vector. This proof assumes the indices of advances and bins are retained in the hypothetical stronger observation. The actual screen retains scores only.

For a fixed pure advance, every unchanged read must lie at one of at most 27 reset-frame residues. Even if the sites are chosen freely, at least **59** of D's 179 emissions or **60** of D9's must differ from the corresponding pure-advance baseline. That rules out a perfectly steady ≤27-site read on either named deck. One move may affect many paths, so the bound says nothing by itself about the number of moves. All 128 pure-advance controls scored 179 and the bound never exceeded the actual number of differing emissions on their perturbed partners.


## Limits

The shuffles hold fixed the nine dealt cards and the entire observed packet, including the tree and all repeated labels. They test exchangeability of the remaining card names. They do not sample generator states conditioned on the deal or estimate the chance of the original c0 discovery. The common advance is constant through a panel and shared across resets. The synthetic checks use one fixed space permutation per packet, a specific reader prior and edited prose. A different move schedule, reader law, plaintext distribution, or use of the generator remains open. No key was fitted, no reader inferred, no historical pool reopened, and no recovery gate attempted.

At closeout the two stalled W687 Python processes still held `generated/work_W687/score.so` (PIDs 24386 and 24401 on the last check). The sandbox denied termination. The completed rerun needs neither process. Recheck ownership with `lsof -nP generated/work_W687/score.so` before any manual cleanup.

## Next

1. Correct the ARM loop in the shared scorer in a separate maintenance job. Verify the zero-height stop against the portable branch on the five sparse regression vectors and both witnesses (about 15 minutes). No further deck scan is justified by these scores.

WORK_SUMMARY id=W687 verdict=NOTHING readable=no gate=none eye_data=yes minutes=120
