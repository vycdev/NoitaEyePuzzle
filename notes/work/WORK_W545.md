# W545 — Test a split NOITA tag across paired panel ends (Codex worker, GPT-6, 2026-12-12 12:46:13–12:55:49 UTC)

## Result
Neither reader produced a split NOITA or an eligible interior repeat in any native pair.
The closest direct match required nine changed glyphs. No legal raw difference can spell A because its rank is zero.
That makes half the required positive controls impossible, so the batch verdict is UNCLEAR.
A separately calibrated reader that numbers legal steps from zero also found nothing. Other carrier designs remain open.

## Test as fixed before running

Frozen 2026-12-12 12:47:01 UTC before loading E. GATHER_2147 F2147-30 and CHECK_2147 I2147-5 describe a historical split name and separate repetition. Neither supplies a Noita reader. IDEAS.md Integrated side marathon 3 (October 27) tested a literal seam-crossing motif repeating elsewhere (maximum zero). Here the eight-cell match is interior and the seam is prescribed independently. Targeted searches for split NOITA, seam tags, clipped messages and seam-crossing motifs found no duplicate in the research map or ideas ledger.

Reconcile E JSON rows against triangles and CSV using corpus.py conventions. Drop raw 0, rank the body inventory by numeric value across all nine, retain glyph 66 as clock 0, read clocks 1 onward. Copy W060 ALPHABET unchanged. For each of four E→W pairs and the swapped direction control use either ranks or (current minus preceding rank) mod 83, resetting at clock 0. Match the last k and first 5−k payload characters against NOITA for k=1..4. Independently require equal contiguous eight-character words under that reader anywhere on the two panels, each starting at clock ≥24, ending by length−8 exclusive, touching neither leg of any of the 18 atlas pairs (fixed clock mask on **output** cells). Eight cells of left margin are automatic. E5 supplies ranks only. No transition across a seam.

Count qualifying pairs per reader, collapsing splits. Use the maximum across the two forward readers, requiring a positive count strictly above the reverse maximum, with 32 forward placements and 32 reverse controls. Recompute the maximum for each independent uniform cyclic wire cut packet (retain head and reject doubles anywhere, including at the new head join), and separately for each ordered five-distinct-rank uniform tag with fixed wires and motifs. Use 999 per arm, inclusive plus-one right tails, both must pass Holm .05. Replay by sorted substring groups and split comparison via inverse wire reconstruction. Record exact witnesses and separate component counts. No fitting or language attribution.

Batch rules require 24 positive and 24 matched motif-only packets with 199 surrogates per arm per packet, ≥18 detections and ≤2 false calls. **Feasibility exception identified before E**. NOITA is 13,14,8,19,0. A is always in the right prefix. Every legal difference is nonzero, even immediately after the head. Thus 12 requested difference positives are impossible. Record them as missing and report UNCLEAR under the batch prerequisite, regardless of the deterministic scope. Test all 24 direct positives for coverage (four pairs × four splits cycled by case) and paired negatives. Generate independent legal wires, fixing one shared legal motif and for positives the seam, redrawing edge cells independently for negatives. Use Python Random seeded per arm and zero-based case by SHA256 of W545|arm|case as big-endian integer per batch, natural body order. Record exact draw sequence in code.

### Follow-up 1 — Reader feasibility control
Before E, use NOITB (last rank 1) solely for the 24 positive and 24 negative difference controls under the identical rule. Count the first 12 direct and first 12 proxy cases separately as a balanced diagnostic. This cannot satisfy the original NOITA calibration. Verify across 83 predecessor ranks and 83 possible increments that zero alone causes a double.

### Follow-up 2 — Exact cut support and framing sensitivity

Fixed 2026-12-12 12:49:08 UTC after the primary miss. For each native pair enumerate the Cartesian product of both legal cyclic cut sets. Count motif alone, forward and reverse NOITA alone and their intersections by reader, and compute the exact packet probability of any motif by independence across pairs. Independently generate the sets by testing the removed edge and head join. For fixed cuts at the actual origin enumerate the support of the tag null implicitly by distinct seam words (each distinct-rank word has mass 1/(83 falling 5)). Reproduce every original null count by cut-index lookup and word lookup. These are checks on the two existing nulls, no new significance tests.

Separately test sufficiency of changing the pairing or loosening the mask. Enumerate 72 ordered distinct pairs including E5, four splits and two readers at the published origin. For each unordered pair and reader count eligible equal 8-grams and longest common contiguous runs (capped only by the panels) by diagonal comparison and independent substring lookup. Use (a) original restrictions, (b) remove A only, (c) eight-cell margins alone, (d) whole payload. A match with NOITA and a repeat in the same pair/reader gives descriptive compatibility only. In relaxed frames require disjoint seam and motif for joint credit. Record every seam even if no motif. No score selection or additional SIGNAL claim. If no tag, no mask change alone can rescue it.

### Follow-up 3 — Source of rotated repeats and minimum corruption

