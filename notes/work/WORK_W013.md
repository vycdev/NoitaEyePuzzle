# W013 — Qualify Parker feedback certificates on true moves (Codex worker, GPT-6.2 Sol, 2026-12-03 08:22:41–08:31:08 UTC)

## Result

With the chart and letter labels supplied, all eight Parker controls predicted every covered transition after training, 1,468 out of 1,468.
The difference constraints rejected all eight independent-permutation controls and all eight swapped-letter controls from the traces alone.
The fixed-point and cycle checks without the chart passed every swapped-letter control, including on complete moves.
This qualifies a filter for supplied transitions. The Eye messages and the owner plaintext-recovery gate were outside the test.

## Test as fixed before running

Protocol recorded at 2026-12-03 08:26:08 UTC, before generating cases. The chart is the supplied identity on `F83`, with one shared coordinate system for state, letter and output. A row is the true visible-state transition `(s,b,t)` with `t=M_b(s)`. Computation uses generated field labels only. The input references are the W013 queue entry, the Parker formula and its corrections. [Queue](IDEA_QUEUE.md#w013--qualify-parker-feedback-certificates-on-true-moves), [gather step 2246](../gather/GATHER_2246.md#stage-2b--parker-squares-the-one-compact-non-isolinear-family), [check 2246](../check/CHECK_2246.md).

A Parker move satisfies `t=s+θ(b−s)`. Let `d=b−s`, `y=t−s` and `z=t−b=y−d`. Equal `d` forces equal `y`, and the `d→y` and `d→z` columns must both be injective. For a full move, reflection `s↦b−s` conjugates it to `id−θ`. Thus each move has exactly one fixed label, distinct across letters, the fixed offsets `b−s` coincide, and all cycle-length multisets are the same. In the supplied chart the whole move also translates by the letter difference.

Sample eight distinct ordered pairs `(a_q,a_n)` uniformly without replacement from the lexicographically ordered pairs with `2≤a_q,a_n≤82`, `a_q≠a_n`, and with `a_q a_n` and `(a_q−1)(a_n−1)` nonzero squares. The positive key is `θ(d)=c+a_q d` on nonzero squares, `θ(d)=c+a_n d` on nonsquares and `θ(0)=c`, with arithmetic modulo 83. The square criteria put the two nonzero input classes into opposite output classes for both multiplier functions, and the common shift `c` preserves both permutations. Use Python `random.Random(20261203013)`. First sample the eight multiplier pairs. In case order, draw `c` uniformly, sample and sort six distinct letters, draw one uniform entering state, choose 512 letters uniformly with replacement from the six, draw six independent uniform permutations in sorted letter order, and draw one uniform unordered pair of letters to swap. Generate each positive and independent-permutation trace chronologically with feedback, the same opening state and the same letter sequence. For the wrong-letter control, keep the positive trace's states and outputs and swap the two supplied letter labels throughout the trace and the six full maps. This preserves the unlabeled permutations, their cycle data, the trace and four correct labels.

Fix three disclosure levels on each arm. Training uses the first occurrence of each of the first 32 distinct differences in trace order, with cutoff at the 32nd first occurrence. Predict every row strictly after the cutoff whose difference is in those 32, without any further updates. Report uncovered suffix rows separately. The second disclosure uses all 512 trace rows. The third uses all 83 cells of each of the same six letter moves. For each level compare the difference constraints with forced fixed-point/cycle checks on those very rows. For fixed points, require one per move and test whether the possible positions permit distinct representatives. A fixed position already seen is forced, and a still-available position requires both endpoints unused. Compare that chart-free check with the common fixed-offset condition. The chart-free cycle check counts forced closed cycles by length, takes the per-length maximum across moves, and rejects if those counts, including the mandatory singleton, need more than 83 states. As a secondary complete-map check compare translated maps cell for cell. On partial maps the structural checks are necessary conditions.

Report local difference consistency separately from extension feasibility. The exact completion predicate covers every remaining `d`, `y` and `z` exactly once using triples with `z=y−d`. Search via deterministic minimum-column exact cover with ascending ties and row order `(d,y)`, capped at 4,096 visited nodes per call. A locally contradictory packet is UNSAT before search. Exhaustion is UNSAT, a replayed witness is SAT, and hitting the cap is UNKNOWN. Validate the predicate against exhaustive permutations in `F3`, `F5` and `F7` before generating the main suite, testing all partial functions in the first two fields and all partial injections in the third. Include at least one locally consistent but nonextendible tiny partial as an audit of the distinction. Verify SAT witnesses and replay full positive moves and chronological traces from the completed table using the translated state-axis move. No completed map or holdout goes into the training predictor or training completion search.

**Decision rule.** One frozen menu of three arms by eight cases and one 32-difference cutoff. Qualification requires all eight positives to make at least 20 holdout predictions and get every such prediction right, satisfy the orthomorphism constraints and every complete-move invariant, and have a verified whole-trace extension. Each negative arm must have at least seven of eight proved rejections by the difference/completion predicate on the ordered trace alone. The fixed-point/cycle checks are compared at the same disclosure levels and have no separate negative rejection threshold. A qualified synthetic filter is SIGNAL for this supplied-evidence task. A verified shortfall in positive correctness, complete-move checks or negative rejection counts is NOTHING for this qualification, while inadequate coverage, a failed audit or caps that prevent a decision leave UNCLEAR. Controls are reported as counts, with no population p-value. This benchmark does not exercise the owner plaintext-recovery gate.

**Prior overlap.** Targeted `Parker`, `orthomorph`, `diagonally cyclic`, `Latin square`, `feedback` and idea-ID searches found the I2246-14/15 proposals, I2243-4's different cycle-fingerprint proposal and unrelated feedback screens. The 2246 audit already derives the algebra and flags that copy arrows do not identify letter moves. The matched qualification on supplied true transitions is new to the located record. The closed-cycle count reuses the repository's partial-permutation component routine. [Ideas ledger](../IDEAS.md), [research map](../../data/research-map.json), [existing implementation](../../scripts/isomorph_sigma_deck_moves_20261024.py).

## What was run

Ran `python3 -B scripts/work/W013/qualify.py` with Python 3.9.6, one process, and the standard library. The launch was at 08:28:35 UTC. The run took 3.028 seconds, with 2.432 for exhaustive tiny controls and 0.597 for the main suite. The generator enumerated 1,560 eligible ordered multiplier pairs and used the eight seeded draws. The 24 arm cases supplied 12,288 ordered transitions and 11,952 full-move cells. All 72 disclosure checks returned a completion decision. A separate seed replay verified all 24 input digests, including all full-move cells, and independently tallied all 4,438 covered holdout predictions across the three arms. The single results file is 307,540 bytes. [Script](../../scripts/work/W013/qualify.py), [receipt](../../results/work/W013/qualification.json).

## Results

### Holdout predictions

| Parker case | Square, nonsquare multipliers | Training cutoff, rows | Covered holdouts correct | Uncovered suffix rows | Distinct differences in whole trace |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | 39, 62 | 43 | 187/187 | 282 | 83 |
| 2 | 37, 78 | 38 | 166/166 | 308 | 83 |
| 3 | 43, 46 | 47 | 191/191 | 274 | 82 |
| 4 | 34, 32 | 43 | 186/186 | 283 | 83 |
| 5 | 70, 30 | 36 | 186/186 | 290 | 83 |
| 6 | 70, 49 | 44 | 192/192 | 276 | 83 |
| 7 | 20, 47 | 38 | 181/181 | 293 | 83 |
| 8 | 65, 41 | 40 | 179/179 | 293 | 83 |
| **Total** | | | **1,468/1,468** | **2,299** | |

The same predictor gave 254/1,463 correct on independent permutations and 761/1,507 correct on swapped letters, with errors in every negative case. It was scored from its first observations even when its training assignments already conflicted. For example, in swapped-letter case 1 with zero-based trace indexing, row 39 supplies `(s,b,t)=(25,75,1)` and the predictor returns 72. At the trace level `(80,57,80)` and `(41,18,56)` both give `d=60`, while their `t−s` values are 0 and 15.

### Rejections on the same disclosures

Each cell is training / ordered trace / six complete moves, out of eight cases. The fixed-point column combines per-move feasibility and distinct positions across moves. The next column uses closed cycles and the mandatory singleton. Common fixed offset is chart-dependent.

| Arm | Local difference conflict | Proved no orthomorphism completion | Fixed-point conflict | Cycle conflict | No common fixed offset |
| --- | --- | --- | --- | --- | --- |
| Parker | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Independent permutations | 8 / 8 / 8 | 8 / 8 / 8 | 0 / 4 / 8 | 0 / 0 / 8 | 0 / 8 / 8 |
| Swapped letters | 8 / 8 / 8 | 8 / 8 / 8 | 0 / 0 / 0 | 0 / 0 / 0 | 2 / 8 / 8 |

Every negative training disclosure collided in both injective columns, and every negative trace also contradicted the equal-difference rule. The complete translation check passed 8/8 plants and rejected 8/8 cases in each negative arm. All 48 complete positive moves had the expected single fixed point and the exact cycle multiset of `id−θ`. The positive packet replays reproduced all 4,096 chronological transitions and 3,984 complete move cells. For example, plant 1 had cycle lengths `1,3,4,6,12,57` for every move.

### Partial completion audit

All eight training disclosures had a verified completion in 52–123 nodes. Those witnesses each differed from the planted table in 47–51 positions, showing how much of the table could vary after the 32 assignments. All eight whole-trace disclosures also had a replayed completion, in one or two nodes, and all eight complete-move disclosures took one node each. The two negative arms were rejected locally, before branching. The node cap never bound.

| Field | Legal full orthomorphisms | Partial tables checked | Extendible | Nonextendible despite local consistency |
| --- | ---: | ---: | ---: | ---: |
| 3 | 3 | 64 | 22 | 0 |
| 5 | 15 | 7,776 | 416 | 100 |
| 7 | 133 | 130,922 | 12,972 | 8,232 |

All 138,762 tiny decisions agreed with the independent exhaustive oracle. For example, in `F5` the partial assignments `2→0, 3→2, 4→1` are locally injective in both columns. They leave `y∈{3,4}` and `z∈{0,1}`, so `d=0` has no legal row because it requires `z=y`.

## Limits

The finite counts apply to six supplied letters, 512 consecutive transitions, the given chart and these two control distributions. The two-label swap preserves the chart-free invariants by construction. A common shift of all letter labels can be absorbed into the argument of `θ`, so these checks cannot certify absolute letter names. Positive predictions are conditional on the supplied prior state and letter and cover only the training differences. The main plants cover the shifted two-multiplier generator, while the algebraic constraints apply to every Parker table in a justified chart. Unknown chart recovery, inferring letter moves from copy arrows and Eye plaintext recovery remain untested. There were no Eye results or plaintext outputs.

## Next

On fresh synthetic traces, estimate how many certified transitions are needed to detect one corrupted letter or one wrong chart label, with the same checks and a fixed dose menu. Estimated cost 30–45 minutes.

WORK_SUMMARY id=W013 verdict=SIGNAL readable=no gate=none eye_data=no minutes=8
