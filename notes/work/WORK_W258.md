# W258 — Try the heirs clause with one omitted function word (Codex worker, gpt-6.2-sol, 2026-12-04 05:34:02–05:57:52 UTC)

## Result

The fixed singular and plural heirs-clause pairs each failed all 180 registered placements before any suffix glyph could be forecast.
Neither clause pair matched when each leg could start anywhere in the bodies and use its own chart.
Across 602,920 cross-body placements, 164 shared the required prefix and zero had a shifted suffix consistent with a three-letter omission under the same occurrence-parity law.
All 16 primary plants passed and all 16 chart-break controls failed. No readable Eye text appeared.

## Test as fixed before running

Frozen 2026-12-04T05:36:00Z before reading either derived Eye table or generating controls.

Use P01–P18 from the [passage atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md) and only the two canonical data files `data/derived/messages.json` and `data/derived/trigrams.csv` for Eye values. Drop raw glyph index zero and use zero-based body starts. Do not remove any further common opening glyphs. Reconstruct the displayed starts, not from a new window search. For each atlas row take the same displacement on both legs from {−2, −1, 0, +1, +2} and try both assignments of short and long. Evaluate all in-bounds candidates and log any boundary failures. This is 180 placements per model before bounds, with 540 across the primary and two comparisons.

