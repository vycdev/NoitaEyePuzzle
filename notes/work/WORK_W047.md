# W047 — Distinguish predecessor erasure from a skipped marker (Codex worker, GPT-6.2 Sol, 2026-12-03T09:14:41Z–2026-12-03T09:20:04Z UTC)

## Result

None of the four marker rules restored two consecutive mapped pairs in any of the 18 registered right halos.
An exhaustive check of every one- or two-cell deletion from either endpoint also found no qualifying extension.
All four planted controls recovered the intended marker and rule.
The result closes these deletion rules at the tested edges and leaves other placements and hidden operations open.

## Test as fixed before running

Protocol recorded at 2026-12-03T09:16:22Z, before opening the Eye tables or running the controls. Targeted ledger and map searches found no earlier execution of this test. Step 286 froze the coordinates and tested undeleted and independently reset flanks. Step 1955 compared offset changes between disjoint windows and stopped after a weak synthetic power pilot. W024 tested two reserved checkpoint markers and literal headers. W047 tests one printed marker transferring across disjoint sets of bodies while the published partial maps stay fixed. [Marker audit](../check/CHECK_2134.md), [route-deletion audit](../check/CHECK_2146.md), [atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md), [offset-shift study](../RELABELSHIFT_20261127.md), [W024](WORK_W024.md).

- Read the orthodox glyph labels in `data/derived/trigrams.csv` with the existing read-only published-sheet loader and check them against `data/derived/messages.json`. Use natural message order and zero-based half-open body coordinates after removing the frame at index 0. Read registered coordinates from the atlas passage table. Require valid bijective maps at all 18 registered windows. Train on P01–P05 and score P06–P18. For each endpoint keep at most its first eight cells after the registered window, clipped to its own body boundary.
- Use all 83 body labels and four rules, for 332 marker–rule settings. The rules are `marker_only`, `predecessor`, `right_all`, and `successor`. The first three single-occurrence operations (marker alone, marker with predecessor, marker with successor) may act on either endpoint. The all-occurrences rule acts only on the second endpoint in the atlas orientation and removes every occurrence of the nominated label in that halo when the count is one or two. Both members of a two-cell operation must be inside the retained halo. Each trial deletes cells from one endpoint, then aligns the two retained sequences starting at the registered edge. No padding, refill, map extension, new offset choice or interior restart.
- Count the consecutive aligned pairs attested by the core map. Stop at the first mismatch, unmapped label or exhausted halo. Subtract the same row's unedited score and award the gain only if it is at least two mapped pairs. Use the best legal placement per row and setting, breaking placement ties by first endpoint before second and then by ascending deletion indices. Sum over rows, including zero scores. Select the greatest training total and break ties lexicographically by numeric glyph then rule name. Later support is the number of distinct unordered body pairs with positive row gain. Overlapping rows keep their scores in the sum and contribute only one support vote per body pair.
- Compare the selected setting with 199 arbitrary-placement packets using Python `random.Random(47004702)`. In each comparison and each endpoint/deletion-count group, replace its eligible masks by the same number of distinct uniformly sampled masks among all subsets of the eight-or-fewer cells of that size. The pair budget is two cells, with arbitrary subsets allowed. Take the same best row gain and sum across rows once per packet. Record both split medians and the exhaustive arbitrary-mask ceiling at each budget. The grading comparison uses the later median strictly.
- Use 199 fresh independent uniform permutations of the 83 marker identities with `random.Random(47004701)`. Keep the training names, selection and maps fixed. In each packet apply one common bijection to the selected marker identity in all later rows while preserving the selected rule. This breaks the training-to-test identity link while preserving all literal label patterns, map equalities, frequencies and shared rows. Equivalently, rescan the same marker menu in the permuted later naming and look up the frozen trained token. Use the later total once per packet with inclusive upper tail `(1 + count(null >= observed)) / 200`. Report the exact all-83 identity tail as a diagnostic only.
- Before scoring the Eyes, run one positive planted packet per rule, each with five early and 13 later comparisons, distinct early and later synthetic bodies, and a known core map. Each plant must pick its planted marker and rule, improve on at least two later body pairs, beat the matched arbitrary median and clear the label-permutation threshold. Include boundary, unedited and unmapped-label checks. Replay Eye scores independently by filtering original coordinate-tagged cells and checking against the set of core map pairs.
- A SIGNAL needs a positive training total, gains on at least two distinct later body pairs, a later total strictly above the matched arbitrary median and an inclusive permutation tail at most .05. Zero qualifying gains over the complete later menu is NOTHING and closes these four operations for these registered right halos. Other complete nonpassing outcomes with positive later gains are UNCLEAR. A failed control prevents grading, and unfinished comparisons remain UNKNOWN. The screen compares ciphertext structure and uses no plaintext or key recovery.

