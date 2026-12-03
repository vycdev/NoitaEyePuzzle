# W185 — Check a repeated indicator slot inside the opening (Codex worker, GPT-6.2 Sol, 2026-12-03 22:12:08–22:30:33 UTC)

## Result

No eligible Eye training pair reused a literal tuple in any of the 12 candidate slots. The selector fell back to an offset with no eligible pairs.
Both whole-selector nulls gave an inclusive tail of 397/400 (.9925).
With the suffix fixed, even an opening relabeled to create reuse cannot add a conflict-free prediction in cells 27–39 over the undeleted baseline.
The strong supplied-marker plants passed 24/24. The exact-fork stress plants passed 3/24, so the screen has limited sensitivity when support is sparse.
The result applies to this literal-reuse menu and comparison rule. The Eye plaintext and framing remain open.

## Test as fixed before running

Frozen 2026-12-03 22:13:59 UTC, before loading either Eye table or generating controls. The exact data allowlist is `data/derived/trigrams.csv` and `data/derived/messages.json`. Read the tables without regenerating derived files. Use E1,W1,E2,W2,E3,W3,E4,W4,E5 and remove exactly the first raw trigram. Body coordinates start at 0, so body offset 1 is raw trigram index 2. Compare the 12 slots (starts 1–4, widths 1–3). A pair qualifies for a slot only if its first literal mismatch is strictly before the first removed cell. Compare tuples at identical body offsets, without normalizing glyph names.

For each slot, count literal tuple reuse among eligible unordered pairs of the first six panels. Rank by reuse count, then by summed gain in locally consistent repeat-supported arrows over the undeleted baseline on the same pairs. Break residual ties by shorter width and then earlier start. In the first 24 surviving cells, count all aligned arrows, including singletons. An arrow is repeat-supported if it occurs at least twice and every observation at either endpoint gives that same arrow. Apply the one winning slot to eligible ordered source-to-target pairs from E1/W1/W2 to E4/W4/E5. Compare the undeleted baseline and all three other deletions of the same width on exactly this selected pair cohort. For each pair, score only original body offsets 27–39 inclusive. A hit is an occurrence of an already supported arrow. Deduplicate hits globally by ordered glyph pair and retain pair and position provenance. Score a contradiction at every aligned cell where a trained forward or inverse endpoint predicts an incompatible partner, counting the cell once if both directions fail. Unknown endpoints make no prediction. Count both raw tuple-reuse edges and the largest matching of these edges with distinct source and target panels.

A structural call requires positive training reuse, a held-out reuse matching of at least two, at least three distinct correct held-out arrows, zero held-out conflict cells and strictly more distinct correct arrows than each undeleted or equal-width alternative. A positive control succeeds only if the selector recovers its supplied slot and passes this structural call. Require at least 18/24 successes and at most 2/24 structural calls on shared-opening-only packets. Use two positives and two controls in each of the 12 slot strata. Synthetic packets use nine 64-cell bodies with separate chart cohorts A (E1,W1,E2) and B (others), split at body 0 for start 1 and body 1 otherwise. In positives, two charts encode one shared role sequence through body 39, with cross-cohort reuse of marker glyphs at different latent roles. Insert the supplied marker tuple and truncate to 64 cells. Place two occurrences of every marker-linked role into a shuffled support block at raw body offsets 7–23 and one guaranteed occurrence into 27–39. Randomly fill other positions with a 13-role no-double carrier. For controls, retain the two literal opening cohorts through body 19 and 15 respectively, using independent carriers and no indicator, then continue independently. Both arms use no-double sequences over an 83-label alphabet. Fix plant and control seeds at 185001 and 185002.

Pre-run engineering detail, 2026-12-03 22:14:56 UTC. In the strong positive, offsets 24–26 alternate two already supported marker-linked roles so wider deletions cannot gain a fresh repeated role merely by extending the training endpoint. For starts above 1 the two charts have one common role for the initial body cell. Keep it outside offsets 1–6 in positives so it contributes no spurious literal reuse near the marker.

For the Eye comparison, condition on the complete within-panel equality partitions of the first 24 body cells, literal pairwise fork depths, the observed alphabet, and each panel's exact labeled histogram from body 24 to the end. Every randomized body must have no adjacent equal glyphs. Form opening equality components from internal equality classes and cross-panel equalities required by the forks. Preserve within-panel disequalities, fork mismatches, and the opening-to-suffix no-double boundary. Use a reversible kernel that randomly recolors a single opening component uniformly over admissible labels or proposes a uniform within-panel suffix transposition and accepts legal swaps. Use an equally weighted mixture with fixed 4,096 steps from the observed packet to one hub, then 4,096 steps separately from the hub to each of 399 children, seed 185003. Under the uniform law conditional on those statistics, reversibility makes the observation and children exchangeable conditional on the hub. This design does not require independent uniform draws from the entire feasible set. Replay the entire 12-slot selector on each child.

