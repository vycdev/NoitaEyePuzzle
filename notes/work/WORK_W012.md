# W012 — Count corpus matches to interior window patterns (Codex worker, gpt-6.2-sol, 2026-12-03 08:22:19–08:28:20 UTC)

## Result

I tested the complete equality patterns of four trimmed interior Eye windows against word-bounded slices in two Gutenberg editions of the Kalevala.
All eight passage/language cells had zero matches. All 399 shuffled replicates also had zero matches.
The Eye windows each use 23 or 24 distinct glyphs. The eligible English and Finnish slices have at most 20 and 18 distinct letters, respectively, so the exact pattern match was impossible in this menu.
The known English passage was recovered uniquely. The result is confined to these editions, endpoint rules and a single bijection within each window.

## Test as fixed before running

Frozen 2026-12-03T08:25:08Z.

**Inputs and framing.** Use the public `data/derived/messages.json` values in E1,W1,E2,W2,E3,W3,E4,W4,E5 order. Cross-check all values against `data/derived/trigrams.csv` read-only. Drop glyph zero per message to match step 1071's 933 framing. Use only these four zero-based, half-open pairs from [Copy cores](../COPY_CORES_20261105.md). Use the left member as the one query per passage and verify the equality pattern agrees with the right member.

| Passage | Representative | Paired check | Width |
| --- | --- | --- | ---: |
| 8 | E4[71:97] | W4[74:100] | 26 |
| 10 | E4[60:85] | E5[61:86] | 25 |
| 14 | W4[71:96] | E5[69:94] | 25 |
| 17 | W4[37:62] | E5[36:61] | 25 |

**Corpus and matching.** Use only the local `data/reference_texts/kalevala_english_pg5186.txt` and `data/reference_texts/kalevala_finnish_pg7000.txt`. Keep everything strictly between the matched Gutenberg START and END lines, including any front or back matter inside them. Decode UTF-8, apply NFC, uppercase, then NFC again. Mark each maximal run of A–Z/ÅÄÖ as a word. Treat each other character, including a hyphen or apostrophe, as a separator. Concatenate the words after recording their starts and ends, so windows may cross punctuation and line breaks. Index exact 25- and 26-character slices that start at a word start and end at a word end. Within each passage/language cell, count all matching placements and deduplicate by the exact normalized string. The complete signature assigns a new ordinal at a glyph or letter's first occurrence and reuses it at every recurrence. Matching requires the entire signature to agree.

**Controls.** Use 399 independent replicate draws from Python `random.Random(12012)`, in replicate order then passage order 8/10/14/17. Shuffle each window's glyphs in place on a fresh copy. This preserves the histogram and width and allows adjacent repeats and repeated draws. Query both languages with the same shuffled signature from that passage and replicate. As a positive control before Eye access, take the fixed first verse line of the English proem, “Mastered by desire impulsive,” and encode its 25 letters by the injective label map `(17 + 7 * alphabet_index) % 83` with alphabet order `ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ`. Require the boundary index to return that normalized passage in English and the known map to replay exactly. Run small punctuation, NFC, endpoint and deduplication checks. Independently re-enumerate the corpus with a character-run tokenizer and first-position representation of the equality patterns to verify all cell counts and the plant.

**Decision rule.** Eight primary cells, comprising four passages by two languages, enter one statistic `T`, the number with exactly one distinct source string. The 95th null percentile is order statistic 380 of the 399 joint null counts sorted ascending (one-based). Report the one-sided add-one tail `(1 + number of null T >= observed T) / 400`. With controls passing, grade SIGNAL only when `1 <= T <= 3` and `T` strictly exceeds that percentile. Grade NOTHING when `T = 0` or `T` is at or below the percentile. An excess of four or more is UNCLEAR under the fixed minority prediction. Failed input or control checks block grading. A corpus match supplies compatibility under a window-local bijection. Read any Eye matches presented as candidates and check their local mapping independently. The lookup does not attempt to decode any full Eye message or fit a cipher key.

