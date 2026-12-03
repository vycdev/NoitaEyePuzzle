# W017 — Measure held-out predictions of affine quote moves (Codex worker, GPT-6.2 Sol, 2026-12-03 08:26:56–08:36:08 UTC)

## Result

The supplied Kalevala quotations and 32 training coordinates were enough to predict 138 of 264 held-out glyphs exactly.
All eight affine plants met the threshold of 12 correct predictions with zero errors, and all eight independent-permutation controls failed.
Of the correct predictions, 117 used a letter and source glyph never paired in training and a slope outside ±1.
This qualifies the synthetic test. Eye inputs and the owner's recovery gate stayed outside its scope.

## Test as fixed before running

Frozen at 2026-12-03 08:29:09 UTC before generating trajectories. W017 uses the local English Crawford Kalevala, `data/reference_texts/kalevala_english_pg5186.txt` (SHA-256 `e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017`). Find the standalone `RUNE I.` heading, skip the subtitle `BIRTH OF WAINAMOINEN.`, and take the first eight complete 98-letter windows starting on consecutive nonblank verse lines and ending within Rune I. Uppercase and retain ASCII A–Z. One letter drives one transition, so a packet has an initial glyph and 98 destination glyphs.

For quote index `i = 0,…,7`, Python's `random.Random(17017100+i)` shuffles the list of 83 glyph names, then draws the initial coordinate. The two arms share this chart and start. In the positive arm, `Random(17017200+i)` samples distinct slopes without replacement from 1 through 82 in sorted quote-letter order, then samples an independent uniform offset for each letter. Each transition applies `x → a*x+b mod 83`. In the control arm, `Random(17017300+i)` independently shuffles a fresh list of 83 destination coordinates for every letter in the same order. Both arms use the identical quotation and one fixed permutation per letter, so training and holdout preserve same-letter repeated-source predictions even under the null. Every positive uses at least one slope outside {1,82}; there is no redraw.

Hold out zero-based transition indices divisible by three, giving 65 training and 33 holdout edges per packet. Scan the training edges in trajectory order, source then destination, to select the first 32 distinct glyphs and supply their true chart coordinates. A shortfall fails the packet without replacement. Give the propagator the anchor map and the deduplicated training triples in lexical order, with no transition indices. This prevents reading the destination directly off the next training edge. The propagator takes the first two distinct fully charted sources in a letter's sorted training pairs, solves the two affine equations, checks for a nonzero slope, and propagates estimated coordinates forward and backward to a fixed point. Inconsistent coordinates or a violation of chart injectivity reject the packet. A contradiction in the completed training equations also rejects the packet.

In a separate prediction step, supply only each held-out letter and source glyph. Count a forced edge if the closure supplies the letter map, the source coordinate, and the glyph at the predicted destination coordinate. No guessing or branching fills gaps. Score a forced edge against its exact held-out destination name. Record all uncovered indices and the reason, plus how many forced positions have a (letter, source) absent from training and how many use a slope outside {1,82}. Report their intersection. Those diagnostics leave the pass rule unchanged.

Validate the closure first on the fields of sizes 3 and 5. Use every seven-glyph equality pattern over up to `p` labels and the six-letter quote `AAABBB`, the same holdout index rule, and every prefix of distinct training anchors. Normalize the first anchor coordinate to 0 and the second to 1 if present, and exhaust all remaining injective anchor assignments in that gauge. Independently enumerate all labelled coordinate charts and all nonzero-slope affine maps per letter. Every contradiction must have zero legal completions. Among satisfiable packets, every inferred coordinate, map, and destination must agree across all completions. An uncovered edge may be forced by fuller reasoning. A failed exhaustive audit stops the main run.

Validation amendment recorded at 2026-12-03T08:32:53Z, before any F83 trajectory was generated or scored. The first toy sweep verified 9,056 packets but had only two training equations per letter, so it inferred zero new chart coordinates. Preserve that receipt and repeat the same exhaustive audit, adding the pattern `AAABAA` to exercise propagation with four training A edges. Tally new assignments in each direction and require both at F5. At F3, two fully known pairs already occupy at least two of the three coordinates, and any permutation preserving those two coordinates as a set cannot propagate to the third. The F83 inputs, method, diagnostic definitions and qualification rule are unchanged.

The predeclared menu is one setting at F83, eight matched positive/control pairs, with no further quote, seed, chart size or masking trials. A packet passes with at least 12 forced holdout edges, zero forced errors and consistent training. W017 qualifies if at least 6/8 positives pass and at most 1/8 controls pass. A pass supports crib-conditioned prediction on this synthetic design. A failure leaves this procedure unqualified. An unfinished computation is UNKNOWN. Budget one process and up to 300 seconds each for the exhaustive audit and the main run. This is separate from the owner's recovery gate, since the text is supplied.