The fixed normalized clauses are `FUR MICH VND ALLE MIN ERBEN` and `FUR MICH VND FUR ALLE MIN ERBEN`. Use uppercase A–Z with spaces removed. The evidence supports optional repetition of *fur*, following the checker’s corrected reading. It supplies no game connection or support for the misassigned 520/56 counts. The local source is [F2266-24](../gather/GATHER_2266.md) with its [checker](../check/CHECK_2266.md) and the [thesis record](https://doi.org/10.5281/zenodo.8141830).

The primary tag is `(letter, prior occurrences of this letter mod 2)` with first occurrence parity zero, resetting separately at each clause start. One injective chart applies across both legs. Fixed event parity uses `(letter, emitted offset mod 2)` with the same clause-local reset, counting the optional letters. Stationary substitution uses `letter` alone. These two comparisons are descriptive and cannot supply the primary decision. No chart is exported from the Eye comparison. For a known pair of clauses the equalities and inequalities between specified glyphs are sufficient to test whether a joint chart exists.

Bind only the 10 letters through VND and the next four fixed shared letters ALLE in both legs. Train on short [0,14) and long [0,10) plus [13,17). The long optional slot [10,13) is checked for full legality but is unavailable for training and earns no forecast credit. Predetermine suffix forecasts on short [14,22) and long [17,25) by finding tags among the training cells, before evaluating any of the untrained positions. Count every forecast at its distinct physical cell and count distinct trained tags separately. Require all forecasts to agree and the occurrence partition of the complete pair, including the slot and residual untrained suffix, to equal the glyph partition. No late binding can rescue a failed forecast. Score a placement by the number of suffix forecasts only if it fully agrees and has at least four forecasts from at least two trained tags, else score zero. The primary statistic is the maximum over the entire 180-placement menu. SIGNAL requires a nonzero score, passing controls, independent replay and inclusive whole-menu tail ≤.05. A nonzero score alone is UNCLEAR. Zero full fits on the completed menu is NOTHING in the fixed scope. A disagreement, missing control or incomplete menu is UNCLEAR.

Use 16 complete two-leg positives with an independently shuffled injective 52-tag chart into 83 labels and no adjacent doubles. Use the published body lengths from [Eye fact 1](../EYE_FACTS.md). Use one planted pair in each packet at the first 16 entries of a reproducible uniform permutation of the 180 placements (`random.Random(258001)`, shuffled in atlas row, displacement, short-first order). Draw chart, legal foreground joins and background with `Random(258100 + case)` for case 0–15. Pair each with a chart break at exactly one untrained cell, preserving all other cells and no adjacent doubles. In cases 0–7 replace the first suffix forecast in short-then-long order with the smallest label missing from both encoded clauses and unequal to its neighbors. In cases 8–15 change the first feasible suffix occurrence of an untrained tag to the smallest training glyph unequal to its neighbors. Those two controls force a forecast failure and an injectivity failure respectively while retaining the training partition. Require true placements on all 16 plants and no full-window exact fit anywhere in the matched 16 chart-break packets. Replay all supplied chart emissions.

For 199 text controls take independent `Random(258300 + draw)`, draw 0–198. Uniformly permute the characters of each distinct word, in first-appearance order, preserving its multiset. Use the same permuted word in both variants and at both FUR positions. This keeps the slot, word lengths, and the same two shared flanks within each control pair. Retain all draws including repeats or the original if drawn. The scrambled clauses use exactly the same Eye placements and selector. Compute `(1 + number of scrambled menu scores ≥ observed)/(1 + 199)`. This is a conditional text-scramble comparison against clauses with the same word inventories, on the same overlapping atlas placements. It does not account for the original atlas or historical-formula selection.

Independently parse both starts and endpoints, calculate tags from prefix counts and physical trigrams from the rendered rows, and compare with CSV and JSON. Reconstruct candidate outcomes by pairwise equality comparisons on training and complete cells, and independently trace suffix predictions. Check witnesses for both a split (same tag, different glyphs) and a collision (different tags, same glyph) where present. Repeat the selector on all text controls. This is a fixed crib-compatibility screen.

Targeted `notes/IDEAS.md` and `data/research-map.json` searches found no run of this pair. [W226](WORK_W226.md) screened different optional Old Uighur terms at literal opening forks, and [W099](WORK_W099.md) used deterministic previous-letter tags under independent charts on synthetic corpus windows. [Related-text models](../RELATED_TEXT_MODELS_20261025.md) studied broader source indels and conditional shifts. The W258 addition is the specified German formula, shared occurrence-parity bindings, and held-out labels at the atlas placements. Reuse the canonical extraction conventions documented in `scripts/corpus.py` without running its write-producing normalizer.

Count correction at 2026-12-04T05:39:09Z, before Eye input. The written menu definition has 18 × 5 × 2 = 180 placements per model. The first note and replay assertion mistakenly gave 90. The main implementation already enumerated all 180 in the first plant run. No placement rule, seed, scoring rule or control draw changed.

### Follow-up 1 — Remove dependence on a shared chart and registration

Fixed 2026-12-04T05:40:12Z after the primary result.

The registered model can fail solely because equal source-prefix tags must have exactly the same glyph names in both legs. Relax this to independent charts and independent start offsets in {−2, −1, 0, +1, +2} about each atlas start, both short/long directions (900 placements before bounds). Then take the exact nested census of each complete fixed clause at every in-bounds start of every canonical body. There are 838 starts for the short clause and 811 for the long clause before examining the glyphs. In both menus, the primary relaxed law compares the exact within-leg occurrence-parity partition. Starting in an arbitrary parity for any letter just renames the two tags inside that independent chart and is already allowed. The secondary law deliberately removes the alternation rule and asks if some fixed letter may have used either of two aliases on each appearance. A glyph cannot represent different letters anywhere in the same leg, and each letter has at most two distinct glyphs. Build a capacity ladder for K=1 through the maximum occurrences of any letter in the tested clause, with K as the allowed aliases per letter, to distinguish a parity failure from a collision between different letters that no larger alias budget can fix. Neither law ties glyph names across the two legs.

Count training compatibility, the previously specified within-leg held-out forecasts, and complete matches for the exact alternating law. Suffix predictions under independent charts refer only to that leg's training. Require a fully compatible short and long leg in the 900-placement menu for a surviving pair under either law. Also count distinct physical starts and matched atlas pairs to prevent nested rows from multiplying the evidence. Report the same 199 text scrambles through both expanded menus, as descriptive comparisons only. Any survivors establish compatibility under a weaker law. Zero short or zero long starts in the all-body census rules out the pair of exact literal clauses under the respective law anywhere in the canonical bodies. The unrestricted alias result requires only glyph-to-letter consistency and applies to any fixed homophone chart without cross-letter reuse for these exact letter-by-letter placements.

Check the 16 known short/long placements under independent charts, separately apply a random injective relabelling of the chart to one planted leg (seeds 258500 through 258515), and check all 16 chart-breaks at their intended placements. Use equality bit patterns as the primary exact checker and a second implementation using tag and letter group sets for every observed start, every paired atlas candidate and all synthetic controls. Audit the capacity ladder through pairwise glyph equality and explicit hash-based letter-to-glyph sets, recording a reproducible collision where alias capacity cannot help. Preserve compact aggregate null counts rather than dumping individual failed scans. No new historical clause or guessed plaintext enters the Eye census.

### Follow-up 2 — What a three-letter omission can change in a copied suffix

Fixed 2026-12-04T05:42:44Z after the all-start census.

Drop the fixed German words but keep one common injective occurrence-parity chart, identical source continuation and a single three-letter insertion in the long leg. Before the optional slot the observed prefixes would be equal. After it, only letters used an odd number of times in the slot change tag, and their count is one or three. Their two chart labels are swapped; the same disjoint swap must work on every corresponding occurrence. Thus an observed continuation must (i) extend to an involution with diagonal identities and no more than three unordered nonfixed pairs, and (ii) alternate the direction of each nonfixed pair in occurrence order. These are necessary tests. Unobserved odd letters, prefix-state consistency and the alternating behavior of purely diagonal aliases prevent interpreting a surviving necessary test as a complete omission witness. Scan both directions of the original 180 placements and the expanded 900 placements from Follow-up 1, using the assumed 12-cell continuation at short offset 10/long offset 13, and report literal length-10 prefix agreement separately. Also test the 18 complete unchanged printed atlas alignments and every contiguous length-12 subwindow of them, as a second framing in which the core or subwindow lies entirely after a gap of at most three letters. Collapse identical short/long coordinates for all subwindow counts and report the minimum moved-label support independently of whether a map exists. Zero compatible cases closes the specified post-gap interpretations; survivors alone do not count as evidence for an omission.

Qualify on 24 fresh full two-leg packets, eight each with zero, one or three observed swapped letter groups. Insert ABC after a random 10-letter shared prefix drawn with replacement from D–Z. Shuffle continuation letter multisets DDEEFFGGHHII, AADDEEFFGGHH and AABBCCDDEEFF, respectively. Use `Random(258600 + case)` for exact sequence and a fresh injective chart into the 83 labels. Check all encodings under an independently counted occurrence tag. Add four artificial post-slot controls that isolate a three-cycle, four disjoint swaps, repeated same-direction use of one swap, and co-occurring fixed/nonfixed use of a label. Reconstruct the support and every counted compatibility/failure independently using direct equality/inequality constraints across position pairs, with separate physical reconstruction of the corpus. Report deterministic certificates and complete menu counts; no statistical inference from the number of short windows is planned.

### Follow-up 3 — Calibrate the withheld evidence and test what the slot identifies

Fixed 2026-12-04T05:44:29Z. This follow-up uses supplied-chart synthetic data only.

Use the 16 primary complete positives at their planted registrations. For each leg keep the exact training glyphs, the full-clause glyph multiset, and its two immediate exterior neighbors where available. Uniformly permute the untrained glyphs into the withheld cells of that leg, conditioned on no adjacent doubles inside the complete clause and across its two joins. The short and long permutations are drawn independently. Do not select among placements here. Count exactly the denominator, pairs that meet all primary suffix forecasts, and pairs that satisfy the full shared occurrence chart. Do not count the optional letters as training or as suffix forecasts. Enumerate legal full charts only for the untrained tags, grouping them by the observed pair of per-leg remaining multiplicities. Check every enumerated binding with complete two-leg re-encryption. Independently count per-leg denominators and forecast numerators using a position-by-label subset permanent and inclusion–exclusion on forbidden boundary assignments, after verifying the withheld glyphs are a set in each leg of each case. If that condition fails, stop and mark the null unsupported. Independently count the joint full numerator via tag-mask assignment DP, with an explicit audit of any nonfactorable no-double constraints. This conditional control asks how often a registered forecast or exact match can occur by chance even when the training and complete inventory are already supplied.

To test the identity of the optional word, keep the same short clauses, same surrounding long letters, same two emitted synthetic windows and the same exact registration. Enumerate all 26³ normalized three-letter strings for the long slot with no historical-word-list filter. Use exact joint-partition equality to count indistinguishable sources, full-chart witness re-encryption for each distinct surviving slot word on all 16 plants, and a separately computed prefix-count/bidirectional binding check for all 17,576 choices. Measure separately exact suffix-forecast eligibility for each slot word and whether the original FUR is an identified singleton. A distinct compatible word is a certified ambiguity of the registered two-window observation under this cipher law. The enumeration earns no recovery-gate credit. The synthetic window is all that must re-encrypt under an alternative source.

### Follow-up 4 — Test the same omission geometry beyond the atlas

Fixed 2026-12-04T05:46:53Z.

A three-letter omission could be missing from the atlas because that catalogue was selected by aligned ciphertext isomorphism. Use the same lengths and gap location as W258, and the necessary occurrence-parity law from Follow-up 2. Compare every in-bounds 22-cell short window from each canonical body to every in-bounds 25-cell long window from every *different* canonical body. Either body may serve either role. Require ten literal matching leading glyphs and the 12-cell continuation to pass the involution, three-swap and orientation tests. In addition require the three long slot glyphs among the two labels of each observed swap to occur an odd number of times, because that particular source letter needs an odd omitted count to change phase. Classify candidates by whether the entire ten-cell matching prefix lies below body cell 25 on both legs. Count exact structural passes as the whole-menu statistic. A structural SIGNAL would need at least one full necessary-test pass, independent replay, and inclusive whole-menu tail ≤.05. An exact zero closes only the specified shared-reset, same-chart signature with a ten-cell prefix and 12-cell suffix. A positive alone remains a ciphertext lead.

Use a second null that changes the Eye target while preserving exactly the first 25 body cells per panel, each full body histogram, the body lengths, the opening-fork tree and no adjacent doubles. For each of 399 packets seed `Random(258800 + draw)` where draw is 0–398. Independently sample each panel suffix from a uniform shuffle of its suffix glyph multiset, rejecting until the complete body has no doubles, with a cap of 4,096 attempts per body. The frozen statistic uses the full menu on each packet. Validate all the preserved properties, report admissibility attempts and held-out position mobility, and compute the inclusive upper tail. Declare a capped control incomplete. The simpler conditional text shuffles in the primary test are unaffected. Verify the Eye prefix join by brute force over all cross-body coordinate pairs without using the hash index. Verify null prefix joins by merging sorted prefix rosters and independently verify continuation checks using oriented pair comparisons and XOR of the three slot memberships.

Exercise the broad selector on the 16 existing two-leg positives, using all nine panels in each packet. Independently verify the necessary law on all 19,683 ordered triples of a two-letter prefix, a three-letter slot and a four-letter suffix from the synthetic alphabet ABC. Use the full legal chart a0,a1,b0,b1,c0,c1 assigned 0 through 5 in order, and stop if any legal case is rejected. Include a direct counterexample with an otherwise admissible apparent one-swap suffix but no occurrence of that letter in the long optional slot. This does not propose a new fitted key, move the gap, or add plaintext choices on the Eyes.

### Follow-up 5 — Check the attested plural counterpart

Fixed 2026-12-04T05:49:17Z after reading the primary thesis.

Atzenhofer-Baumgartner 2023 prints the singular formula in Table 4.8 (printed p. 59). Section 4.3.1 (p. 61) gives the singular/plural prototype, and Table 4.10 (p. 62) reports 307/148 corpus counts for the plural opposition, in a shortened row ending at VNSER. That row and the prototype motivate testing the full plural spelling through ERBEN. The 520/56 counts belong to the separate dating example. [Thesis](https://doi.org/10.5281/zenodo.8141830)

Freeze `FUR VNS VND ALLE VNSER ERBEN` and `FUR VNS VND FUR ALLE VNSER ERBEN`, A–Z with spaces removed. The short/long widths are 23 and 26, with nine shared letters before the slot and 14 after. Use the same occurrence law and train on the first nine characters plus ALLE in both legs. Withhold the three optional letters and the final VNSER ERBEN, count forecasts only in the latter, and require full agreement with at least four forecasts from at least two trained tags. Test the original 180 placements under one chart, the 900 independent offset placements under independent charts, and every in-bounds start of the nine bodies under an independent chart per leg. In the independent arms also record the free-two-alias comparison and the inferred minimum per-letter alias capacity. The all-start menu expects 829 short and 802 long starts before examining glyphs. Compare with 199 within-word scrambles (`Random(259200 + draw)` with draw 0–198), drawing characters inside each distinct word in its first-appearance order and using the same permuted FUR at each occurrence. Run the scrambles through all three menus, use the inclusive whole-180 tail for the joint model, and treat independent-arm counts as descriptive. Zero exact matches closes only the two exact plural forms under the specified rules.

Use the 16 primary packet placements and background carriers with fresh synthetic plural foregrounds, resetting per letter and sampling a full injective chart with `Random(259100 + case)` for case 0–15. Repair only a boundary duplicate to the smallest legal background glyph. Confirm each supplied chart by independent prefix counting, then inject one false forecast by changing the first held-out short-then-long forecast to an unused glyph distinct from its adjacent labels. Require 16 intended 49-cell plant detections and zero matches at the corresponding placements in the controls. Independently recompute the full exact joint, within-leg and free-alias tests using equality groups and prefix counts for all layouts and all scrambles.

### Follow-up 6 — Bound how many cells would have to disagree

Fixed 2026-12-04T05:51:38Z.

Use the exact singular and plural short/long spellings from the preceding tests and every in-bounds start of each in the canonical bodies. Use independent occurrence charts in the two legs, which is the more permissive case. In each window put an edge between positions if equality of their latent tags disagrees with equality of their observed glyphs. A set of ignored positions leaves a legal injective partial chart exactly when every disagreement edge meets that set. Compute the minimum number of ignored cells through radius three, using exact branching on a conflicting pair, and independently enumerate removal masks of each size 0–3 using per-position edge incidence bitsets. Report every minimum-0/1/2/3 window and a compact lower-bound certificate for any one long and short instance. A window outside radius three requires at least four cells to be ignored, with its exact minimum above three unresolved. This is a fixed-pattern compatibility check without constructing a chart on Eye data.

For each of the 900 atlas placements per form with independent offsets, sum the minima of the two independently charted legs. Count placements with total budget at most three and deduplicate by short/long coordinates. Zero means no compatible crib pair in that radius, even with both chart and start sharing relaxed. Treat any positive as a sensitivity limit of the preceding exact result. For 80 synthetic controls use each of the four fixed forms, four fresh injective charts for each and prescribed damage 0–4. Draw chart `Random(259400 + 4*form + case)` with forms singular short/long then plural short/long and case 0–3. Change the last cell of each of the first d distinct repeated tags in sorted tag order to a different unused 83-label value. The d independent disagreement groups certify a lower bound of d and the supplied originals certify the upper bound. Verify all controls, including clean adjacency. No additional key, source candidate, or significance rule is introduced.

Synthetic feasibility correction at 2026-12-04T05:51:53Z before drawing controls or running the radius scan. The singular short and long forms have only two and three repeated tags respectively. Use as many distinct repeated tags as available up to d, then for any remaining edit merge a pair of different singleton tags at nonadjacent positions, taking the first unused pair in lexicographic position order. Each synthetic edit still forces one disjoint conflict and can be reverted at its original cell. The control size and Eye rule stay the same.

### Follow-up 7 — Measure the exact ambiguity under the word-scramble control

Fixed 2026-12-04T05:53:33Z. This is a synthetic calibration of the already declared text null.

For each supplied singular and plural clause pair, enumerate every distinct within-word shuffle used in the control law, keeping shared words and the optional FUR synchronized across uses. Each distinct arrangement of a word is equally likely under uniform shuffling of its characters even when a character repeats. Use the complete known-source two-leg occurrence-parity pattern as the reference. Count counterfactual training and full joint equality-partition matches. At full matches, count the forecasts and distinct trained tags, and preserve representative alternative strings. The exact denominator is the product of the word-permutation counts, so the exact registered synthetic tail is the ratio of full matches with at least the original forecast score to that denominator. Zero training departures would prove why the Eye text-scramble tail is forced to tie when the original has no training fits. A full alias attests only indistinguishability under the registered synthetic chart law.

Independently count training/full matches (i) by incrementally binding emitted tags to the supplied reference glyph pattern as each word permutation is assigned and (ii) using all unary/pairwise compatibility matrices of word placements, traversed in a different order with no chart construction. For each word precompute its initial letter counts from untouched preceding word multisets, and independently verify counted alias strings by a complete direct prefix-count replay. Include a wrong equality-reference control that splits one of the repeated trained groups and prove the search has support on the true word controls. Do not rerun or rescore Eye inputs in this follow-up.

## What was run

Run from the repository root with Python 3.9.6. Create `results/work/W258/` and `generated/work_W258/` if needed. The first command regenerates the two-leg packets consumed by the follow-ups. The compact receipts retain the seeded settings and outcomes. The primary receipt pins the two canonical data files, the atlas note and the primary protocol.

| Command suffix after `python3 -B scripts/work/W258/` | UTC start on 2026-12-04 | Runtime | Receipt |
| --- | --- | ---: | --- |
| `screen.py plants` | 05:38:56 | 0.485 s | [plants](../../results/work/W258/plants.json) |
| `replay.py plants` | 05:39:09 | 1.900 s | [plant replay](../../results/work/W258/replay_plants.json) |
| `screen.py eye` | 05:39:14 | 1.088 s | [primary](../../results/work/W258/eye.json) |
| `replay.py eye` | 05:39:14 after primary, repeated at 05:55:20 | about 10 s | [primary replay](../../results/work/W258/replay_eye.json) |
| `coverage.py` | 05:41:10, receipt reproduced at 05:56:49 using the shared plural helpers | 18.143 s | [all-start coverage](../../results/work/W258/coverage.json) |
| `transport.py` | 05:43:38 | 1.503 s | [transport](../../results/work/W258/transport.json) |
| `calibration.py` | 05:45:48 | 7.257 s | [conditional null and slot variants](../../results/work/W258/calibration.json) |
| `all_pairs.py` | 05:47:46 | 64.191 s | [all-body geometry](../../results/work/W258/all_pairs.json) |
| `plural.py` | 05:50:27 | 30.948 s | [plural](../../results/work/W258/plural.json) |
| `radius.py` | 05:52:34 | 2.257 s | [ignored-cell radius](../../results/work/W258/radius.json) |
| `scramble_census.py` | 05:54:31 | 9.092 s | [exact word-scramble census](../../results/work/W258/scramble_census.json) |

The plant-packet cache is reproducible with `screen.py plants`. Its SHA-256 is `55d4220c2591c86ff22466f622b9e8b58369dec92728a51639fc67ddd3aebb8d`. The 4,223,005-byte public thesis PDF was consulted in a temporary local download using the already installed `pypdf` layout extractor. Its SHA-256 is `422feb82027193966ce170a4bccb0aef60ea7c6864e4589f73cfc753777204ce`. Both temporary files are removed at closeout. [Thesis](https://doi.org/10.5281/zenodo.8141830)

## Results

### Primary W258 menu

All 180 placements per model were in bounds. All failed at training in each model. The first 10 clause tags would force exact equality between the two legs, and the longest observed leading equality over the declared placements was one glyph. The primary five predetermined forecasts would have been short offsets 20 and 21 and long offsets 21, 23 and 24, from tags E0, N0 and R0. No Eye placement reached those predictions.

| Singular model | Layouts | Training fits | Full fits | Available forecast cells / tags | Inclusive whole-menu tail |
| --- | ---: | ---: | ---: | ---: | ---: |
| Occurrence parity | 180 | 0 | 0 | 5 / 3 | 200/200 |
| Event parity | 180 | 0 | 0 | 9 / 6 | 200/200 |
| Stationary substitution | 180 | 0 | 0 | 14 / 5 | 200/200 |

The 16 planted pairs all reached their five correct forecasts and matched the full 47-glyph windows. All 16 matched chart-break packets lost every full primary fit. The intended placements split evenly between forecast failure and residual injectivity failure. The first replay verified 752 supplied-chart emissions and 17,280 synthetic menu decisions. The Eye replay reconstructed all 1,036 physical trigrams, including nine frame glyphs, against both canonical tables. It reproduced 540 observed decisions and 107,460 decisions across the 199 text controls. Every primary text-control score was zero. The exact scramble census below explains why these controls could only tie an Eye result that failed at training.

### Independent charts, arbitrary aliases and plural wording

The singular near-atlas menu had 67 of 900 placements where both independently charted training legs were compatible. The plural menu had 104. Neither had a pair that reached the complete forecast requirement or either complete-clause law. The entire Eye body was eligible in each of the four all-start censuses below. In each, zero starting locations both fitted training and met the within-leg forecasts. A fixed per-letter alias capacity of three yields 47 short and 13 long singular starts. A capacity of four yields 36 short and 10 long plural starts. All other starts contain a glyph that would have to name different letters. None of those unrestricted-alias single-leg survivors pair at the independent near-atlas displacements.

| Clause leg | Starts | Independent training fits | Complete alternating | Complete free two-alias | Complete with any fixed alias capacity |
| --- | ---: | ---: | ---: | ---: | ---: |
| Singular short | 838 | 250 | 0 | 1 | 47 |
| Singular long | 811 | 274 | 0 | 0 | 13 |
| Plural short | 829 | 304 | 0 | 0 | 36 |
| Plural long | 802 | 313 | 0 | 0 | 10 |

The three- and four-alias counts are capacities of freely chosen homophones within a leg. Ordinal alternation still separates the two competing laws. All 16 singular plants still passed when the long leg was independently renamed. The exact alternating law rejected all matched breaks at their designated placements, while the relaxed two-alias law admitted two. Three singular text scrambles found one isolated exact short-form start each, and zero found a long-form start. The plural shared-chart result was 0/180 training fits with ten potential forecast cells from five tags. Its whole-menu tail was 200/200. All 16 plural plants re-encoded their 49 glyphs exactly and reached their full forecasts. The 16 plural chart breaks had zero matches. Each of the 199 plural word controls gave zero exact short starts and zero exact long starts.

### A three-letter omission beyond the fixed words

No aligned suffix could be produced by at most three swapped letter pairs in any of the four atlas framings. All 24 supplied-chart omission controls passed and all four constructed violations failed the appropriate check. The observed minima below count required nonfixed unordered pairs even where they share a label and thereby also violate the involution.

| Continuation menu | Nominal / distinct layouts | Fewest required unordered pairs | Fits the three-swap law |
| --- | ---: | ---: | ---: |
| Short and long, same displacement | 180 / 160 | 11 | 0 |
| Short and long, independent displacements | 900 / 828 | 8 | 0 |
| Complete printed atlas cores | 18 / 18 | 20 | 0 |
| Consecutive 12-cell subwindows of the printed cores | 317 / 233 | 8 | 0 |

The all-body comparison enumerated 602,920 possible cross-body starts in the two roles. It found 164 exact leading flanks of length ten. Of these, 156 lay entirely within the frozen first 25 body cells and eight extended beyond them. Zero had an admissible shifted suffix. The 399 histogram-preserving suffix shuffles each retained the 156 fixed flanks and gave zero admissible shifted suffixes, so the inclusive tail was 400/400. Each shuffled sheet changed 769–796 cells. The largest number of attempts for any panel suffix was 20. Both prefix-join implementations matched the brute-force Eye census. The supplemental rule passed all 19,683 legal small cases and all 16 actual-size supplied plants. It rejected the constructed apparently legal swap whose letter never occurs in the optional slot.

### What agreement could identify on the synthetic windows

Under the exact post-training inventory null at the planted coordinates, matching all five forecasts had probability between 1/44,100 and 1/37,800. Matching the entire chart had probability between 1/889,056,000 and 1/762,048,000. Each of the 16 packets admitted 1,440 complete pairs under that control law. The denominators and forecast numerators agreed between the subset-permanent and inclusion–exclusion counts. The full numerator matched a second exact assignment count. These are synthetic fixed-registration probabilities.

The optional word was ambiguous despite that selectivity. Of 17,576 slot strings, 8,360 met the qualified forecast rule on the synthetic observation and 318 matched the entire two-leg partition, all with the same five forecasts and all ending in R. The first two places could use any ordered pair from `CDFGHJKOPQSTUVWXYZ`, with a repeated letter allowed only when it was absent elsewhere in the clause. That accounts for `18 × 17 + 12 = 318`. Every surviving string, including alternatives such as UFR, re-encrypted both windows on all 16 packets, for 5,088 checked placements. This is a fixed-window ambiguity, and only the reference FUR has the historical support used for this test.

The exact word-scramble census found 3,456 full singular aliases out of 3,732,480 arrangements and 24 full plural aliases out of 18,662,400 arrangements. All retained the original forecast sets in size and tag count. The exact fixed-registration chances were respectively 1/1,080 and 1/777,600. Every scramble preserved the entire training equality partition. That invariance accounts for the uniform primary and plural Eye null scores.

### Sensitivity to ignored glyphs

Both exact mismatch-certificate implementations agreed on every whole-body starting location. The minimum number of ignored points is known through three. The last column collects every window proved outside that radius.

| Leg | 0 | 1 | 2 | 3 | At least 4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Singular short | 0 | 7 | 111 | 260 | 460 |
| Singular long | 0 | 0 | 1 | 78 | 732 |
| Plural short | 0 | 0 | 0 | 0 | 829 |
| Plural long | 0 | 0 | 0 | 0 | 802 |

Neither singular nor plural had a near-atlas pair with a total of three or fewer ignored cells across both legs, even with separate charts and different displacements. The 80 controls spanned zero through four prescribed changes and all certified the intended radius decision.

No Eye candidate produced text to inspect. The literal clauses and alternative strings in the receipts come from the historical source or from synthetic spelling controls.

## Limits

The principal negative covers the specified normalized singular and plural clauses, tagged exactly as prescribed, on the given Eye framing. The strongest two-alias census also excludes the two exact full-length long forms throughout the bodies with independent charts and freely chosen aliases, even before testing the optional-word pairing. The transport arguments cover only a shared reset and shared injective occurrence-parity chart with one three-letter slot and the prescribed flanks. Different plaintext wording, token boundaries, alignment geometry, or a mechanism whose label meanings change with additional state remain open. The linked atlas rows overlap and the scrambling tails condition on the already selected atlas and forms. The synthetic results concern two windows only. No owner recovery gate was run.

## Next

The other function-word omissions in Table 4.10 share the intact long forms, which already failed the all-start two-alias census. The completed menus cover both historical forms, separate charts, three-cell robustness, and the chart-free omission signature at the specified flank widths. Further work would require a different source, mapping law, or flank prediction. This closes W258.

WORK_SUMMARY id=W258 verdict=NOTHING readable=no gate=none eye_data=yes minutes=24
