# W085 — Published vector projection and nibble framing (Codex worker, GPT-6.2 Sol, 2026-12-03 11:50:19–12:04:19 UTC)

## Result

The pinned readout emits 25 values of 16 across eight panels. Its grouping omits four complete triangles, or 12 physical eyes.
Two independent replays agree, and the nine direction files bundled with the vectorizer match the archive cell for cell.
The unflipped canonical domain has 15 distinct projected codes. A separate, orientation-aware byte format preserves all projected codes after restoring the four tails.
The original hex display is ambiguous even at known row lengths, and the vector sum itself maps different physical panels to the same projection.
All 36 reconstructed decimal renderings contained only short mixed character fragments. The underlying cipher remains open.

## Test as fixed before running
Frozen at 2026-12-03T11:52:34Z.

Use the physical rows, glyph coordinates and trigrams in `data/derived/messages.json`, with `data/derived/trigrams.csv` as a token cross-check. Read panels in E1,W1,E2,W2,E3,W3,E4,W4,E5 order, with zero-based row, column and trigram indices. Use only the author’s linked method and the exact code pinned by the checker. The pin is commit `46fa0df1bb5dca47eac9e5781c576eeea6380f7d`, `eyeVectorizer.py` SHA-256 `c3749c8497060c9a685ae3de1c976befcfb29be0015adc3d8a12a765b4151f81`. Read the downloaded code as text. Use `scripts/corpus.py` for its read-only loader/name/geometry helpers. Its CLI writes canonical outputs, so use the helpers with bytecode writes disabled.

The primary menu is one rule: the pinned unflipped combined view, in its paired-row order. Center/up/right/down/left map to zero/north/east/south/west. In each even/odd physical row pair, the published loop emits both triangles of each three-column block where `3k+2` exists in the upper row. Use its exact downward digit order for the source trace. Average the three vectors, normalize except at zero and round each component to two decimal places. Look up the pinned code. For each panel, report all code-16 locations and every omitted physical eye and its canonical triangle. Cross-check all consumed coordinates, orientations and retained codes against a second route through the archived glyph geometry and `corpus.triangles`, computing integer ray directions independently of the source’s floating-point table. Confirm the whole physical census through the stored trigrams, rendered stream and separate CSV.

Before opening the panels, exhaust all 125 abstract ordered triples in both arithmetic implementations. Require the three permutations of two ups and one left to emit 16 and the known zero and cardinal controls to agree. Check a six-eye closed paired block, a five-column upper/four-column lower row pair containing a legal final upward triangle, a complete odd-width three-column pair, and an odd projected-code list. The parser control `[4,1]` must distinguish the pinned decimal 41 from hexadecimal 65. Confirm that a three-code list gives one paired value and leaves a tail. Any replay disagreement or failed control makes the affected finding UNKNOWN until corrected with all settings preserved.

A verified retained code outside 0–15 falsifies literal four-bit coding of those retained numeric codes. A verified physical cell left outside any emitted group falsifies complete physical framing by the pinned loop alone. Report the first witness for each in natural panel and source traversal order and retain all witnesses. If the range or coverage conditions pass, report only the condition that passed. These are exact checks of one deterministic rule, with finite synthetic controls and no inference about the frequency of a pattern.

