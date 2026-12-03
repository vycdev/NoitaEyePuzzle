# W049 — Qualify the missing-class rule for three-cell deals (Codex worker, GPT-6.2 Sol, 2026-12-03T09:18:22Z–2026-12-03T09:23:46Z UTC)

## Result

With a supplied three-class chart, six training bodies selected the generating phase in all eight synthetic plants.
All eight plants passed on three held-out bodies each, with 275 correct recurrence links and zero violations.
All eight matched nulls selected the same phase as their plants and retained legal class counts, but broke 175 of 275 held-out links.
This qualifies the missing-class rule as a supplied-chart diagnostic under the frozen simulation. Chart inference and relevance to the Eye messages remain open.

## Test as fixed before running

Protocol recorded at 2026-12-03T09:19:41Z before generating any test cases. The only research inputs are the W049 specification and the cited notes. The script uses synthetic labels `0–82` and the nominal lengths `98,102,117,101,136,123,118,119,113` in the specified natural order. It reads no Eye data. [Queue](IDEA_QUEUE.md#w049--qualify-the-missing-class-rule-for-three-cell-deals), [gather I2139-3](../gather/GATHER_2139.md#ideas), [check I2139-3](../check/CHECK_2139.md#ideas)

The targeted ledger and map search found the untested I2139-3 proposal and the earlier deterministic perfect Gilbreath banks. W016 ruled out its two-bipartition model on disjoint pairs. W049 tests the transfer of an ordered constraint across imperfect triplets with three classes and a supplied chart. The earlier tests supply neither the generator nor a scorer for this recurrence. [I2139-3 ledger row](../IDEAS.md#L44768), [perfect-bank screen](../ELMSLEY_AND_CLASSIC_PRINCIPLES_20261024.md), [W016](WORK_W016.md)

- **Plants.** Generate eight independent matched pairs indexed `i = 0,…,7`. Use Python `random.Random` with seeds `4900100 + i` for the chart, phase and plant class traces, `4900200 + i` for plant label draws, `4900300 + i` for null class permutations, and `4900400 + i` for null label draws. Shuffle the 83 labels and take consecutive groups of sizes 28, 28 and 27 as classes 0, 1 and 2. Draw one uniform phase in `0,1,2` per packet, shared by all nine bodies and by its null. A phase is the zero-based start of the first complete triplet. Use nonoverlapping triples from that start and ignore incomplete head or tail cells in scoring. Give those cells independent uniform classes in the plant and retain the classes in the null.
- **Recurrence.** In each body, every complete triplet independently has probability `1/3` of being imperfect. Perfect triplets uniformly order the three distinct classes. The first imperfect triplet doubles a uniform class. Each subsequent imperfect triplet doubles the preceding imperfect triplet's missing class, including across perfect triplets. For each imperfect triplet, independently choose its missing class uniformly among the other two, use one copy of the remaining class, and uniformly order the three cells. The missing-class state starts fresh for each body. Draw each emitted label uniformly from its class after excluding the preceding label in the same body, including across triplet boundaries.
- **Matched null.** Independently draw one uniform permutation of the three class names per imperfect triplet and apply it to those three cells, with all six permutations eligible. Retain the chart, phase, complete-triplet locations, multiplicity patterns, perfect class triples and unscored edge classes. Redraw all labels under the same within-body no-adjacent-double rule. The permutation preserves which two cells occupy the doubled role but breaks the recurrence in expectation. No histogram constraint or resampling on the null score applies.
- **Scoring and menu.** Supply the 83-label chart and bodies to the scorer. For each arm, choose among phases `0,1,2` by the smallest sum of class-count violations and recurrence violations on the first six bodies, breaking ties by smaller phase. A triple with counts other than `1/1/1` or `2/1/0` contributes one class-count violation and leaves the previous missing class available for the next legal imperfect triple. A recurrence link is one comparison from an earlier legal imperfect triple to the next within a body, whether it agrees or fails. Score the final three bodies only at the selected phase. A packet passes if the three bodies together have zero violations of either kind and at least eight recurrence links. The fixed menu has eight matched pairs, 48 training phase evaluations and 16 selected-phase holdout evaluations. Record planted-phase recovery for interpretation. It adds no pass requirement.
- **Replay and decision.** Independently reconstruct every class cell from the emitted labels using the reverse chart, compare with the generated traces, and replay class counts, recurrence links, score totals, phase selection and decisions. Check exact lengths and no adjacent doubles, the plant's full recurrence at its generating phase, and the null's matched class patterns in all nine bodies. One process per script, run sequentially. With replay agreement, at least 7/8 plant passes and at most 1/8 null passes qualify as `SIGNAL` on these synthetic inputs. Below seven plant passes with at most one null pass gives `NOTHING` for this qualification, provided at least seven plants have eight true-phase holdout links. Excess null passes, inadequate plant coverage or unresolved replay give `UNCLEAR`. An execution blocker preventing the screen from running gives `BLOCKED`. Report the finite counts without a population p-value. This test leaves the plaintext-recovery gate at `none`.

## What was run

Ran `python3 -B scripts/work/W049/screen.py` and then `python3 -B scripts/work/W049/replay.py` with Python 3.9.6, one process at a time, from 2026-12-03T09:22:25Z to 2026-12-03T09:22:26Z. The scripts measured 0.139076 seconds for generation and scoring and 0.074265 seconds for independent replay. All 16 nine-body packets, 48 training phase evaluations and 16 selected-phase holdouts completed. The two scripts use only Python's standard library. The three compact result files total 183,618 bytes. [Screen](../../scripts/work/W049/screen.py), [independent replay](../../scripts/work/W049/replay.py), [packets](../../results/work/W049/packets.json), [scores](../../results/work/W049/scores.json), [replay summary](../../results/work/W049/replay.json)

## Results

Both arms uniquely selected the generating phase in every pair. Each plant had zero training and holdout violations at that phase. Every null had zero held-out class-count violations. The difference was the order of the class roles across imperfect triplets.

| Pair | Generating and selected phase, both arms | Plant training costs at phases 0/1/2 | Null training costs at phases 0/1/2 | Holdout links per arm | Plant link violations | Null link violations |
| ---: | ---: | --- | --- | ---: | ---: | ---: |
| 0 | 1 | 54 / 0 / 63 | 70 / 39 / 85 | 32 | 0 | 23 |
| 1 | 0 | 0 / 67 / 49 | 37 / 84 / 58 | 38 | 0 | 22 |
| 2 | 2 | 71 / 48 / 0 | 89 / 67 / 46 | 38 | 0 | 22 |
| 3 | 1 | 50 / 0 / 74 | 56 / 35 / 88 | 36 | 0 | 26 |
| 4 | 0 | 0 / 85 / 57 | 45 / 89 / 75 | 28 | 0 | 18 |
| 5 | 1 | 64 / 0 / 77 | 65 / 49 / 97 | 34 | 0 | 20 |
| 6 | 1 | 50 / 0 / 73 | 59 / 38 / 71 | 33 | 0 | 20 |
| 7 | 0 | 0 / 80 / 49 | 56 / 86 / 72 | 36 | 0 | 24 |
| **Total** | **8/8 plants and 8/8 nulls** | | | **275** | **0** | **175** |

The independent replay reconstructed all 16,432 class cells from the saved labels and chart, including the unscored edge cells. It verified all 2,695 true-phase matched triplet pairs, of which 864 were imperfect and 723 changed class names in the null. The 792 full-plant links included 521 spanning at least one perfect triplet. All scoring decisions and no-adjacent-double checks agreed. [Scores](../../results/work/W049/scores.json), [replay summary](../../results/work/W049/replay.json)

Inspection of pair 0's seventh body showed `110 | 201 | 102 | 202` at phase 1 starting at body cell 19, zero-based. The first triplet misses class 2, which doubles in the last triplet at cell 28 after two perfect triplets. The paired null has `110 | 112` starting at cell 10, where the second triplet doubles class 1 despite the preceding missing class being 2. Inspection covered synthetic class and label traces. [Packets](../../results/work/W049/packets.json)

## Limits

The result is conditional on the supplied 28/28/27 chart, one body-relative phase shared across the packet, independent per-body resets, the stated generator, its matched null and eight draws. The null preserves local multiplicities and the no-double rule. Per-label histograms, shared openings and copied passages are outside its matching constraints. Whether a chart can be inferred, a physical deal can generate these particular traces, or any of the Eye messages follow the rule remains unknown. All inputs were synthetic and the plaintext-recovery gate was outside scope.

## Next

On fresh synthetic packets, hide the chart and try a capped training-only constraint search over the three phases and balanced class assignments. Freeze the first selected chart before testing held-out bodies, and apply the same search to fresh matched nulls. Estimated cost 45–60 minutes.

WORK_SUMMARY id=W049 verdict=SIGNAL readable=no gate=none eye_data=no minutes=5
