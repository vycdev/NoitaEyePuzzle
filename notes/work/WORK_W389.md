# W389 — Use the two orb-plan numbers as running-key offsets (Codex worker, GPT-6.2 Sol, 2026-12-05T06:28:09Z–2026-12-05T06:45:35Z UTC)

## Result

I tried the orb-plan numbers 10479 and 16048 as fixed positions in the English and Finnish Kalevala, with a separate cursor for each physical triangle orientation.
None of the eight primary readings contained sustained English or Finnish. All nine panels re-encrypted exactly under each setting, and both matched control menus placed the best Eye score near the middle.
Three alternate numbering conventions, a separate up/down reading, and a subtract-the-key variant also produced no coherent passages.
Even with common punctuation and the lowercase letters available in W060, shared cursor positions force at least 75 cells outside that alphabet under addition and 64 under Beaufort. The result is limited to the tested running-key arithmetic, chart and clocks.

## Test as fixed before running

Fixed 2026-12-05T06:30:02Z, before generating controls, plants or opening the two Eye carriers. The orb-plan pair is documented in [Lore clues](../LORE_CLUES.md). F2216-32 confirms the Kalevala motif comparison. I2244-1 concerns a supplied-driver diagnostic. Neither supplies the proposed number-to-book mapping. The targeted ledger and map check found A39's direct coordinate lookup and the older fixed whole-word running keys on a repeat-free modulo-82 carrier. The map also records an arbitrary-offset Kalevala wheel, a different arithmetic and clock. This trial uses literal numeric book offsets, two physical cursors and a modulo-83 transform. [Prior idea ledger](../IDEAS.md) · [Research map](../../data/research-map.json)

- Use only the named local PG5186 Crawford English and PG7000 Finnish editions. Keep the 50 contiguous main-body story sections. In English remove the standalone Roman-numeral heading and its separate title line for each rune, and end before the standalone THE END. In Finnish remove the 50 ordinal Runo headings and stop at the Gutenberg end marker. NFC after uppercasing NFC, then filter to A–Z, Å, Ä, Ö in the existing W060 order. No spaces, punctuation or heading letters contribute to the key. Both excerpts in a declaration use the same edition. Use offsets 10479 and 16048 as zero-based normalized character indices without wrap.
- Use east1, west1, east2, west2, east3, west3, east4, west4, east5. Retain the raw index 0 value only for framing replay. Use every one of the following 1,027 canonical cells, including each initial 66 and any later 66. Rank the 83 distinct body glyphs by ascending physical base-5 value as in the supplied-chart adapters examined by W326. Decode to the full 83-character W060 palette, with its space and punctuation kept exactly. No output substitutions, omission or stitching. At each body reset both cursors. At a cell of the given up/down triangle type, take that cursor's current letter, apply the rule and advance that cursor alone. Use both assignments and both equations c=p+k and c=k−p modulo 83, for eight declarations total.
- Before Eye access, forward-encode a nine-panel authored English plant and a nine-panel authored Finnish plant for every declaration using a separate writer and independently built row geometries. Use synthetic fixed chart 0–82 and W060 lengths, varying row seams, both orientations and ragged ends. The plant's own raw frame is outside arithmetic. Include explicit full-palette probes forcing a 66 at the first down cell and a later up cell in each panel. Those probes can use less common characters. Require exact recovery of every character, independent forward replay of all cells and pupils, a unique exact-output declaration in each eight-way menu, and a one-cell input intervention that changes just the corresponding plaintext character and rejects replay of the old text. In a separate fault packet advance the up cursor one extra character at the second up cell of panel E1 and require that all unchanged lanes/panels decode exactly, that the affected lane disagrees with the known answer, and that replay of the wrong recovered text alone would pass.
- For each of 99 draws, independently permute all lexical words in each retained edition before filtering, using Python's Random seeded with strings W389/word-shuffle/EN/{1..99} and W389/word-shuffle/FI/{1..99}. A word is a run of Unicode letters with internal apostrophes or hyphens kept in the same word. Joining the unshuffled words and normalizing must reproduce the intact normalized story exactly. Verify the preservation of the word inventory and normalized letter histogram. Apply the full eight-declaration menu to the same Eye carriers. For a descriptive comparison, take the best pooled W060 add-one character-trigram log likelihood over the two intact normalized edition models and all eight declarations. Do not join panels for trigrams. Keep the highest-scoring shuffled packet and read it in full as a control. Any rank summary or tail fraction is conditional on this menu and the same books used as reference models, and does not decide readability.
- Independently extract both editions using separately keyed boundary/heading patterns, map every used letter to the source line and column, and compare the entire normalized streams and full letter-address traces. Build triangles afresh from every JSON pupil row, verify digit order, geometry, type, value and index against both carriers, replay plaintext to canonical ranks grouped by orientation, and reweave them into fresh rows with the original frame restored. Check all nine panels in every real declaration. Preserve actual transcripts unedited, deduplicate only complete nine-panel tuples, and read every distinct actual output from first to last cell.
- A readable lead needs one declaration that gives coherent English or Finnish in two panels, each with a sustained complete clause of at least eight words over 40 or more contiguous cells and both physical orientations contributing to the clause. Require support in a third panel from the same language with a separate coherent clause spanning at least 20 contiguous cells. Allow word boundary interpretation in unspaced letter runs without replacing, omitting or permuting cells inside a claimed clause. Require exact complete re-encryption and independent source, framing and pupil replay of all nine panels under that same declaration. Stop widening if this occurs. A complete qualified run with no readable lead is NOTHING for the literal menu. A failed qualification, unresolved carrier/parser disagreement or incomplete run is UNCLEAR, with untested settings UNKNOWN. No fitted key, unknown-key recovery gate or significance-only promotion is part of this test.