Use the inclusive lexicographic upper tail of (structural call, minimum of training reuse and held-out matching size, correct-arrow margin over the strongest comparison, distinct correct arrows, negative conflict cells, training reuse, held-out matching size), with the observation included in the denominator of 400. The structural-call coordinate requires both recurrence and transfer. The remaining coordinates give a fixed order among calls and misses. Require tail ≤.05 and the structural and calibration criteria for SIGNAL. Audit variation of eligible pairwise tuple-equality indicators across the hub children. A test whose relevant indicators cannot change is unpowered even if other labels move. If the calibration passes and the Eye rule fails with useful null variation, record a bounded miss. If qualification or relevant variation fails, report that limitation as UNCLEAR. No textual decoding or unknown-key fitting is part of the screen.

Replay all slot and arrow coordinates from the JSON physical rows, independently of the CSV scorer. Record every selected prediction and contradiction with its original body and training positions. Verify constraints on all 399 packets and use a separate replay of the scoring rules.

Prior overlap checked in `notes/IDEAS.md` and `data/research-map.json` using indicator, frame and binding terms. I2214-3 was still deferred. CHECK_2214 distinguishes this from [FRAMEIND Step 1860](../FRAMEIND_20261126.md), which checks the removed frame glyph against opening depth, copy offsets and echoes. [HEADERIN Step 1827](../HEADERIN_20261126.md) tests encrypted first-glyph survival and supplies the public fork geometry. The fixed interior removal and held-out arrow comparison are new here. Since the CLI in `scripts/corpus.py` rewrites derived files, use the committed tables and an independent physical replay.

## What was run

The primary calibration ran in 0.607 s. The primary sampler and full-selector replay on 399 children took 38.273 s. The first Eye invocation saved the selector receipt then stopped on a sampler assertion before any child was drawn. Three forks fell at the opening/suffix boundary, body offset 24. The correction enforced inequality there during every suffix swap, then resumed the null against the saved decision. The selection, inputs, draw count, seed and acceptance rule were unchanged.

The independent implementation reconstructed 1,036 raw trigrams from the physical eye coordinates and matched both committed tables and all 36 forks. It checked the complete primary receipt, 48 synthetic decisions and all 798 child packets, including the opening partitions, opening/suffix boundary, fork depths, suffix constraints and replayed selector scores. The measured fixed-suffix generation took 35.634 s. Independent scoring took 3.884 s for the primary and 2.172 s for the fixed-suffix control.

Reproduction from the repository root uses Python 3.9.6 and the standard library. The fixed-suffix rerun used the saved Eye receipt, reproduced the same inclusive count and passed packet-digest verification. Git did not ignore the generated directory, so the reproducible bulk packets were removed after verification to keep them out of the job's commit. [Run and artifact manifest](../../results/work/W185/reproduction.json)

```sh
export PYTHONDONTWRITEBYTECODE=1
mkdir -p generated/work_W185 results/work/W185
python3 scripts/work/W185/screen.py calibration
python3 scripts/work/W185/screen.py eyes
python3 scripts/work/W185/screen.py fixed-suffix
python3 scripts/work/W185/replay.py
python3 scripts/work/W185/replay.py --fixed-suffix
python3 scripts/work/W185/geometry.py
python3 scripts/work/W185/dominance.py
python3 scripts/work/W185/training_bound.py
python3 scripts/work/W185/stress.py
```

### Follow-up fixed at 2026-12-03 22:19:42 UTC

The primary CSV pass found no literal tuple reuse in the full menu. The primary sampler varied the reuse relation in the width-one active slots. In the longer active slots it changed literal labels without seeing a reuse event. Determine whether those longer events are logically forbidden by the conditioned fork and partition constraints or just sparse. First run 399 full-selector children using the same joint score and 4,096-step hub/spokes with seed 185004, holding every suffix cell from offset 24 onward fixed and recoloring the opening alone. This retains any actual local continuation and repeated-arrow structure in the later test window. Report the inclusive tail and which tuple indicators vary. This check can diagnose the primary law's shuffle assumption and cannot change the primary outcome.

