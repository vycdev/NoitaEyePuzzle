# W406 — Identify the printed Korean ASCII panel and audit its pupil counts (Codex worker, GPT-6.2 Sol, 2026-12-05 09:07:38–09:22:05 UTC)

## Result

The 97-byte Korean quotation matches none of the 18 canonical ASCII+32 renderings literally.
In raw E1, the first 61 bytes agree. Deleting a backslash and the digit `5` immediately after `AQI` reproduces the entire quotation.
Independent JSON and CSV recounts reproduce all five direction totals and all five raw East panel sizes.
Three six-pupil compaction patterns and a text escape followed by control-byte removal produce the same quoted bytes. The origin of the omission remains unknown.
The joint literal prediction failed and the census passed. Plaintext remains unknown.

## Test as fixed before running

Protocol recorded at 2026-12-05T09:08:43Z before opening either derived input.

- Use only F2248-3 and F2248-14 in `notes/gather/GATHER_2248.md`, their checks in `notes/check/CHECK_2248.md`, and `data/derived/messages.json` and `data/derived/trigrams.csv`. `notes/IDEAS.md` I2248-1 explicitly anticipates E1 with two missing characters after `AQI`, and I2248-7 anticipates reproduction of the census. Both are marked unrun. Targeted searches of the idea ledger and research map found the prior ASCII convention, numbering and size checks, with no recorded execution of this combined test. The gap hypothesis is prior information.
- Secure the quotation twice from F2248-3. One transcription is from visual reading into a byte literal and one is extracted from the source bytes by surrounding prose markers. Require both to agree exactly, including embedded double quote, spaces, backtick and punctuation. Record a byte digest and literal representation. Take the census as centre/up/right/down/left = 0/1/2/3/4 and the five East panels in ordinal order. Cross-check the vector against the Korean clause in F2248-14.
- Compare all 18 ASCII+32 carriers in natural order E1,W1,E2,W2,E3,W3,E4,W4,E5, with a raw and a body rendering for each. Raw includes the leading frame trigram at raw index 0. Body removes that trigram and its three physical pupils, keeping the shared 66 at raw index 1. Use the documented row pairing and clockwise digit order in `scripts/corpus.py` to reconstruct the values from JSON rows. Use CSV integer values as an independent replay of the carrier bytes. Require exactly one literal byte-for-byte match for an identification.
- Count orientations by physical glyph enumeration from JSON and by inverse base-5 of each CSV integer, with separate raw/frame/body vectors for all panels and the five-East aggregate. Require exact agreement between routes and with all five reported raw totals and raw per-panel sizes. Check the report against the body totals as a scope control. The joint prediction passes only with both the unique literal match and the exact census.
- Use 13 deterministic perturbations, each across the same 18 carriers. Add 31 instead of 32. Change the first E1 pupil at row 1, column 1 to its direction plus one modulo 5. Transpose physical rows 3 and 4 of E1, in one-based row coordinates, within the second pair. Swap each of the ten unordered direction pairs globally, once each. Compare both exact quote matches and changes from each unperturbed canonical carrier. For each perturbation check changes in the reported East vectors at raw, frame and body scope, plus how many individual East vectors change. If a geometric mutation cannot be parsed, count it as a geometry rejection and keep the original setting. These controls distinguish the detection limits of sequence comparison and histogram equality. There is no random significance test or frequency-model inference.
- If exact quote equality fails, retain that outcome. For each of the same 18 carriers report its first left-aligned discrepancy, with an explicit end of string where necessary, and the longest exact contiguous ungapped span over all pairs of starting offsets. Report all ties in the receipt. Test every deletion position from the longer string when lengths differ by exactly one, equivalently one insertion in the shorter string, and report any full matches. A partial match is a diagnostic only.
- The physical audit uses existing read-only helpers from `scripts/corpus.py`. Its command-line normalization touches raw files and rewrites derived files, so only its triangle routine will be called. An additional replay will independently implement the conclusion-bearing comparisons. Document any later diagnostics as fixed follow-ups before running them.

Preflight at 2026-12-05T09:10:34Z stopped at the frame assertion, before rendering or comparing any panel to the quotation or tallying the census. The original protocol mistakenly called the leading trigram 66. Both derived inputs put 66 one trigram later. The index-0 scope cut, the menu and the success rule are unchanged.

### Follow-up 1 — Exact two-deletion witness and a tail-order control