## What was run

Python 3.9.6, standard library only. Execute these stages from the repository root with `python3 -B`. Primary source, code and rule pins were written at 06:33:35 UTC, before qualification. The Eye readers were first called by the primary stage launched at 06:33:43 UTC. The follow-up pins were written at 06:37:27 and 06:40:41 UTC. [Primary freeze](../../results/work/W389/freeze.json) · [Follow-up freeze](../../results/work/W389/followups_freeze.json) · [Supplement freeze](../../results/work/W389/supplement_freeze.json)

| Program and stages | Completed work | Measured wall seconds |
| --- | --- | ---: |
| `trial.py freeze`, `qualify`, `primary` | 16 bilingual full-size plants, 8 literal Eye declarations, 99 word controls × 8 | 4.156 qualification, 91.315 primary |
| `followups.py freeze`, `origins`, `intact-null`, `alphabet` | 48 new full-size plants, 24 literal Eye declarations, 99 intact-passage controls × 8, four exact rank-profile censuses | 19.634 origins, 22.759 intact, 5.198 alphabet |
| `supplement.py freeze`, `lanes`, `score` | 16 synthetic two-voice panels, 144 Eye lanes, 136 shared cursor groups, independent score recount | 7.836 lanes and bounds, 86.119 score recount |
| `signed.py freeze`, `run` | 32 new full-size plants and 16 literal subtract-the-key Eye declarations | 7.289 |

The executables are under `scripts/work/W389/`. The reconstruction in `replay.py` uses physical strip lengths and full orientation lanes. It is separate from the CSV cursor walk. Only the two named derived carriers were used for Eye data. The corpus generator was read for conventions and left unrun because its entry point writes outside the work item. [Trial](../../scripts/work/W389/trial.py) · [Replay](../../scripts/work/W389/replay.py) · [Follow-ups](../../scripts/work/W389/followups.py) · [Supplement](../../scripts/work/W389/supplement.py) · [Signed variant](../../scripts/work/W389/signed.py)

## Results

### Source and physical replay

Both parsers agreed on all 50 headings per edition and every normalized letter. Source coordinates in the table are one-based raw line and column. The stream index is zero-based.

| Edition | Retained letters | Rune I heading to final verse line | Index 10479 | Index 16048 |
| --- | ---: | --- | --- | --- |
| Crawford English PG5186 | 583,586 | 1,238–25,399 | U at 1,665 / 20 | T at 1,886 / 1 |
| Finnish PG7000 | 450,747 | 95–23,194 | O at 637 / 18 | T at 925 / 18 |