Fixed 2026-12-12 12:50:17 UTC after the cut and frame tables. Trace every motif in the legal native cut products back to source clocks, including circular wrap and the extra predecessor for differences. Count how many hit excluded opening or atlas cells, and how many survive if those source cells are also excluded. Independently enumerate circular equal substrings first and recover allowed offsets by modular arithmetic. A surviving motif establishes extra support only, not a tag.

For the literal direct model at actual cuts, compute the minimum number of payload rank substitutions required for joint compatibility for each native pair, direction and split, keeping the head and no doubles, retaining the original mask coordinates. Lower-bound by seam Hamming distance plus aligned motif mismatches, whose supports are disjoint. Verify attainability by constructing legal witnesses. If flank constraints prevent attainment, solve the two strings together by dynamic programming (an unchanged exterior may also need repair). Independently recompute the lower bound per placement and verify final wire legality and cost. No fit or substituted reading as evidence. Differences stay impossible for any number of legal changes. This tests single transcription errors and near matches deterministically, without new p-values.

### Follow-up 4 — Legal difference convention and independent clipping

Fixed 2026-12-12 12:51:37 UTC. A natural way to make A expressible is to number legal steps 1 through 82 from zero, i.e. read ((current−previous) mod 83)−1. Use direct and this alternative for a **separate** NOITA calibration. Motifs do not change under this injective relabelling. Do not replace the primary result. Use 24 fresh packets balanced 12 each (case modulo two, pair and split balanced), 24 motif-only negatives with unrelated ends, plus 24 seam-only negatives and 24 crossed-reader negatives. In the crossed case the seam is in one reader and the motif in the other, with a nonzero offset between motif wires for a difference repeat and unequal predecessor ranks for a direct repeat. Check actual component presence. Require ≥18 positives and ≤2 calls per negative set, 199 independent cuts and tags each, same max rule and reverse veto. Use fresh SHA seeds per case, same lengths and fixed atlas. Repeat on actual wires with 999 per arm. Count all four primary and alternative p-values together by Holm .05 for any claim (including in this separate calibration use .0125 and .05/3 for the two smallest as if the other two were 1). The primary miss is unchanged.

As a necessary condition for a clipped tag, allow arbitrary suffix removal on the left and arbitrary prefix removal on the right, with a fresh 66 on the right, preserving no doubles, even dropping all minimum length, margin and motif requirements except retaining the tag pieces. Enumerate 72 ordered pairs × 4 splits × 3 readers (including raw differences), index all endpoint combinations and independently verify by matching inverse-encoded fragments. If no tag, no such linear trim can restore the joint prediction. Otherwise report only component compatibility. Separately record the same bound if differences are taken before trimming (predecessor retained). This is a deterministic check, no new statistical claim.

### Follow-up 5 — Independent end-to-end verification

Fixed 2026-12-12 12:53:31 UTC. Rebuild E from CSV only, derive admissible starts by interval deletion, encode words as exact base-83 integers, and evaluate all saved primary and alternative calls (including synthetic cases) with separately implemented score, rotations and tag draws using the same seeds. Use the original synthetic generators only to supply packets. Reconstruct the 32 edited-wire certificates and verify the lower bounds without the path solver. Require agreement or mark the affected result unresolved.

## What was run

From repository root, run `python3 -B scripts/work/W545/<name>.py` in the order below with Python 3.9.6, standard library only. Inputs were the two derived E files, corpus.py triangle routine, W060 alphabet and lengths, and `results/eye_passage_context_atlas_20261029/ATLAS.json`. All receipts are in `results/work/W545/`.

| Script | Receipt | Seconds |
|---|---|---:|
| screen | controls.json, screen.json | 18.89 controls + 0.89 actual |
| support | support.json | 2.91 |
| distance | distance.json | 0.71 |
| alternative | alternative.json | 21.68 |
| verify | assertions on all receipts | 53.09 |

The batch-specific SHA rule takes precedence over the queue's general numeric seed. Primary draws use plant0/plant1, locations then motif then background in panel order. The unrelated edges are drawn first and the positive tag overwrites them, repairing any colliding direct flank. Alternative arms use alternative-{both,motif,seam,cross}, motif locations then values then legal backgrounds and local rewrites. Null streams append -cuts and -tags to eye, pos0/neg0, pos1/neg1, alternative-eye or the alternative arm. Cuts draw one index per participating panel in natural order from legal offsets in ascending order. Tags sample without replacement within each draw. All actual case numbers are zero. The initial synthetic builder needed a list-to-bytes conversion before its first packet, before Eye access.

## Results

All 1,036 raw trigrams reconciled, including partial row pairs. The nine bodies have 1,027 cells after dropping raw 0. The value 66 also ranks 66. The 363 atlas cells are the union across panels. There are 27, 1, 8, 62, 62, 84, 25 and 2 legal starts on the eight participating panels, or 5,781 aligned window comparisons per reader. All 64 seam strings are in screen.json. Both components separately failed everywhere. In particular every right payload begins with F directly or W under differences, whereas the required first right character is O, I, T or A. There was no selected text.