Then enumerate every request consisting of a training reuse edge plus two test reuse edges with distinct source and target panels, across the same 12 slots. Test feasibility by contracting the opening equality components further to realize requested tuple equalities. Certify impossibility by a required disequality within a contracted component, or certify possibility by an explicit coloring over the observed 83 labels with the suffix and its opening boundary fixed. If a legal assignment has neither certificate, record it as UNKNOWN. For every feasible branch of those requests, bound the number of distinct correct held-out glyph arrows across the original eligible test cohort. Enumerate the retained training position sets on which each held-out endpoint could equal its label, using one opening class per panel and the actual suffix cells. Only a source and target with identical sets of at least two training positions can support an arrow. Include the joint tuple equalities, use an explicit coloring to certify an individual arrow possible, and count unresolved possibilities in the upper bound. Test the bound before checking conflicts, strict margin or selector rank. An upper bound below three rules out the full call under this fixed-suffix counterfactual, independently of Monte Carlo draw power. A larger bound reports remaining conditional opportunity only. Independently validate any coloring witnesses against direct equality partitions, forks and arrow occurrence sets.

### Follow-up fixed at 2026-12-03 22:22:13 UTC

The preceding count allows many arrows separately. Test whether any fixed-suffix counterfactual can clear the three-arrow and strict-gain hurdles together. For each tuple-feasible request class, enumerate exact held-out endpoint occurrence sets over the union of training cells of the chosen and comparison slots. Keep a profile only if it supports the arrow after the chosen deletion and the arrow cannot contradict another observed cell in its own held-out panel pair. For each comparison, a strict gain requires at least one such profile supporting an arrow after the chosen deletion while failing to support that arrow in the same pair under the comparison. Certify a comparison obstruction if there is no compatible exclusive profile. Otherwise require three distinct correct arrows and at least one exclusive profile for each comparison simultaneously in a legal opening coloring. Stop at 100,000 distinct accumulated constraints per request class if needed, recording UNKNOWN on any exhaustion of budget or unresolved coloring. Verify constructive colorings by direct scoring. These are necessary conditions unless an explicit witness also passes the full selector, including zero total conflicts and all distinct-arrow margins. The observed Eye decision is unchanged.

### Follow-up fixed at 2026-12-03 22:23:52 UTC

The fixed-suffix certificate held for all six eligible slots. Check whether it depends on the chosen forecast band at all. For each slot and eligible held-out panel pair, enumerate endpoint clock masks using each opening equality class or absence, crossed with each equality class of appended training cells 24 through 23 plus the width or absence. Treat the left and right mask choices independently, even when the real fork or label constraints would rule out their coexistence. Compare support in the candidate and undeleted training windows for every mask pair. If no pair of masks supports an arrow exclusively after a deletion, then every chart with these training partitions can only preserve or lose supported arrows under the deletion, regardless of which later positions are forecast. Repeat independently by enumerating the assignment-free position groups and comparing all support sets through direct set intersection. Record any cases that require the narrower fixed-suffix result. This check uses the original 12 slots and the original training length.

### Follow-up fixed at 2026-12-03 22:25:09 UTC

Stress the primary calibration on the public Eye fork geometry and on an ordinary recurring tuple with genuine chart transfer. Draw 24 paired synthetic packets with seed 185005, two replicates for each combination of eligible start 3 or 4, width 1–3, and latent alphabet size 13 or 27. Make the pair share one random no-double carrier and one sampled two-cohort chart bank. The positive inserts a literal marker whose glyphs name different latent roles in the two charts. The matched negative emits the same recurring tuple using common chart entries for the ordinary latent roles at that slot. Branch at offsets 2, 5, 9, 20 and 24 in both arms using the published 36-depth layout. Reserve fork labels outside both charts and replace W2/W3's slot cell at offset 5 if needed to respect the exact fork. Keep the 64-cell length, and draw the rest of the carrier without dedicated arrow-support blocks or a forced support pattern at training's end. Use the same frozen selector, comparisons and holdout. The stress calibration passes only with at least 18/24 correct calls on plants and at most 2/24 calls on ordinary recurring tuples. Report oracle-slot diagnostics to distinguish a low-support miss from the selector choosing a different slot. Replay all 48 decisions, branches and paired marker coordinates independently. This evaluates calibration scope without changing the registered Eye test.

## Results

### Registered screen

| Start | Widths | Eligible training pairs per width | Reuse pairs per width | Training arrow gain per width |
|---:|:---:|---:|---:|---:|
| 1 | 1–3 | 0 | 0 | 0 |
| 2 | 1–3 | 0 | 0 | 0 |
| 3 | 1–3 | 9 | 0 | −3 |
| 4 | 1–3 | 9 | 0 | 0 |