Targeted overlap checks in `notes/IDEAS.md` and `data/research-map.json` found the I2145-4 proposal and prior affine coordinate and passage tests, with no record of this quote qualification. [Gather F2145-13](../gather/GATHER_2145.md#information) and the [2145 check](../check/CHECK_2145.md) report 979 failed dihedral alignments, 36 of which also failed wider affine certificates. [Affine coordinates](../AFFINE_COORDINATES.md) uses the same two-point and bidirectional arithmetic on passage correspondences and includes a dense synthetic calibration. Its script couples propagation to an enumerated reference multiplier and an Eye-backed correspondence workflow. W017 applies that arithmetic to sparse quotation-driven training with explicit chart anchors and masked destinations. It leaves all 943 historical candidate alignments closed.

The only packet input is the named Kalevala file. Planning references are W017 in the queue, the specified rules and brief, `data/README.md`, the targeted ledger and map hits, the linked local reports and the existing affine propagation source. Study writes are confined to this note, `scripts/work/W017/` and `results/work/W017/`. Eye input is outside the experiment.

## What was run

The script ran sequentially under Python 3.9.6 with a 300-second limit per command.

```sh
python3 -B scripts/work/W017/affine_quote_moves.py exhaustive
python3 -B scripts/work/W017/affine_quote_moves.py main
```

The initial toy audit took 8.586 seconds. The amended audit took 15.771 seconds and repeated the original pattern before including the supplemental check. The F83 run took 0.048 seconds over 16 packets, with 1,040 training edge occurrences and 528 held-out queries. All 784 positive transitions passed direct field-equation replay. The receipts include the script hash, counts, closure and every held-out destination or uncovered reason. [Initial audit](../../results/work/W017/exhaustive_initial.json) · [Exhaustive audit](../../results/work/W017/exhaustive.json) · [F83 receipt](../../results/work/W017/main.json)

A separate check rebuilt the 16 paths and used slope enumeration and inverse lookup tables to recompute the closures. It reproduced every positive closure, independently found a contradiction for each control, and checked all 528 held-out receipt rows.

## Results

The two toy patterns covered 18,112 packets, of which 4,652 had a legal affine completion. All 3,379 forced labels agreed across every compatible key, and all 7,202 reported contradictions had zero completions. The supplemental F5 pattern verified 60 forward and 30 backward coordinate assignments. The exhaustive oracle also found 3,015 logically forced edges among the 5,925 predictions that propagation left uncovered in satisfiable toy packets, and identified 6,258 infeasible packets that closure did not reject.

| Verse start line | Forced / 33 | Errors | Uncovered | Forced with a novel letter–source pair | Forced with slope outside ±1 | Both |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1242 | 18 | 0 | 15 | 14 | 18 | 14 |
| 1243 | 16 | 0 | 17 | 14 | 16 | 14 |
| 1244 | 18 | 0 | 15 | 14 | 18 | 14 |
| 1245 | 21 | 0 | 12 | 20 | 21 | 20 |
| 1246 | 18 | 0 | 15 | 14 | 18 | 14 |
| 1247 | 12 | 0 | 21 | 11 | 12 | 11 |
| 1248 | 12 | 0 | 21 | 10 | 11 | 9 |
| 1249 | 23 | 0 | 10 | 21 | 23 | 21 |
| **Total** | **138** | **0** | **126** | **118** | **137** | **117** |

Positive closure added 116 chart coordinates, 49 forward and 67 backward. Among the 126 uncovered positives, 78 first lacked a letter map, 27 lacked a source coordinate, and 21 had a destination coordinate without a known glyph. Five controls hit an injectivity collision and three hit a coordinate mismatch. No control reached a valid training closure, leaving all 264 control edges unscored. The one-setting qualification passed at 8/8 positives and 0/8 controls.

I checked the prediction at index 45 in the first window. Training propagated source glyph 37 to coordinate 44 and assigned glyph 66 to coordinate 69. The inferred move for T was `x → 78*x+40 mod 83`. This yields 69 at 44 and predicts the recorded glyph 66, with the T–37 pair absent from training. The quotations were supplied inputs, so readability was outside the prediction test.

## Limits

The eight windows overlap within one English translation. The test supplies the source quotation, the queried glyph and 32 correct coordinates per packet. The controls estimate performance against independent letter permutations, and their training failures leave the false pass rate UNKNOWN for controls deliberately constructed to fit training. The finite toy audit checks inference soundness on its declared patterns. The F83 run provides no evidence about which quotation or coordinate chart, if any, belongs to the Eye Messages. The 943 historical alignments stayed closed.

## Next

- Match all positive training triples with independent nonaffine completions of the letter permutations and measure held-out accuracy on novel letter–source pairs. About 25 minutes.
- Repeat the prediction check on eight disjoint synthetic quotes with 24 supplied coordinates, fixed before generating trajectories. About 30 minutes.

WORK_SUMMARY id=W017 verdict=SIGNAL readable=no gate=none eye_data=no minutes=9