Fixed at 2026-12-05T09:11:54Z, after the frozen comparison reported zero matches and a 61-byte E1 raw prefix. The prior ledger specifically predicts two omissions immediately after `AQI`. Test deletion of every pair of positions from the longer string against the shorter where lengths differ by exactly two, for all 18 canonical carriers and 234 perturbation carriers. Count all witnesses, retain byte values and offsets, and map each canonical carrier deletion back to its physical pupil coordinates. Independent replay uses a subsequence recurrence that counts all alignments and enumerates the corresponding paths. The predicted omission pattern is supported only if a unique canonical carrier and unique deletion pair replay the full quote, with both consecutive deletions immediately after the stated anchor. This remains a near-match diagnostic. Check whether each perturbation keeps or destroys the exact diagnostic relation.

Use a stronger order control conditioned on the observed E1 raw prefix. Keep its first 61 bytes, lengths, trigram multiset and all tail byte frequencies fixed. Enumerate every unequal-byte transposition at distinct positions at or after offset 61 of E1 raw, counting distinct transpositions and whether the entire quote is still a two-deletion subsequence. Treat these as deterministic sensitivity cases. Also plant exact single insertions and deletions at beginning, interior and end, including repeated-byte ties, to validate the one-edit witness enumerator on pairs where the observed test has no hit.

### Follow-up 2 — Census uniqueness under alternative panel, frame and label choices

Fixed at 2026-12-05T09:11:54Z, after the reported aggregate matched. Check all 126 unordered selections of five of the nine panels. For each panel independently, include both first trigrams, remove index 0 only, remove the shared index 1 only, or remove both. Test the reported aggregate under all 120 global direction numberings, equivalent to testing whether the two sorted five-entry vectors are equal and recovering every equality mapping. This is a fixed menu of 129,024 panel/scope configurations and 15,482,880 conceptual panel/scope/numbering settings. Count matches for the direction total vector alone, for the reported five sizes alone as a multiset, and for both jointly, without using the published East labels as a filter. Independently enumerate total-compatible menus and compare against explicit inverse-digit sums. Only a sole exact aggregate witness with all raw East panels and the declared numbering certifies uniqueness in this finite menu. Per-panel sizes are a separate corroborating condition. No generators or sampled p-values enter the claim.

### Follow-up 3 — Test physical row loss as an explanation for the gap

Fixed at 2026-12-05T09:15:46Z, after the two-deletion witness located both omitted trigrams in the same row pair. For E1 raw, enumerate patches formed by removing three consecutive pupils from each row of one pair, with independent upper and lower start columns. Report both the full menu and the subset covering six consecutive staggered half-columns. E1 raw is the only canonical carrier with the length required for this six-pupil loss to leave a 97-byte quote. Compare two physical loss rules. For compacted rows, close both gaps and re-read that row pair using the orthodox triangulation. For fixed coordinates, accept only patches that remove whole triangles and then retain the survivors in their original reading order. Count exact whole-quote matches and list all coordinates and rules that work. Agreement demonstrates a compatible local loss operation. It leaves the stage and cause of the omission unknown.

Independently replay every compacted patch with the row-pair packer, and every fixed-coordinate patch with a reverse coordinate-to-trigram map and the CSV wire. Use two small controls fixed before the loss audit. In two six-pupil rows `012340` and `432104`, removing columns 0–2 from both rows must leave the same full reading under both rules. Removing columns 1–3 from both rows must cut a triangle under the fixed rule while remaining readable as two ordinary trigrams after compaction. Report example output labels to distinguish physical readability from language.

### Follow-up 4 — Determine what six-pupil compaction can localize

Fixed at 2026-12-05T09:17:26Z, after finding two matching contiguous-per-row cuts. Allow arbitrary removal of six pupils across the original E1 rows, preserving pupil order within each row and leaving row pair order unchanged. Compaction may remove two trigrams from any one pair or one each from any two pairs. Enumerate all ten allocations. For each, split the quote into the resulting trigram counts by pair, invert the orthodox packing into target row strings, and enumerate all exact subsequence deletion paths by row. Compare those paths with separate brute-force coordinate combinations. An allocation has a physical witness only when every row can be obtained from the corresponding original row by deletion and the proposed rows pack to the full quote. Report exact witness counts, the intersection and union of deleted coordinates, and whether the counted loss vector is fixed. Cross-check that vector by direct subtraction of the quote's inverse-base-5 direction totals from raw E1's physical count. Repack every complete witness if there are at most 4,096, otherwise report the factorized count and repack one representative per surviving allocation. Use the two earlier synthetic controls as a positive row-packing check and replay all ten candidate segmentations. This test remains conditional on pure deletion and compaction with unchanged row-pair boundaries.