## What was run

Ran `python3 -B scripts/work/W047/marker_erasure.py --controls-only` before the full `python3 -B scripts/work/W047/marker_erasure.py` run on Python 3.9.6. The full run took 0.50 seconds in one process, of which 0.39 seconds were the repeated controls. The nine sequences agreed between inputs. The 18 registered cores yielded bijective maps and all 36 halos supplied eight cells. The 332 settings across 18 rows gave 5,976 setting–row scores and 931 legal marker placements. The run generated 199 common later identity permutations and 199 matched arbitrary-placement packets with totals for each split. The receipt includes input hashes, settings, core maps, halos and null totals. [Script](../../scripts/work/W047/marker_erasure.py), [receipt](../../results/work/W047/marker_erasure.json).

## Results

| Rule | Legal early placements | Legal later placements | Qualifying early / later gains |
| --- | ---: | ---: | ---: |
| Marker alone | 80 | 208 | 0 / 0 |
| Marker and predecessor | 70 | 182 | 0 / 0 |
| All occurrences on the second endpoint | 39 | 100 | 0 / 0 |
| Marker and successor | 70 | 182 | 0 / 0 |

All unedited prefixes scored zero. The training tie selected glyph **0** with marker-only deletion, and that glyph occurred in none of the tested halos. Its training and later totals were both zero, with support in **0 of 6** distinct later body pairs. The matched arbitrary median was zero in both splits with no eligible masks for the selected setting. All 199 permuted later totals were zero, giving inclusive **p = 1.000**. The all-identity check gave **83/83** ties.

A separate replay from the JSON body values checked the coordinates, maps and first two retained pairs after each of 1,296 arbitrary masks, split into 288 single deletions and 1,008 double deletions. The only first-pair match under any mask was at P06. Deleting E4 body cells **99–100** (glyphs **26, 13**) pairs E3 cell 90 (glyph **63**) with E4 cell 101 (glyph **67**). The next pair, E3 cell 91 to E4 cell 102 (**18 → 42**), fails the fixed map. There were no qualifying outputs and no plaintext outputs.

| Planted rule | Early total | Later total | Later supporting pairs | Later arbitrary median | Identity p |
| --- | ---: | ---: | ---: | ---: | ---: |
| Marker alone | 35 | 91 | 13 | 21 | .005 |
| Marker and predecessor | 30 | 78 | 13 | 0 | .005 |
| All occurrences on the second endpoint | 30 | 78 | 13 | 6 | .005 |
| Marker and successor | 30 | 78 | 13 | 0 | .005 |

Each plant selected glyph 82 and the planted rule. In the marker-only plant, a second instance of glyph 82 remained an ordinary mapped label. Boundary and unmapped-label checks passed.

## Limits

The negative applies to immediate continuation of the 18 published partial maps under one-sided deletions within the eight-cell right halos and a minimum gain of two previously mapped pairs. The registered rows overlap within each split, so the 13 later rows are six body pairs and need not represent independent events. Left halos, core edits, two-sided edits, longer gaps, fresh map entries and state changes without a visible marker remain open. The tagged plants validate recovery of strong examples of these rules. Sensitivity to rare effects or short traces remains unknown.

## Next

Test the eight-cell left halos with the same maps and body split, scoring outward from each registered start and defining predecessor and successor in body reading order. Estimate 30 minutes.

WORK_SUMMARY id=W047 verdict=NOTHING readable=no gate=none eye_data=yes minutes=5
