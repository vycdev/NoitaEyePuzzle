# W018 — Test hidden Trifid coordinates on known copies (Codex worker, GPT-6.2 Sol, 2026-12-03T08:28:38Z–2026-12-03T08:34:57Z UTC)

## Result

The hidden-chart screen retained all eight true Trifid packets and rejected all eight trials in each negative arm after the second copy window.
The second window raised wrong-period rejections from one to eight. Mismatched copies were already rejected at training.
W018 passed its synthetic qualification. In every negative packet, the combined windows directly tied all three coordinates of at least one pair of distinct output labels.
The result applies to the fixed alignments and periods in this experiment. Compatibility under other alignments, chart recovery, and application to the Eye Messages remain untested.

## Test as fixed before running

Fixed at 2026-12-03T08:30:27Z before generating any packets. I2132-3 in the idea ledger is marked untested. Steps 1148 and 1150 excluded a canonical numeric embedding by inverse-cell support. This test instead hides the output chart and uses supplied equalities between copies at different periods. The historical encoder uses the same block convention, but its import writes to the older work directories, so W018 implements the block operations in a standalone script. [Gathered idea](../gather/GATHER_2132.md#ideas) · [Earlier numeric Trifid test](../FAMDIV3_20261106.md) · [Research map](../../data/research-map.json)

- **Plants.** Use eight independent `random.Random` instances with integer seeds 202612030180 through 202612030187 inclusive. For each, sample 27 distinct input triples from the 125 cells of a `5 × 5 × 5` cube in lexicographic order. Draw three independent length-26 rows uniformly with replacement from those 27 triples. Overwrite panel 2 `[0,12)` and panel 3 `[12,24)` with the corresponding coordinates from panel 1. Draws are kept as made. Each panel starts at phase zero, with periods `(3,5,7)` respectively and no padding of the final partial block. For each block, concatenate the three coordinate rows in axis order and regroup the digit stream into triples. Form a shared output chart from the distinct woven triples across the packet in lexicographic order, padded to 83 with a uniform sample of unused triples. Shuffle the resulting 83 cells and take their indices `0..82` as the ciphertext labels. The closure routine receives the labels, label count, declared periods and alignment only. Source and chart are available to the verifier for checking the generator and controls.
- **Stages.** At training, inverse-weave panel 1 and panel 2 by index and add the three component equalities at each of the 12 aligned positions in `[0,12)`. Record closure and collisions across all 83 labels before using panel 3. Then inverse-weave panel 3 and add its 36 coordinate equalities against panel 1 `[12,24)`. Keep the training ties in the combined calculation. Reject at either stage when two distinct output labels have identical ordered triples of equality classes. There is one fixed setting per arm and no search over periods, phases, spans, charts or language. Record occupied labels, equality class counts and colliding label pairs at each stage. A retained case has passed a necessary condition on injectivity. This screen does not decide whether the classes can be assigned five values with 83 distinct triples or whether the decoded source uses at most 27 symbols.
- **Paired negative arms.** Reuse the exact same ciphertext, chart, and position sets in each arm. For the mismatched-copy arm, keep periods fixed and rotate the right-hand offsets within each window by six positions modulo 12. For the same-copy wrong-period arm, keep the correct declared alignment and cyclically reassign periods to `(5,7,3)`. This changes every panel's declared period and preserves the multiset. Verify with the known chart that each false arm has a failed source equality in each window and that both plant windows replay exactly. Neither negative is regenerated or dropped if it unexpectedly fits the known chart.
- **Tiny validation.** Exhaust all `2^9` binary-label and `3^9` ternary-label packets of three length-3 panels with periods `(1,2,3)`. The coordinate cube is binary, and each menu includes every injective chart for its declared label count (`8P2` or `8P3`). Test aligned training span `[0,2)` for panels 1 and 2, then add aligned `[1,3)` for panels 1 and 3. An independent numeric inversion enumerates legal charts. Every forced collision must imply zero legal charts. With two labels, the converse must also hold because one unfused coordinate pair can receive different binary values. Both menus must exercise legal completions and forced collisions. Retained but uncolorable charts in the ternary-label menu, if any, are descriptive.
- **Decision rule.** Qualification passes only with valid controls and numeric replay, 8/8 true plants retained after both stages, and at least 6/8 rejections by the combined stage in **each** negative arm. This is a fixed engineering threshold on eight matched packets. A pass gives a synthetic structural SIGNAL, zero rejections in both validated negative arms gives NOTHING, and partial discrimination or an invalid/incomplete validation gives UNCLEAR. The main menu has 24 paired-arm packet trials and 48 stage evaluations. Use one Python process with a 10-minute wall cap for the run, including tiny validation, and no replacement seeds. No Eye data, chart inference, readable-text trial or owner recovery gate is part of W018.

## What was run

`python3 -B scripts/work/W018/hidden_trifid.py > results/work/W018/closure.json` ran the frozen seed menu and tiny enumeration in 1.927 seconds on Python 3.9.6, from 2026-12-03T08:32:27Z to 2026-12-03T08:32:29Z. It used the system `python3` on PATH. The seed replay matched every field other than elapsed runtime. The receipt includes each 78-symbol ciphertext, known-chart check, equality class count and colliding label pair. [Screen](../../scripts/work/W018/hidden_trifid.py) · [Receipt](../../results/work/W018/closure.json)

`python3 -B scripts/work/W018/replay_closure.py` rebuilt the wire order with forward index maps and checked the equality graph with connected components. It agreed on the class counts and every colliding pair across all 48 stages. The extra count of collisions with three direct ties was a descriptive audit after grading. [Independent graph replay](../../scripts/work/W018/replay_closure.py)

## Results

| Arm | Rejected at training | Rejected after adding the second window |
| --- | ---: | ---: |
| True copies, periods `(3,5,7)` | 0/8 | 0/8 |
| Mismatched copies, periods `(3,5,7)` | 8/8 | 8/8 |
| True copy declarations, wrong periods `(5,7,3)` | 1/8 | 8/8 |

The known chart inverted all 624 true source positions exactly. It gave 10–12 mismatches in each declared false window across both negative arms. The packets used 49–58 of the 83 chart labels. After both windows, mismatched copies forced 4–10 colliding pairs per packet and wrong periods forced 3–30. For example, with seed `202612030181` and wrong periods, panel 3's held-out source positions 12, 13 and 14 along axis 2 tied output labels 8 and 65 component by component. All eight mismatched-copy training rejections had a direct pair. The sole wrong-period training rejection required transitive closure. The Eye inputs were unopened and no readable outputs were generated.

The tiny oracle checked all 40,390 packet stages over the following finite chart menus. It found zero legal charts for every packet with a forced collision. With two labels, this accounted for every rejection by exact enumeration.

| Labels | Packets | Charts per packet | Stage | Legal chart exists | Forced collision | Retained with no legal chart |
| ---: | ---: | ---: | --- | ---: | ---: | ---: |
| 2 | 512 | 56 | Training | 320 | 192 | 0 |
| 2 | 512 | 56 | Combined | 72 | 440 | 0 |
| 3 | 19,683 | 336 | Training | 15,309 | 4,374 | 0 |
| 3 | 19,683 | 336 | Combined | 1,593 | 17,658 | 432 |

## Limits

A forced collision refutes the declared copies and weaving periods under a common injective chart, since every legal chart must respect all three coordinate equalities. Retention leaves finite-coordinate feasibility unresolved. The 432 tiny survivors with no legal chart illustrate that limit for a binary cube. The screen also leaves the 27-cell source-bank constraint and plaintext recovery unresolved.

The controls used one rotation and one period reassignment, each on the same eight ciphertexts. Direct ties explain all combined negative rejections, so power with copy boundaries that lack those ties remains unknown. The qualification carries no owner recovery-gate credit.

## Next

On fresh synthetic packets, choose copy spans and rival settings whose index maps never directly tie all three ordered components of one pair of output positions. Recheck whether repeated labels and transitive closure alone give useful rejection power. Estimated cost 45 minutes.

WORK_SUMMARY id=W018 verdict=SIGNAL readable=no gate=none eye_data=no minutes=6