| Pair | Eligible window pairs | Longest direct / difference | Legal cut pairs | Cut pairs with motif direct / difference | Minimum direct changes forward / reverse |
|---|---:|---:|---:|---:|---:|
| E1 W1 | 27 | 1 / 1 | 9,600 | 588 / 535 | 11 / 12 |
| E2 W2 | 496 | 1 / 2 | 11,187 | 0 / 0 | 11 / 11 |
| E3 W3 | 5,208 | 2 / 1 | 16,214 | 0 / 0 | 9 / 10 |
| E4 W4 | 50 | 1 / 1 | 13,224 | 336 / 310 | 11 / 12 |

The forward and reverse maxima were both zero. All 999 cuts and all 999 random tags tied the primary statistic, so both inclusive p-values equal 1. No tie permits a direction claim. The null scores are degenerate for this input. The deterministic component checks carry the finding.

**Follow-up 1.** All 6,889 predecessor and increment combinations confirmed the zero obstruction. The direct NOITA and difference NOITB diagnostics each gave 24/24 calls and 0/24 false calls, including 12/12 and 0/12 in each first half. Positive cut p-values were .005 or .010 and positive tag p-values .005. No lawful raw difference NOITA positive exists.

**Follow-up 2.** Across all 50,225 native pair cut combinations, neither direction ever spelled NOITA. At the actual origin 29 forward and 31 reverse distinct-rank seam words are possible out of 3,484,127,520 tags, with zero joint words. No reassignment among the nine panels supplied a seam in 576 ordered trials. The table counts matching window-position pairs, including overlaps, followed by maximum contiguous length.

| Frame | Four native direct | Four native difference | All 36 direct | All 36 difference |
|---|---:|---:|---:|---:|
| Original | 0 / 2 | 0 / 2 | 0 / 3 | 0 / 2 |
| Remove atlas | 6 / 13 | 5 / 12 | 6 / 13 | 5 / 12 |
| Margins only | 18 / 15 | 17 / 15 | 42 / 15 | 41 / 15 |
| Entire payload | 34 / 23 | 33 / 23 | 93 / 23 | 92 / 23 |

All post-opening matches with the atlas removed were in E1/W1. Under the original mask, even an arbitrary common one-to-one remapping of either reader's outputs preserves the absence of an eight-character match.

**Follow-up 3.** A motif occurred in 89/999 cut packets. Its exact probability was 37,513/440,800 (8.51%). Each difference hit was also a direct hit at the packet-pair level. Counting each placement separately, 1,032 direct and 955 difference matches touched the source opening and 156 direct and 130 difference matches touched A. None crossed the circular join or survived masking the source too. Thus the cut null sometimes exposes known material.

For 46,248 direct placements across directions and splits the minimum joint cost was nine substitutions, attained at E3→W3 with four characters left and motif starts 27 and 99 (four seam mismatches plus five motif mismatches). The first lower-bound check found that E1→W1 with k=3 also forces a collision immediately before N. The additional mandatory flank edit raises that cost from 12 to 13. The seam, immediate flank and two motif intervals are disjoint. A common eight-step path minimizing changed cells subject to unequal neighbors, plus local flank repair, attained the refined bound in every one of the 32 cases. The certificates describe hypothetical changes at fixed ranks only.

**Follow-up 4.** Numbering nonzero steps from zero gave 24/24 detections, 0/24 motif-only, 0/24 seam-only and 0/24 crossed-reader calls. Both components were present in every crossed packet. The alternative Eye screen had no tag, motif or joint success, again both p-values 1. With arbitrary linear clipping, 10,597,824 legal reset combinations and 10,747,584 retained-predecessor combinations gave zero tags across three readers. These are counts of settings with overlap. Direct and shifted differences lack even the left NO bigram, and for k=1 both lack the right OITA. The raw difference obstruction persists throughout.

**Follow-up 5.** The CSV-only replay reproduced both directional counts, both null histograms, tails and decisions for 192 synthetic packets and two actual screens (76,416 synthetic and 3,996 actual surrogate evaluations). It also verified all 32 lower bounds and edited witnesses. Sorted grouping and inverse fragment checks agreed with the main scanner.

## Limits

UNCLEAR follows the queue's missing-control rule. The literal direct test is negative and the raw difference tag is algebraically impossible. The proxy tag and shifted reader cannot supply the missing primary calibration. These are structural checks on published data with a fixed alphabet and atlas. They do not address non-injective readers, state-dependent transformations, other languages or general repeated-carrier hypotheses. No fitted key, recovery gate, or plaintext claim.

## Next

No further run proposed. The exact support checks exhaust the specified readers and both directions, including arbitrary legal native rotations. Even unrestricted linear clipping and panel reassignment fail the tag alone. Further random draws cannot change those bounds. A different carrier or reading rule would need an independent cue beyond W545, so work ended early.

WORK_SUMMARY id=W545 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=10