**Prior overlap.** The I2228-2 checker found no equivalent interior uniqueness census. Step 2129 tested 30-token opening trees and a Separator range model. The nine-book repeat census counted literal same-body copies at fixed lags in books that included these editions. The October 23 text hunt tested opening trees and a detailed pair mask. W012 uses two complete boundary-to-boundary signature indexes for the four step 1071 interior windows. Step 1071 retained these windows as diagnostic candidates after its fresh whole-window criterion failed. [I2228-2 audit](../check/CHECK_2228.md) · [Opening census](../CORPUSTREE_20261130.md) · [Repeat census](../REPEAT_MAP_20261029.md) · [Text hunt](../DIVERGENCE_PROFILES_AND_TEXT_HUNT_20261023.md)

## What was run

`python3 -B scripts/work/W012/screen.py` used Python 3.9.6, the standard library and one process for the census. The completed run took 4.555 seconds from 08:26:58 to 08:27:03 UTC. It reused the repository's natural message order and first-occurrence routine, cross-checked all 1,036 trigram values across JSON and CSV, and verified the patterns of all four trimmed pairs. The two corpus indexes covered 86,277 eligible placements. There were 8 Eye lookups, 3,192 null lookups and 2 planted-passage lookups. A separate enumeration confirmed the placement totals and all 3,202 lookups, including exact distinct strings and their multiplicities. [Script](../../scripts/work/W012/screen.py) · [Receipt](../../results/work/W012/screen.json)

The first attempt stopped before any Eye matching because the input assertion expected glyph 66 at raw index zero. The CSV and JSON agreed in full. Glyph 66 is at raw index one, the first glyph after the declared framing drop. I corrected that assertion and kept the frozen framing, windows, corpora and decision rule.

## Results

| Edition | Width | Eligible placements | Distinct strings | Distinct signatures | Max distinct letters |
| --- | ---: | ---: | ---: | ---: | ---: |
| English 5186 | 25 | 33,337 | 32,404 | 32,397 | 20 |
| English 5186 | 26 | 32,798 | 31,999 | 31,995 | 20 |
| Finnish 7000 | 25 | 9,983 | 9,242 | 9,240 | 18 |
| Finnish 7000 | 26 | 10,159 | 9,496 | 9,495 | 18 |

| Passage | Width | Distinct Eye glyphs | English matches | Finnish matches |
| --- | ---: | ---: | ---: | ---: |
| 8 | 26 | 23 | 0 | 0 |
| 10 | 25 | 24 | 0 | 0 |
| 14 | 25 | 24 | 0 | 0 |
| 17 | 25 | 23 | 0 | 0 |

The observed joint unique count was `T = 0`. The 95th null percentile was 0, with all 399 replicates tied and an add-one tail of 1.000. Every null lookup also returned zero distinct matches. The distinct-letter bounds explain the result for every histogram-preserving shuffle. The shuffles produced 399, 211, 222 and 397 distinct signatures by passage, respectively. Of the 1,596 individual shuffled windows, 219 contained an adjacent repeat.

I read the sole positive-control return, “MASTERED BY DESIRE IMPULSIVE,” and confirmed it matches the declared English source line. The known map round-tripped all 25 characters. Its English cell had one placement and one distinct string, and its Finnish cell had zero. NFC, punctuation, word endpoints, repeated placements and multiple distinct matches passed the small checks. The eight Eye cells produced no candidate text to read. [Receipt](../../results/work/W012/screen.json)

## Limits

The four step 1071 windows are diagnostic. Their source-copy status remains unknown. The zero-match result closes the two fixed corpus bodies at the declared widths and word endpoints under a single within-window bijection. Other editions, endpoint choices, symbol-to-letter rules and the Eye plaintext remain unknown. The histogram-preserving null has no opportunity to produce a match here, so its tail adds no evidence beyond the finite census. No recovery gate was run.

## Next

- Check the same two editions with arbitrary letter endpoints, keeping the complete pattern rule, to isolate the effect of the word boundary. About 15 minutes.
- Measure on known passages how often one fixed homophonic letter rule yields 23–24 distinct labels in 25–26 positions and whether its candidate sets stay small. About 45–60 minutes on synthetic controls.

WORK_SUMMARY id=W012 verdict=NOTHING readable=no gate=none eye_data=yes minutes=6