The 16 primary plants recovered 16,432 of 16,432 characters with one exact declaration per packet. All 16 single-pupil changes moved exactly the corresponding decoded character. The extra up-cursor advance on E1 changed 46 up cells and left every down cell and the other eight panels exact. Re-encoding that wrong text still reproduced the deliberately slipped ciphertext.

The independently rebuilt carriers agreed across 1,036 canonical cells and 3,108 pupils. The body chart was exactly 0–82. The decoder retained 23 occurrences of 66, including all nine body starts and 14 later occurrences. Across the eight settings, all 8,216 body cells and 24,864 framed pupils replayed exactly. [Qualification](../../results/work/W389/qualification.json) · [Main receipt](../../results/work/W389/primary.json)

### Literal readings and matched controls

I read every cell of all 72 primary panel outputs. There were no complete clauses in either language. The eight distinct packets contained 359–376 uppercase letters or spaces out of 1,027 cells each, with longest uppercase letter runs of 5–10. All nine body starts decode to a digit or punctuation in every primary setting. The best diagnostic score, −4513.203827, came from Crawford English with 16048 up and 10479 down under Beaufort. The displayed score uses the higher of the Finnish and English reference scores and does not determine the language of a decode. [All primary transcripts](../../results/work/W389/eye_outputs.txt)

| Fixed eight-setting comparison | Draws at or above the Eye maximum | Inclusive rank with the Eye result | Best control score |
| --- | ---: | ---: | ---: |
| Word-shuffled editions | 58 / 99 | 59 / 100 | −4494.450499 |
| Intact passages separated by 5,569 letters | 59 / 99 | 60 / 100 | −4486.411288 |

The intact control had 577,069 eligible English starting positions and 444,230 Finnish ones. Its 792 candidate packets all replayed. I read all nine panels in each of the two maximum control packets. Neither contained coherent text. The independent score recount reproduced the tail counts and all 1,592 scores, with maximum difference 9.10×10⁻¹³. [Word-shuffle transcript](../../results/work/W389/word_null_review.txt) · [Intact passage receipt](../../results/work/W389/intact_null.json) · [Intact passage transcript](../../results/work/W389/intact_null_review.txt) · [Score audit](../../results/work/W389/supplement_score.json)

### Follow-up readings

One-based letter, word, and verse-line addressing added 24 literal declarations. The sole source changes were the paired starting addresses below. Each row still uses both assignments and both equations in each edition.

| Unit | English normalized indices | Finnish normalized indices |
| --- | --- | --- |
| One-based letters | 10478, 16047 | 10478, 16047 |
| One-based words | 48256, 74108 | 70301, 107790 |
| One-based verse lines | 273474, 419845 | 207256, 317711 |

All 48 new English or Finnish nine-panel plants recovered exactly and uniquely, covering 49,296 characters. All 24 Eye packets were distinct. Their 24,648 body cells replayed, and I read all 216 panels without finding a complete clause. I also read all 144 orientation subsequences from the original eight settings. They had no coherent passages and matched the independent decode and the complete canonical weave. The longest same-lane stretch of uppercase letters or spaces was 13 cells, and all 1,568 synthetic voice cells recovered exactly. [Alternate menu receipt](../../results/work/W389/origins.json) · [One-based letter outputs](../../results/work/W389/origin_letter_outputs.txt) · [Word outputs](../../results/work/W389/origin_word_outputs.txt) · [Verse-line outputs](../../results/work/W389/origin_verse_line_outputs.txt) · [Orientation outputs](../../results/work/W389/orientation_lane_outputs.txt)

### Follow-up readings under the third arithmetic convention

The independently frozen c=p−k extension recovered all 32 synthetic packets uniquely and exactly, covering 32,864 characters. All 16 real outputs were distinct and 16,432 body cells replayed. I read all 144 additional panels. Individual letter starts, such as C or D in the zero-based English settings, led into strings of letters, punctuation and digits without a complete clause. The best diagnostic score was −4505.485794, for one-based English verse lines in the original assignment. [Signed variant freeze](../../results/work/W389/signed_freeze.json) · [Signed variant receipt](../../results/work/W389/signed.json) · [Zero-based transcripts](../../results/work/W389/signed_1_outputs.txt) · [One-based letter transcripts](../../results/work/W389/signed_2_outputs.txt) · [Word transcripts](../../results/work/W389/signed_3_outputs.txt) · [Verse-line transcripts](../../results/work/W389/signed_4_outputs.txt)

