# W052 — Check braid invariants across registered Eye passages (Codex worker, GPT-6.2 Sol, 09:20:59–09:26:04 UTC)

## Result

All 18 registered Eye passage pairs have different signed crossing sums under the Lab's crossing map in forward stored-digit order.
The endpoint cycle types agree in five pairs, and zero pairs agree on both invariants.
The 199 direction-count-preserving null packets all score zero as well, giving an inclusive upper tail of 1.000.
The exact sum mismatches rule out conjugacy for each tested pairing under this reading. Other braid encodings and traversals remain open.

## Test as fixed before running

Protocol recorded 2026-12-03T09:22:53Z, before opening the derived Eye inputs for this screen. Use P01–P18 exactly as registered in [the passage atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md). The atlas gives zero-based half-open coordinates in `values[1:]`. Process CSV rows in forward body index order after omitting index 0 and flatten the three stored `digits_base5` positions left to right. Cross-check the derived rows against `data/derived/messages.json`. `scripts/corpus.py` documents the convention and regenerates files, so only its source is read. The run has one fixed setting, 18 pairs and one packet statistic. The input allowlist is the named atlas note, the two derived Eye files, the task and reference notes read above, and the public Lab example. Work writes are confined to this note and the three W052 directories specified by the task.

The Lab's four assignments are up (1) = positive crossing of positions 0/1, right (2) = positive crossing of 1/2, down (3) = inverse of up, left (4) = inverse of right. Center (0) advances with straight strands. The signed sum is `#1 + #2 − #3 − #4`. Each crossing exchanges the corresponding endpoint positions in the permutation, regardless of sign. Compare cycle type as the sorted tuple of cycle lengths. Inverse cancellations and the braid relation preserve the signed sum, and the endpoint map is a homomorphism to S3. Conjugation preserves both the sum and the endpoint cycle type. The Lab construction previously drew whole-panel braids in physical row order and reported their sums and endpoint permutations. Step 1085 BRAID/BRAID_JUMP in `notes/IDEAS.md` and `data/research-map.json` dealt with adjacent-swap body charts and free-naming embeddings. I2142-2 remains marked gathered in the idea ledger. The new comparison is pairwise conjugacy of the registered windows under the Lab map and W052's canonical traversal. [S2142-23 overview](https://noita-research-lab.cee.wtf/evidence/files/d2bdee6d75257d76cbd35b1b1afb332872f8485babc1447978354881e1d69987.txt), [pinned construction](https://noita-research-lab.cee.wtf/evidence/files/ab959706ca475c1c3c329eaf8b4deea39d1a14e89e761ccede9267ba1bd37496.txt).

Run four hand controls before Eye access. The digits `1,3,0,2,4` cancel to the identity with signed sum 0. `1` and its conjugate by `1,2`, written `1,2,1,4,3`, have exponent 1 and distinct endpoint transpositions. Appending `1,1` to the conjugate preserves its endpoint permutation and changes its sum to 3. Comparing `0,0` with `1,4` gives equal sums and different endpoint cycle types. Independently replay endpoints by moving the entering strand labels between slots, then inverting that list to check the primary start-to-end permutation. Check signed sums from direction counts in the independent replay. Verify all real pair decisions from both methods.

For each of 199 null packets, use Python `random.Random(5202142)` in one seeded stream. In natural message order shuffle the list of flattened digit coordinates in each body once. Restrict its random order to each registered window, giving each window a uniform digit reorder with its direction counts preserved. Shared coordinates retain their relative order in overlapping selections, and exact repeats of a window reuse the same draw. The shuffles preserve counts of each direction, so the signed sum stays fixed and only endpoint agreement can change. In each packet count how many of the 18 pairs agree on both invariants. Compare the observed count to the inclusive upper tail `(1 + number of null counts at least as large as observed) / 200`. Treat this as a conditional order comparison on the chosen windows.

A verified mismatch in either invariant falsifies conjugacy for that pairing under this dictionary and traversal. Complete agreement across the 18 rows and inclusive tail ≤0.05 is SIGNAL. Any verified mismatch fails the full prediction and gives NOTHING for a completed run. Complete agreement with a larger tail, a failed control or an incomplete check gives UNCLEAR. A pair that agrees on both invariants survives only these necessary tests. There is no decryption or fitting stage.

## What was run

One serial Python 3.9.6 run started at 2026-12-03T09:24:47Z and ended at 2026-12-03T09:24:49Z. The script measured 2.189 seconds through result construction. It verified all 1,036 CSV glyphs against the derived JSON and checked the shared glyph-equality pattern within each atlas pair. The 18 pairs use 29 distinct windows, with 1,030 trigram occurrences across the 36 window sides. The script checked those windows and 199 shuffle packets at the single frozen setting.

`python3 -I -B scripts/work/W052/check_braids.py > results/work/W052/braid_invariants.json`

The [script](../../scripts/work/W052/check_braids.py) and [receipt](../../results/work/W052/braid_invariants.json) include the paired window coordinates, full endpoint permutations, direction counts, four controls, 199 null scores and input SHA-256 hashes. The Lab construction text matched the SHA-256 in its link. The temporary source copy was removed because the local ignore rules do not cover the W052 folder.

## Results

All four hand controls passed. Tracking strand labels in position slots agreed with primary permutation composition on all 29 distinct Eye windows and 5,771 shuffled windows. A separate replay expanded the JSON numeric values to base five and tracked the strand labels as a string. It matched the signed sums, permutations and cycle types on all 36 Eye window sides.

| Pair | Signed sum left / right | Endpoint cycle lengths left / right |
| --- | ---: | --- |
| P01 | 9 / 13 | (1,2) / (1,2) |
| P02 | 15 / 8 | (1,2) / (3) |
| P03 | −4 / 10 | (3) / (3) |
| P04 | 18 / 11 | (1,1,1) / (1,2) |
| P05 | −3 / 13 | (1,2) / (1,2) |
| P06 | 17 / 10 | (1,2) / (3) |
| P07 | 17 / 13 | (1,2) / (1,2) |
| P08 | 17 / 14 | (1,2) / (3) |
| P09 | 15 / 18 | (1,2) / (3) |
| P10 | 15 / 12 | (1,2) / (1,1,1) |
| P11 | 9 / 24 | (1,2) / (3) |
| P12 | 16 / 17 | (3) / (1,2) |
| P13 | 15 / 14 | (1,2) / (3) |
| P14 | 10 / 14 | (3) / (3) |
| P15 | 18 / 17 | (1,1,1) / (1,2) |
| P16 | 11 / 14 | (1,2) / (3) |
| P17 | 13 / 14 | (1,2) / (3) |
| P18 | 14 / 35 | (3) / (1,2) |

The signed sums agree in 0/18, the endpoint cycle types agree in 5/18, and 13/18 fail both checks. The packet statistic was 0/18 for the Eyes and 0/18 in all 199 nulls, giving `(1 + 199) / 200 = 1.000`. This null distribution is forced by the count-preserving shuffles once every pair fails the signed-sum check. The signed-sum mismatches themselves constitute the falsification. The output consists of invariant records only.

## Limits

The negative applies to conjugacy of the 18 exact window pairs with the pinned direction map and the forward stored body traversal. The registered windows overlap, so the 18 comparisons are dependent. The work leaves other direction maps, other boundaries, and a braid readout rule UNKNOWN. No plaintext or key recovery was attempted.

## Next

Retire conjugacy for these pairings under the tested map and traversal. An independently specified crossing map or set of passage boundaries would permit one new check with the same invariants, about 20 minutes including source verification.

WORK_SUMMARY id=W052 verdict=NOTHING readable=no gate=none eye_data=yes minutes=5