### Follow-up 5 — Check whether a text transport can reproduce the gap

Fixed at 2026-12-05T09:20:23Z, after the two-deletion receipt showed that the omitted bytes form a backslash followed by an octal digit. On all 252 canonical and perturbed carriers, compare identity, deletion of C0 and DEL bytes, a single pass interpreting escaped backslashes and one-to-three-digit octal escapes in byte range 0–255, and the same escape interpretation followed by control-byte deletion. The other byte values are kept. Compare complete outputs to the quotation and record the changed byte segment and any exact output. Replay independently with a byte scanner and regular-expression substitution. Plant controls for a genuine octal control escape, a printable octal escape, an escaped backslash, an invalid octal digit and a trailing digit beyond the three-digit cap. A full replay establishes only a concrete text-layer alternative to physical omission. This follow-up was proposed after seeing the lost bytes and cannot identify the original convention.

## What was run

These commands used Python 3.9.6, one process at a time. The primary audit, independent replay and physical-loss audit took about 0.18, 4.71 and 5.15 seconds of elapsed script time, respectively.

```sh
python3 -B scripts/work/W406/audit.py
python3 -B scripts/work/W406/follow_up.py
python3 -B scripts/work/W406/pupil_loss.py
```

The independent implementation reconstructed 1,036 trigrams and 3,108 pupils and checked the bytes of all 18 canonical and 234 perturbed carriers. It rebuilt geometry from the JSON digit streams, using explicit row tiles, and compared the resulting values with CSV. Exact spans used a dictionary of byte windows as a check on the primary dynamic program. The independent census replay used explicit permutation lookup and enumerated the 2,226 scope configurations compatible with the total of 1,761 pupils. The two edit routines agreed on 340 synthetic one-edit comparisons, including 128 positive cases and 48 with tied witnesses, and 84 synthetic two-edit comparisons.

The primary receipt contains the full quotation, hex transcription, pinned derived-input hashes and all comparison details. The quote SHA-256 is `873701617262c93b18a218a9f5808c086698db1bd298dcb713d17846c5cabc8e`. Both byte routes used the same archived F2248-3 line. [Primary receipt](../../results/work/W406/audit.json), [comparison replay](../../results/work/W406/follow_up.json), [physical loss replay](../../results/work/W406/pupil_loss.json).

## Results

### Quotation

The quote and raw E1 agree on zero-based offsets 0–60. At offset 61, the quote has `:` and raw E1 has a backslash. The longest exact ungapped span is 61 bytes, at quote offset 0 and E1 raw offset 0. For E1 body, the maximum is 60 bytes at quote offset 1 and body offset 0. All body renderings start with `b`, so their first left-aligned discrepancy is offset 0 against the quote's `R`. The table gives the raw discrepancy and both maximum spans.

| Panel | Raw bytes | First raw discrepancy (offset, raw byte) | Raw span | Body span |
|---|---:|---|---:|---:|
| E1 | 99 | 61, backslash | 61 | 60 |
| W1 | 103 | 0, `p` | 24 | 24 |
| E2 | 118 | 0, `D` | 24 | 24 |
| W2 | 102 | 0, `l` | 2 | 2 |
| E3 | 137 | 0, `_` | 2 | 2 |
| W3 | 124 | 0, `B` | 2 | 2 |
| E4 | 119 | 0, `;` | 2 | 2 |
| W4 | 120 | 0, `m` | 2 | 2 |
| E5 | 114 | 0, `A` | 2 | 2 |

E1 body was the only one-edit length candidate. All 98 deletion positions failed. In the follow-up, one of the 252 carriers had exactly one two-deletion witness. It was unperturbed E1 raw, with deletions at offsets 61 and 62, byte values `0x5C` and `0x35` (trigram integers 60 and 21). The 36 bytes after the gap agree through the end. The receipt gives the exact deletion coordinates and full byte replay. I read the 97-byte quotation and the E1 representation as ciphertext renderings. There was no readable plaintext.

The conditional tail control yielded 3 passing transpositions of 698 unequal-byte swaps. Each of the three swaps involved two of offsets 61, 62 and 63, where the omitted bytes can move without changing the retained order. This shows some local ambiguity even when the 61-byte prefix and the trigram multiset are held fixed.

### Census and perturbations

Vectors below use centre, up, right, down, left. Each entry agreed between enumeration of JSON pupils and inversion of the CSV values.