### Constraints from the alphabet and the shared cursor

For uppercase letters and space, each law can reach only 58 ranks even if every key letter is free to vary independently. Addition forces 319 Eye cells outside this profile, with every possible in-profile run at most 15 cells. Beaufort forces 291 outside, with a maximum run of 23. Both arithmetic outputs for each fixed source and assignment were rank negations at all 4,108 tested cells, as follows directly from `c−k` versus `k−c`.

A separate count grouped cells by the same orientation and ordinal across panels. For each group it counted the fewest exceptions under any one legal key letter shared by the cells. This is a lower bound for any fixed letter-only source under these shared orientation resets. It uses no source choice and yields no plaintext. The positivity checks and counts agreed with the independent bit-mask and histogram computations. All 32 supplied-key controls give zero exceptions. All 32 tiny two-ordinal cases agree with exhaustive enumeration.

| Profile | Addition forced cells (up/down) | Beaufort forced cells (up/down) |
| --- | ---: | ---: |
| Uppercase letters and space | 460 (227 / 233) | 449 (217 / 232) |
| Plus common punctuation and available lowercase | 75 (39 / 36) | 64 (32 / 32) |

The richer profile reaches all 83 ranks in the single-cell census. Sharing the key letter across panels forces an exception at 62 of 136 orientation ordinals under addition and 52 under Beaufort. [Rank census](../../results/work/W389/alphabet.json) · [Shared cursor and lane checks](../../results/work/W389/supplement_lanes.json)

## Follow-up — Use intact passage pairs as the second null

Fixed 2026-12-05T06:35:36Z after reading all eight primary Eye packets and before drawing these controls. A word shuffle changes phrase syntax and alters exact contiguous excerpt distributions. Draw 99 uniformly sampled distinct starts per edition from legal pairs (s, s+5569) in the same normalized story. Require each complete 136-letter sampled excerpt to be disjoint from both complete 136-letter authored excerpts, and no wrap. Sample per edition using Random("W389/intact-pair/EN") and Random("W389/intact-pair/FI"). Pair draws by list index and recompute the full eight-declaration maximum with the frozen primary metric. Keep the arithmetic, orientation geometry and Eye glyphs fixed. Read the maximum control packet in full. Independently enumerate the eligible starts using interval union and replay the maximum packet in physical rows. Report the inclusive rank of the fixed menu descriptively. A score rank alone cannot turn the primary literal result into readable plaintext or identify any control offset as a proposed key.

## Follow-up — Check three conventional numbering units

Fixed 2026-12-05T06:35:36Z after reading the primary Eye packets and before deriving alternate addresses or decoding this extension. Treat both authored numbers as one-based ordinal positions under three separately declared units. Use normalized letters, lexical words as defined in the primary trial, or nonempty verse lines containing at least one retained letter. Starting from the first retained letter at each referenced item, advance by normalized letters in the same story under the original pair of physical lane clocks. Include the same two editions, assignments and arithmetic, for 24 additional literal declarations. Use no jitter or offsets chosen from an Eye output. Independently establish every source address from the raw line/column index and a separate word-start scanner. Before evaluating these declarations on the eyes, require exact planted English and Finnish recovery and physical replay for every declaration, with at most one exact text within the extended menu per packet. Require full physical replay and read every distinct actual alternate packet, applying the original readability rule. Report this extension separately. There is no statistical claim from its language diagnostics.

## Follow-up — Bound the printable alphabet contribution without a source offset

Fixed 2026-12-05T06:35:36Z after reading the primary Eye packets and before computing inventory bounds. Hold the W060 chart and both arithmetic laws fixed. Let a key letter be any of the 29 permitted story letters. Compute reachable glyph ranks for two explicit plaintext profiles. The first is A–Z, Å, Ä, Ö and space. The second adds the exact ordinary punctuation `.,;:'!?-"()` and includes any lowercase letters actually present in W060. Require agreement of forward reachable sets with an independent inverse census over all 83 ranks and 29 possible letters for each profile and law. Apply those exact sets to every body, counting necessarily out-of-profile cells, impossible initial letters and longest stretches that could fit each profile. Separately verify that the two arithmetic outputs for the same literal source, orientation assignment and offsets are rank negations at each cell. These are deterministic bounds and output relationships. They cannot establish readability of mixed profiles, recover any unknown key or rule out a more general cipher.