The first literal fork is at body offset 2. Starts 1 and 2 therefore offer zero pairs already separated before the slot. The selector chose start 1, width 1 by the frozen tie rule. It had zero held-out pairs, zero supported arrows and zero conflict cells. The undeleted baseline and all three comparison deletions also had zero on this shared empty cohort. The transfer tally is unpowered for the selected slot. The six eligible slots each fail the literal recurrence requirement independently of the fallback, with zero training or held-out reuse. No plaintext output was produced. [Eye selector and paired provenance](../../results/work/W185/eyes.json)

The registered calibration found the supplied slot with a structural call on 24/24 strong plants and flagged 0/24 shared-opening-only controls. Both constrained ensembles gave 397/400 inclusive and 0/399 structural calls. The primary shuffled suffix ensemble realized width-one reuse in five draws at start 3 and eight at start 4. With the suffix untouched, those counts were seven and nine. For widths two and three, literal labels varied but no new reuse was drawn. Those longer-slot Monte Carlo reuse comparisons are unpowered and remain UNCLEAR. [Calibration](../../results/work/W185/calibration.json) · [Primary null](../../results/work/W185/null.json) · [Fixed-suffix null](../../results/work/W185/fixed_suffix.json)

### Exact fixed-suffix follow-ups

| Slot | Tuple requests feasible / tried | Distinct correct arrows possible individually | Upper bound after excluding arrows with a local conflict |
|:---:|---:|---:|---:|
| 3, 1 | 54 / 54 | 18 | 13 |
| 3, 2 | 54 / 54 | 18 | 13 |
| 3, 3 | 18 / 54 | 17 | 12 |
| 4, 1 | 54 / 54 | 18 | 13 |
| 4, 2 | 18 / 54 | 18 | 13 |
| 4, 3 | 18 / 54 | 0 | 0 |

All 324 tuple requests resolved. Legal recolorings certify 216 feasible requests and collapsed opening or fork inequalities certify the other 108. Every eligible slot can therefore realize the required reuse under the conditioned geometry, including the widths whose sampled nulls saw none. Arrow counts in the table are unions of individually feasible arrows and give upper bounds on simultaneous predictions.

For each slot, every arrow supported after deletion that is correct and conflict-free within its held-out panel pair is already supported in that pair by the undeleted baseline. Independent per-panel occurrence-mask enumeration obtains the same zero upper bound on deletion-only correct arrows, even with cross-panel coloring constraints relaxed. This proves that a zero-conflict candidate cannot strictly improve in the fixed comparison band under any legal opening recoloring. Start 4, width 3 also cannot support even one correct distinct arrow under the joint tuple requirement. The training-only expansion found deletion-exclusive masks for all six eligible slots when the forecast labels were allowed to vary. The stronger obstruction depends on the later observations in this band. [Tuple and arrow certificates](../../results/work/W185/geometry.json) · [Comparison certificate](../../results/work/W185/dominance.json) · [Training-only check](../../results/work/W185/training_bound.json)

### Exact-fork calibration stress

The full selector called 3/24 supplied-marker plants at their true slot and 0/24 ordinary-rejoin controls. It selected the supplied marker slot in 8/24 plants. With the correct marker slot supplied for scoring, 17/24 reached three distinct arrows and all 24 had zero conflicts. Only 7/24 beat all comparisons and passed the full oracle-slot shape rule. Thus the loss of sensitivity includes insufficient strict improvement even when slot selection is bypassed. All 48 stress decisions and 1,728 fork depths replayed independently. [Stress receipts](../../results/work/W185/stress.json)

## Limits

NOTHING applies to fixed-width literal tuple reuse in these openings and the specified held-out transfer consequence. The primary screen is powered against its strong plants and limited against the exact-fork stress law. The longer-slot Monte Carlo tails give no per-slot inference. Exact feasibility and the comparison obstruction cover the specified partitions, first 24 surviving cells and fixed body positions 27–39. Other body slots, nonliteral indicators, different forecast windows, and actual plaintext or key recovery remain open. No recovery gate was run.

## Next

None within this menu. Literal recurrence already fails at every eligible slot, and exact comparison resolves the remaining fixed-band power question. Further work would require a different slot menu or a different observable than literal reuse.

WORK_SUMMARY id=W185 verdict=NOTHING readable=no gate=none eye_data=yes minutes=18