| Panel | Raw pupils | Raw vector | Frame vector | Body vector |
|---|---:|---|---|---|
| E1 | 297 | 70, 76, 55, 50, 46 | 2, 0, 1, 0, 0 | 68, 76, 54, 50, 46 |
| E2 | 354 | 93, 83, 78, 53, 47 | 0, 2, 1, 0, 0 | 93, 81, 77, 53, 47 |
| E3 | 411 | 111, 89, 96, 65, 50 | 0, 0, 2, 1, 0 | 111, 89, 94, 64, 50 |
| E4 | 357 | 93, 72, 81, 69, 42 | 1, 1, 1, 0, 0 | 92, 71, 80, 69, 42 |
| E5 | 342 | 84, 93, 74, 44, 47 | 0, 2, 0, 1, 0 | 84, 91, 74, 43, 47 |
| **Total** | **1,761** | **451, 413, 384, 281, 232** | **3, 5, 5, 2, 0** | **448, 408, 379, 279, 232** |

| Perturbation | Canonical carriers changed per setting | Five-East raw census | Frame or body census |
|---|---:|---|---|
| Add 31 | 18 of 18 | Unchanged | Both unchanged |
| Change first E1 pupil | 1 of 18 | Changes in E1 | Frame changes in E1 and body is unchanged |
| Swap E1 rows 3 and 4 | 2 of 18 | Unchanged | Both unchanged |
| Each global direction swap | 18 of 18 | Changes in all five East panels | Body changes in all five. Aggregate frame changes for 9 of 10 swaps. |

In the up–right swap, the aggregate frame vector stays fixed because both counts are 5, although four individual East frame vectors change. The row swap preserves the pupil histogram even as it changes the carrier order. None of the 234 perturbed carriers gives a literal match or an exact two-deletion witness. Their offset bytes were compared directly, including values above ASCII 127 in some structural decoys.

Across 129,024 five-panel scope configurations and 120 direction numberings, only E1–E5 with both leading trigrams retained and the declared direction order reproduces the exact vector. The five sizes alone fit eight configurations before applying direction numbering. The joint fit is unique in the tested menu.

### Physical loss

Among 4,977 patches with three consecutive missing pupils per row, 95 remove whole triangles at fixed coordinates. One such patch reproduces the entire quotation. Its zero-based row-pair index is 2, and the removed coordinates are row 4, columns 14–16 and row 5, columns 13–15. These span the six consecutive staggered half-columns 27–32. Closing both gaps before reading also reproduces the full quote. One other compacted patch, with the same upper start and lower start 12, passes too. It falls outside the 277 patches with consecutive staggered half-columns. The controls gave labels `96,100` under both rules for a whole-tile removal, and `24,100` after compaction for the cut that crosses a tile.

Allowing arbitrary six-pupil deletion with row compaction leaves one of the ten row-pair allocations and three complete masks. Both lost trigrams are allocated to pair 2. All masks remove row 4 columns 14–16 and row 5 columns 13–14. The last removal can be row 5 column 11, 12 or 15. All three masks were repacked to the full quote by both implementations. The lost-pupil vector is `2,1,2,0,1` for every mask and agrees with direct histogram subtraction.

### Text transport

One of the 1,008 comparisons reproduces the full quote. On canonical E1 raw, the octal escape maps the byte pair `5c35` at offset 61 to control byte `05`. Removing C0 and DEL bytes then removes only that byte. The regular-expression and independent scanner routes agree across the whole menu and on six synthetic controls. This gives an explicit text transport that yields the observed gap.

## Limits

The literal result covers only the specified nine-panel, two-scope ASCII+32 menu. The two-deletion result supports an E1 correspondence under a bounded change and retains the failed exact-match outcome. The exact count concerns the archived derived carrier in the stated scope. Different transcriptions or source lineage, including whether the two Korean reports drew on independent material, remain unknown. Multiple physical loss masks fit, and the data cannot determine whether any loss occurred during image reading or during text transmission.

The deterministic controls establish sensitivity to specified changes. They give no p-value or test of uniform pupil generation. The original source image and original post bytes were outside this item. After the independent replay and finite gap, scope, physical-loss and text-transport menus, the remaining provenance question requires those additional inputs, so work ended early. The verdict is UNCLEAR because the census and the proposed literal correspondence have different outcomes.

## Next

- Compare an earliest archived copy of the Korean post's raw text and panel image with the note's quote and the E1 witnesses. Allow 30–45 minutes if both artifacts can be accessed without login.

WORK_SUMMARY id=W406 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=14
