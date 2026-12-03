# W020 — Transfer a ragged-column order across lengths (Codex worker, GPT-6.2 Sol, 08:31:31–08:37:42 UTC, 2026-12-03)

## Result

The supplied +1 links uniquely recovered the column order in all eight synthetic cases at widths 5 and 7.
Each recovered order predicted every +2 link and every signed column cut at the unseen length.
Both control arms passed 0/8, so the transfer cleared W020’s synthetic threshold.
Whether the Eye messages supply the required copy links and role signs remains unknown.

## Test as fixed before running

Use the shifted suffix from I2147-3 and the signed ragged cuts from I2151-4. The earlier `adfgx-direction-stream` research-map entry records columnar packing and length checks. The fixed-order survey in `scripts/spatial.py` scores adjacent repeats, and the keyed helper in `scripts/tier1_crib_quagmire83.py` builds a fixed alphabet book. Neither helper predicts links and cuts across lengths, so use a separate tagged-grid check. The ledger records these two transfer tests as gathered ideas, and the checkers identify the independently supplied displacement and phase contrast as prerequisites. [Gather 2147](../gather/GATHER_2147.md#ideas), [Gather 2151](../gather/GATHER_2151.md#ideas), [Check 2147](../check/CHECK_2147.md), [Check 2151](../check/CHECK_2151.md)

- **Inputs.** Generate four cases at each supplied width `w ∈ {5, 7}` in that order. For one-based case number `i`, use Python `random.Random(202612030820+i)` for the plant permutation, seed `202612030920+i` for a fresh independent holdout permutation, and seed `202612031020+i` for tags sampled without replacement from `0..82`. A draw matching the plant is retained. Each case has three row-major sources of lengths `4w+1`, `4w+2` and `4w+3`, with distinct prefixes and a common exact `2w+1`-tag suffix. Tags identify corresponding occurrences. Start each source with role `+1` and alternate `+1,−1` by source position, so role `(r,c)` is `(-1)^(r+c)` on these odd widths. Read each column top to bottom in the secret emission order, with no padding. Use this same order for all three positive reads.
- **Training menu.** Supply the width, the first two lengths and all transmitted-position pairs for their common tags. The two sources place the shared suffix one source position apart. Supply neither raw source ranks, the order, the role tape nor any cuts. Enumerate `5!` or `7!` orders per case, 20,640 total. For each supplied pair, map both transmitted offsets back to `(row,column)` using the candidate and the appropriate length. Require that adding one to the first source column gives the second, carrying to the next row at the right edge. The training filter tests the supplied pairs without using their presumed source locations.
- **Prediction.** Given the declared suffix geometry and third length, use every surviving order to predict the exact transmitted-position pairs between the first and third reads at displacement `+2` and every internal cut in the third read. A cut is the zero-based start offset of the next column, with the role immediately to its left and right. Include cuts with matching signs on both sides. For column shift `d`, the source column advances modulo `w` and the row advances by `floor((c+d)/w)`. In emission-slot coordinates the `+2` column map is the square of the `+1` map. Report coverage of wrap links explicitly.
- **Controls.** Keep both training reads fixed in both arms. In the first arm decode the expected links and cuts from a literal holdout read under the independently sampled permutation. In the second, keep the planted holdout order and tags and negate every holdout role. Keep the same scoring rule in all arms. Validate the entire training survivor list with a second implementation that reads literal ragged rows of source indices and compares index differences. Derive the held-out targets from tag matches and cumulative lengths of literal columns. Write the prediction packet before the grader reads the holdout packet.
- **Decision.** A case passes if its survivor set is nonempty and every surviving order predicts all held-out links and all signed cuts exactly. Report link and cut agreement separately as diagnostics. `SIGNAL` requires at least 6/8 positive passes, at most 1/8 passes in each control arm and a successful literal replay. Fewer positive passes with both controls behaving and complete replay gives `NOTHING` for this schedule. Excess control passes or a replay discrepancy gives `UNCLEAR`. An inability to execute gives `BLOCKED`, and an incomplete enumeration leaves the affected result unknown. The finite run uses one process, with a 60-second compute cap per stage. These are synthetic acceptance counts for the declared menu. The job uses no Eye offsets, canonical Eye inputs or owner plaintext-recovery gate.

## What was run

Ran [screen.py](../../scripts/work/W020/screen.py) with Python 3.9.6 and one process per stage. Generation took 0.009 s, training 0.494 s, and literal replay and grading 0.896 s. Training enumerated 120 orders per case at width 5 and 5,040 at width 7, for 20,640 total. The literal replay independently enumerated the same menu. The training stage wrote its predictions before grading opened the holdout packet. Seeds, lengths and rules are in the [frozen protocol](../../results/work/W020/protocol.md). The [receipt](../../results/work/W020/result.json) records per-case orders, cut signatures, control results and SHA-256 pins.

To regenerate from the repository root, run these commands in order. The original run applied a 60-second timeout to each Python command.

```sh
mkdir -p generated/work_W020
cp results/work/W020/protocol.md generated/work_W020/protocol.md
python3 -B scripts/work/W020/screen.py generate
python3 -B scripts/work/W020/screen.py train
python3 -B scripts/work/W020/screen.py grade
```

## Results

| Arm | Cases with all +2 links correct | Cases with every cut offset correct | Cases with every signed cut correct | Joint passes |
| --- | ---: | ---: | ---: | ---: |
| Shared order and roles | 8/8 | 8/8 | 8/8 | 8/8 |
| Independently permuted holdout | 0/8 | 0/8 | 0/8 | 0/8 |
| Reversed holdout roles | 8/8 | 8/8 | 0/8 | 0/8 |

The two training sieves agreed on all survivor lists, with exactly the planted order in each. The 104 training links included 16 row wraps. The positive holdouts had 104/104 correct links, including 32 wraps, and 40/40 correct signed cuts. The independently sampled control orders differed from their plants in all eight draws. Role reversal preserved the link and offset predictions and failed the sign checks in every case.

In case 1, the recovered width-5 read order was `(2,0,4,1,3)`. Source index 14 at row 2, column 4 shifted by two to index 16 at row 3, column 1, and the predicted link from emitted offset 11 to offset 17 matched the literal tagged read. From length 22 to length 23 the internal cuts moved from `(4,9,13,18)` to `(5,10,14,19)`. These outputs were inspected as positions and signs. The screen generated no text and used no Eye data.

## Limits

The result is conditional on a supplied width, noiseless shared-tag correspondences, a known suffix geometry and observable signed roles. It gives no estimate of success with sparse or incorrectly aligned links, repeated symbols whose occurrences lack tags, or an unknown width or phase convention. The two controls isolate order and sign changes in the synthetic model. This screen did not run the owner’s plaintext-recovery gate or test an Eye offset.

## Next

On fresh synthetic cases, withhold training links in a fixed menu that includes missing row-wrap links, and measure how many links suffice to preserve unanimous holdout predictions across all surviving orders. About 30 minutes.

WORK_SUMMARY id=W020 verdict=SIGNAL readable=no gate=none eye_data=no minutes=6