Earlier work confirmed the source chart and decimal parser by inspection. Repository searches for `I2159-2`, `F2159-13`, `dshebib`, `vectoriz`, `nibble` and nearby terms found the gathered proposal and unrelated equality-bit, binary-group and nibble-state tests. The new check is the cell-by-cell replay against the archived nine panels. [Gathered fact and idea](../gather/GATHER_2159.md#information) · [Checker](../check/CHECK_2159.md#ideas) · [Author's method](https://docs.google.com/document/d/e/2PACX-1vQGlulwLMO4xRPyRx5aZY0mbhlPh2NaeJYUSn3WAlRJNDB2VRsrTP3VjojQiI1l6LnubOpT_ZeheEEQ/pub) · [Pinned code](https://github.com/dshebib/noita-eyes-vectorized/blob/46fa0df1bb5dca47eac9e5781c576eeea6380f7d/eyeVectorizer.py)

### Follow-up 1 — Published views and bundled rows
Frozen at 2026-12-03T11:55:29Z, after the primary result.

Compare the nine named direction-only input files from the same commit, in the same natural panel order, with the archived physical rows. Check exact row equality and record any first differing coordinate and input hash. If rows differ, compute the same view metrics on the bundled rows wherever the respective geometries are valid. Source output snapshots and linked output sheets are outside the inputs.

Use five fixed views: combined unflipped, pinned flip-up, prose flip-down, up-only and down-only. For each, compare the pinned whole-block grouping with baseline geometry that restores every complete tail triangle, for ten settings. Emit per-panel support, literal code-16 counts, physical coverage and projected-code tails discarded by row-local pairing. For orientation-only views, judge grouping coverage against that orientation and retain the full-panel coverage separately. Verify all numeric outputs through the floating-point source route and signed integer ray route. A view answers the literal capacity objection only if every retained code fits 0–15. It answers the grouping objection only if its declared physical input is accounted for. It answers the unpadded byte-pair objection only if every projected row has even length. Negation twice and code 16 opposite code 8 are controls. The source's four decimal renderings are direct output diagnostics. Review the reconstructed text in full for any sustained Finnish or English.

### Follow-up 2 — Is the problem the printed format or the projection?
Frozen at 2026-12-03T11:55:29Z, after the primary result.

For the same five views and both groupings, enumerate the actual support size and compare it with the support of independently generated abstract triples. A fixed, one-to-one relabeling into four bits is possible exactly when the selected support has at most 16 codes. When feasible, keep codes already in range, move out-of-range values into increasing unused nibble slots, then pack two per byte, storing the row code counts and padding an odd final code with one zero nibble. Require exact reversal to the complete projected code sequences, with independent bit assembly and byte/hex assembly. Where support exceeds 16, report the cardinality certificate. The data-dependent relabeling is a storage feasibility witness on the observed support.

For the bare view, also test the stronger counter-hypothesis that an entire adjacent code pair can fit in one byte under a fixed pair dictionary even if the single-code support exceeds 16. Use actual row-local aligned pairs before and after restoring proper geometry; compare with the unrestricted abstract Cartesian product. A sorted-pair rank and independent unrank must round-trip every aligned pair when support is at most 256. Track the leftover code of every odd row separately. This establishes finite pair feasibility only.

Audit the pinned text formats directly. For the four implemented views, count display rows where unpadded hexadecimal code strings have multiple parses even with the original code count, and rows where character reversal differs from code reversal. Check a length-and-index dynamic program against independent counting of disjoint `10` tokens. Use the same-length collision `[16,1,0,2]` versus `[1,0,16,2]` and the reversal control `[16,2]`. Enumerate all 289 abstract ordered pairs for the decimal helper and verify any numeric collision by independent positional arithmetic, recording loss at the printable filter separately.

Finally test whether the ray projection itself preserves raw orientations if framing is repaired. In natural panel order, find the first pair of distinct canonical labels at or after index 25 with equal joint orientation and projected code whose swap preserves the panel label histogram and no adjacent repeats. If one exists, replay both panels through all five views with restored grouping and require equality of the entire projected sequence, unchanged row geometry, and different physical digits. This is a constructive non-injectivity witness under those stated constraints. If none exists, report the finite search only. Independently validate the possible contiguous physical row widths up to 40 cells by the canonical geometry, and demonstrate with two synthetic legal tails that merely knowing the physical widths cannot undo a dropped triangle.

### Follow-up 3 — Capacity under the canonical 83-label range
Frozen at 2026-12-03T11:59:51Z, after the view and format results.

The combined view has 15 observed codes despite emitting the literal 16. Test a specific explanation using the candidate canonical domain of base-five values 0–82 inclusive. Verify exact equality with the archived support before applying the explanation to the corpus. Enumerate the domain using base-five division and independently by filtering ordered triples. Explain any missing ray using its entire preimage among the 125 triples. For combined, flip-up and flip-down, derive each orientation's code set from the hypothetical domain alone, without using observed code counts.

If both orientation-specific sets fit in 15 slots, assign ascending ranks separately to up and down codes, reserve down rank 15 as an absent down triangle, and pack one byte per up/down block. Keep row-pair boundaries. Compare bit assembly, division by 16 and independent formal code ranks on every pair from the 83-by-83 domain and every legal one-triangle tail, then round-trip all three repaired combined views. Require an absent-down byte only at row end and test rejection of misplaced markers. This is a fixed storage construction for the projected data. It does not reconstruct the directions before vector summation. Include the number of unflipped rays with singleton and multiple raw-label preimages in this domain.

Revisit the four published hexadecimal displays once, restricting each candidate parsing to the appropriate orientation's complete domain support. Count ambiguous rows and compare a direct parse with independent enumeration of which nonoverlapping `10` positions stand for code 16. At least one surviving ambiguity establishes that the legacy display can lose projected-code boundaries even with the canonical domain and intended orientation known.

## What was run

- [audit_projection.py](../../scripts/work/W085/audit_projection.py) read the pinned tables as literals and independently computed signed primitive rays from cardinal counts. The two routes agreed on all 125 abstract ordered triples. The closed and partial paired-row plants, zero/cardinal controls and odd byte-pair control passed. It then checked 43 archived row pairs, all 3,108 physical eyes and all 1,036 canonical trigrams against the derived CSV. [Primary receipt and all code-16 coordinates](../../results/work/W085/projection.json)
- [audit_views.py](../../scripts/work/W085/audit_views.py) compared all nine bundled direction files and evaluated the ten frozen combinations of view and grouping. It reconstructed the four decimal views that the pinned main function actually prints, for a total of 36 panel/view outputs. [View receipt and input hashes](../../results/work/W085/views.json)
- [audit_formats.py](../../scripts/work/W085/audit_formats.py) evaluated reversibility for the same menu, enumerated all 289 code pairs for the decimal helper and independently checked 1,681 possible physical width pairs from 0 through 40. It verified the equal-width dropped-tail control and replayed the raw-panel collision in every view. [Format receipt](../../results/work/W085/formats.json)
- [audit_domain.py](../../scripts/work/W085/audit_domain.py) checked all 125 triples against the candidate domain, then replayed 6,889 ordered raw-label pairs and 83 possible tail labels in each of the three combined views. It independently checked each of the four legacy hex displays with domain and orientation restrictions. [Domain receipt](../../results/work/W085/domain.json)

The four scripts used Python 3.9.6 and the standard library, with process runtimes under one second each. A full rerun reproduced all four receipts apart from the measured runtimes. The compact receipts total 134,659 bytes, with a largest file of 84,350 bytes. The author’s method snapshot and the source inputs have byte counts and hashes in the primary and view receipts. The direction-file downloads were checked against the Git blob hashes in the pinned tree. The published output sheets and sample output files were outside the input set. [Pinned tree](https://github.com/dshebib/noita-eyes-vectorized/tree/46fa0df1bb5dca47eac9e5781c576eeea6380f7d)

To regenerate from the repository root, store the small pinned text inputs under `generated/work_W085/` and run the four scripts in order. The author method HTML is optional for numerical reproduction. It supplied the prose description of the flip-down view.

```sh
mkdir -p generated/work_W085 results/work/W085
printf '*\n' > generated/work_W085/.gitignore
w085_pin=46fa0df1bb5dca47eac9e5781c576eeea6380f7d
w085_url="https://raw.githubusercontent.com/dshebib/noita-eyes-vectorized/$w085_pin"
curl -fsSL "$w085_url/eyeVectorizer.py" -o generated/work_W085/eyeVectorizer.py.txt
for panel in EAST1 WEST1 EAST2 WEST2 EAST3 WEST3 EAST4 WEST4 EAST5; do
    curl -fsSL "$w085_url/$panel.txt" -o "generated/work_W085/$panel.txt"
done
python3 -B scripts/work/W085/audit_projection.py
python3 -B scripts/work/W085/audit_views.py
python3 -B scripts/work/W085/audit_formats.py
python3 -B scripts/work/W085/audit_domain.py
```

## Results

### Pinned combined view

All counts below are exact. Independent replay agreed on every consumed cell, its stored orientation, its canonical triangle membership, and its projected code. The source reverses the order of the three downward digits relative to the corpus convention, which preserves the vector sum.

| Panel | Physical eyes | Canonical triangles | Retained triangles | Code 16 | Omitted triangles |
| --- | ---: | ---: | ---: | ---: | ---: |
| E1 | 297 | 99 | 98 | 0 | 1 |
| W1 | 309 | 103 | 102 | 4 | 1 |
| E2 | 354 | 118 | 118 | 2 | 0 |
| W2 | 306 | 102 | 102 | 3 | 0 |
| E3 | 411 | 137 | 136 | 2 | 1 |
| W3 | 372 | 124 | 124 | 5 | 0 |
| E4 | 357 | 119 | 118 | 2 | 1 |
| W4 | 360 | 120 | 120 | 2 | 0 |
| E5 | 342 | 114 | 114 | 5 | 0 |
| **Total** | **3,108** | **1,036** | **1,032** | **25** | **4** |

The first code-16 witness is **W1**, trigram **71**, downward in row pair **2**. The cells `(4,29), (5,28), (5,29)` in source order have digits `1,4,1`. Their sum is `(-1,2)`, which normalizes to approximately `(-0.45,0.89)` at the source’s precision and maps to 16. The retained set includes 12 upward and 13 downward occurrences. [All 25 coordinate records](../../results/work/W085/projection.json)

The first physical omission is **E1**, trigram **98**, the upward triangle `(6,30), (6,31), (7,30)`. The upper row stops at column 31, so the pinned condition requiring column 32 to exist fails. The valid triangle would project to code 13. The full omitted set follows.

| Panel | Upper/lower widths | Canonical index | Zero-based physical coordinates | Digits | Code if restored |
| --- | --- | ---: | --- | --- | ---: |
| E1 | 32/31 | 98 | (6,30), (6,31), (7,30) | 143 | 13 |
| W1 | 38/37 | 102 | (6,36), (6,37), (7,36) | 033 | 9 |
| E3 | 11/10 | 136 | (10,9), (10,10), (11,9) | 044 | 13 |
| E4 | 23/22 | 118 | (8,21), (8,22), (9,21) | 034 | 11 |

Every omitted triangle is the final upward triangle of a `(3k+2,3k+1)` pair. In the width control, 27 of 1,681 pairs admitted a complete canonical tiling, counting the synthetic empty pair. Thirteen are partial-block pairs with exactly one omitted upward triangle. Two synthetic panels with identical 5/4 widths and retained codes produce restored tail codes 9 and 1, so widths alone cannot supply the discarded value. [Width and tail controls](../../results/work/W085/formats.json)

### Published views

Support is the union across the nine panels. Missing cells are counted against the orientation or orientations declared by the view. Odd rows refer to projected codes and therefore to unpaired final codes in the row-local byte parser.

| View | Distinct codes | Pinned code 16 | Pinned missing cells | Pinned odd rows | Restored code 16 | Restored odd rows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Combined | 15 | 25 | 12 | 0 | 25 | 4 |
| Flip up, pinned | 17 | 21 | 12 | 0 | 21 | 4 |
| Flip down, prose | 17 | 18 | 12 | 0 | 18 | 4 |
| Up only | 15 | 12 | 12 | 38 | 12 | 38 |
| Down only | 15 | 13 | 0 | 38 | 13 | 38 |

Restored grouping covers 3,108 cells in each combined view, 1,560 in up-only and 1,548 in down-only. Every setting still contains a literal 16. The pinned combined loop yields even sequence lengths precisely because it emits complete up/down blocks. Geometry restoration alone creates four byte-pair tails.

The synthetic pair `[4,1]` becomes decimal 41 (`)`) in the helper and hexadecimal 65 (`A`) under literal nibble packing. The third code in `[4,1,6]` is ignored. The full helper menu produces 275 distinct integers from 289 pairs. It retains 102 pairs as printable ASCII with 95 distinct characters. For example, `[1,10]` and `[11,0]` both print `n`. The real combined, flip-up, up-only and down-only outputs retained 223/516, 215/516, 99/239 and 110/239 pairs as printable. I read all 36 outputs in full and found only short mixed character fragments.

The printed hex has a separate framing defect. Code 16 displays as `10`, which also represents two codes `[1,0]`. The first combined-view ambiguity is **E2 row pair 2**. The same displayed string `1E1705FD1755141000F9D575410` has two valid 26-code interpretations, even with row length, canonical domain and triangle orientations supplied. The combined, flip-up, up-only and down-only displays have 7, 8, 2 and 2 such ambiguous rows. The source reverses hex characters for its reversed displays. That operation differs from reversing whole codes in 18, 16, 10 and 11 rows for those views, respectively. [Exact alternate parses](../../results/work/W085/domain.json) · [Display and decimal controls](../../results/work/W085/formats.json)

### Which capacity limits survive a corrected frame

Abstract triples realize 16 directional rays plus zero, hence 17 codes. The archive uses every canonical trigram value from 0 through 82. The full preimages of code 10 are `94,98,118` and of code 12 are `99,119,123`, all outside that domain. This explains the unflipped count of 15, with code 16 still present. Neither combined flip can be represented by one orientation-independent nibble per code because each uses all 17 codes.

For the bare restored view, a fixed relabeling of 16 to 10 and one padding nibble in each of four odd rows round-tripped all 1,036 projected codes in 520 bytes, with row code counts supplied. Another constructive check ranked the 151 distinct aligned up/down pairs in one byte. It round-tripped all 516 paired occurrences and required carrying the four remaining codes separately. The unrestricted abstract pair domain has 289 pairs.

When triangle orientation is supplied, even the flipped views use only 15 codes per orientation. Separate rank tables derived from the canonical domain, with down rank 15 reserved for a lone terminal up triangle, round-tripped all 1,036 codes in 520 bytes in each combined view, including all four tails. All 20,667 abstract raw-label pairs and 249 one-triangle tails passed the same codec, and misplaced markers were rejected. These are storage results for the projected data.

The projection itself loses raw orientation information. In **E1**, downward trigrams **25** and **27** have canonical values 80 and 40, both with projected code zero. Swapping them preserves the first 25 trigrams, row geometry, per-panel label and direction counts, and the adjacency constraint. It changes the physical panel while leaving every projected row identical in all ten tested settings. Thirteen of the 15 unflipped ray codes have multiple raw-label preimages inside the canonical domain. [Collision and finite capacity certificates](../../results/work/W085/formats.json) · [Domain codec and preimage census](../../results/work/W085/domain.json)

## Limits

This is an exact negative for the pinned literal numeric nibble rule, the pinned whole-block geometry and the published text formats. The alternate packers establish reversible storage of the projected code streams given row boundaries and their declared orientation or length information. The raw-panel collision concerns the listed structural constraints. The underlying ciphertext law, key and plaintext remain unknown.

## Next

The item ended early because all pinned views, source inputs, omitted tails, and the strongest fixed-byte storage objections were resolved by exact checks. A search for language in other projections would be a different work item.

WORK_SUMMARY id=W085 verdict=NOTHING readable=no gate=none eye_data=yes minutes=14