### Follow-up — Read the two voices separately and test shared cursor constraints

Fixed 2026-12-05T06:38:59Z before the supplemental code was run. Reuse the eight original settings only. Separate each already decoded panel into its two orientation subsequences in native within-orientation order. Independently reconstruct the index lists from physical rows and obtain the same subsequences by decoding two ciphertext lanes directly. Reweave without loss and forward replay all pupils. On a bilingual known-answer plant for each setting, recover both voices exactly with the same physical precision. Read every real split packet in full. An alternate reading would need two panels with a six-word coherent clause of at least 35 contiguous cells in each lane and a supporting clause of at least 20 cells in a third panel, all under one declaration. Each individual lane must use consistent English or Finnish. Woven results keep their original decision rule.

Separately, test whether the same letter at the same orientation ordinal across panels imposes a stronger alphabet bound than the independent-cell census. Keep the two frozen plaintext profiles. For each of the two arithmetic laws, compare the ranked ciphertext counts at each orientation ordinal with every legal translation or reflection of the profile generated by one common key letter. Report only lower bounds on unavoidable out-of-profile counts, grouped by orientation, and counts of ordinals where any exception is necessary. Validate the bound by independent bit-mask intersection for zero-exception groups and an independent histogram/convolution route for counts. Require four supplied-key synthetic controls (two profiles by two laws) to have zero lower bound and exhaustive tiny two-ordinal controls to match. Do not select or export a key or offer text from this bound. This tests the shared-reset clock with letter-only key ranks without assuming either particular offset.

Finally, recompute every primary, word-shuffle and intact-passage language score from separate trigram counters and by independently decoding orientation substreams. Rebuild the word-shuffled key streams from a raw-line token scanner and normalize individual tokens, then concatenate. Reuse the sealed draw addresses for intact passages while checking their fixed separation and normalizing both books independently. Require exact agreement of rank counts and agreement of scores to 1e-9, including the two menu-maximum tail counts. A scoring mismatch calls the numerical diagnostic incomplete and leaves the human reading as recorded.

## Additional fixed check

### Follow-up — Subtract the key in the forward equation

Fixed 2026-12-05T06:43:20Z before generating any signed-variant plants or outputs. The two primary equations yield directly related plaintext ranks. The other conventional arithmetic in the same modulo-83 family is c=p−k, whose inverse is p=c+k. Test this sign under the four previously fixed addressing conventions, both editions and both assignments, for 16 further literal declarations. Use the same physical clock and carry all occurrences of 66. Independently forward-encode by reflecting the key rank and using the existing additive pupil writer. Require exact full-menu unique recovery on one English and one Finnish synthetic packet per declaration before Eye access. Independently extract the original legal key and replay the restored physical rows under the signed formula. Read all distinct actual outputs in full and apply the original literal readability criterion. Use the diagnostic score only to describe candidates within this fixed extension. No score-based significance claim is planned.

## Limits

The 48 literal declarations cover the two local editions, four fixed addressing conventions, three arithmetic forms and two orientation assignments under the specified chart and clocks. The split-lane reading covers the eight original settings. The score comparisons are descriptive and apply to the original eight-setting menu on these nine panels and these source texts. The profile bounds require the W060 chart, a letter-only key, and common per-orientation resets across panels. The stricter bounds say how many cells cannot all use the stated profiles. They do not determine their plaintext or establish that a different encoding, edition, reset, ranking or symbol inventory fails.

I stopped after completing these fixed interpretations, both matched controls, the lane check and independent replays. The inputs supply no basis for choosing more offsets or clock variants within this item. No unknown-key fit or planted recovery gate was run.

## Next

- Reopen this clue only if an independent source specifies the intended text, numbering convention or cursor rule. Audit its two source positions and run the resulting literal declaration with physical replay. Estimated cost 30–45 minutes.

WORK_SUMMARY id=W389 verdict=NOTHING readable=no gate=none eye_data=yes minutes=17
