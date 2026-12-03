# W023 — Try lore-keyed decks with word-length updates (Codex worker, GPT-6.2 Sol, 2026-12-03 08:35:18–08:40:31 UTC)

## Result

**NOTHING.** The three supplied lore decks produced no coherent English or Finnish with length-powered space updates.
The six constant-power control settings produced no coherent text either.
All 81 Eye bodies re-encrypted exactly in an independent replay, and each setting's output-shape counts fell within its matched shuffle ranges.
The result covers these three keys, the stated framing, and the specified deck actions. Other word-triggered rules and deck recipes remain open.

## Test as fixed before running

Protocol recorded 2026-12-03T08:37:00Z before reading either Eye data file.

- Use the orthodox `value` column of [trigrams.csv](../../data/derived/trigrams.csv), ordered by message and zero-based index. Cross-check all raw values against [messages.json](../../data/derived/messages.json). Strip CSV index 0 as the repository frame of each message. Process all 1,027 body glyphs, starting at body offset 0, in E1, W1, E2, W2, E3, W3, E4, W4, E5 order. Use the numerically sorted set of 83 body glyphs as the rank chart. Check the framing against the documented lengths and leading 66.
- The plaintext alphabet is the one in [W004](IDEA_QUEUE.md#w004--try-lore-keywords-on-the-printed-one-seventh-clock): A–Z, Å, Ä, Ö, ASCII space, then the first unused printable ASCII characters in code-point order through 83 entries. Carry every output character through decoding, inspection, and replay. No filtering, normalization, shifting, or new segmentation of decoded text.
- Try exactly `SALAKIELI`, `KIRJOKANSI`, and `TAIVAANNUPPI`. Sort the 83 glyph ranks by (SHA-256 of UTF-8 `KEY/decimal-rank`, rank). Reset that deck and length counter at each body. At each glyph, emit the plaintext character at its current deck index `i` and rotate left by `i+1`. On an emitted space alone, move the card at each post-rotation position `j` to `2^L j mod 83` and reset `L=0`. Start `L` at zero and count every non-space character. The two controls apply `2^0` and `2^1` at every space. This gives three primary cells and six control cells, nine total.
- Before reading either Eye file, round-trip two authored English and two authored Finnish passages and an edge-case string through all nine cells. The edge cases include the full alphabet, empty words, and lengths 82 and 83. Check both encryptors against the identity-deck trace for `BB C` (wire ranks `1 3 33 76` at power L, `1 3 33 36` at zero, `1 3 33 35` at one). The independent replay tracks each card's position directly and applies repeated doubling at a boundary. Check exact ciphertext and final deck agreement for every Eye and null decode.
- Generate 99 null packets with `random.Random(20261203023)`. For each body independently, start from its original glyph ranks, shuffle the full multiset, and reject a draw with any adjacent repeat. Each packet preserves each body's length, glyph counts, and zero adjacent repeats. Cap draws at 10,000 per body per packet, and treat an exhausted cap as UNKNOWN. Run all nine cells on each null. Descriptively compare counts of A–Z, ÅÄÖ, or space, counts of spaces, and the longest uninterrupted run of letters-or-space. Record per-cell null min/median/max and inspect the complete null body with the longest such run over the menu (first in packet, cell, body order on ties). These counts measure output shape.
- Read every full Eye output. SIGNAL requires sustained intelligible English or Finnish across at least two complete bodies, coherent continuation in other bodies, and exact independent replay across all nine bodies under one cell. Stop widening if credible text appears. Apply the same readability requirement when comparing the power-zero and power-one controls, and identify the arm if it passes. Isolated words or chance-looking fragments do not qualify. If the screen completes and no cell meets the rule, grade NOTHING for this menu. A genuine partial lead or underpowered comparison is UNCLEAR. No fitted key work or recovery gate is part of this test.

[I2148-3](../gather/GATHER_2148.md#ideas) supplied the silent word-length action. [F2216-34 and I2216-2](../gather/GATHER_2216.md#information) record the vocabulary for the three supplied keywords, with the space removed in TAIVAANNUPPI. [F2213-55](../gather/GATHER_2213.md#information) records the Sampo lore context. The three strings come from the queue.

Targeted searches of [IDEAS](../IDEAS.md) and the [research map](../../data/research-map.json) found no record of this exact menu. The earlier [Lumikki power-bank implementation](../../scripts/tier1_lumikki_letter_power_deck.py) powers a move after every character under a different reset and read. The map entries `spaceclock-2071-near-deck` and `supportclock-2072-moved-slots` estimate hidden space clocks with perturbed decks. [The earlier word-length screen](../../scripts/tier1_word_lengths.py) tests a glyph as a word separator. W023 tests literal decoded spaces and a length-dependent move with known keys, without estimating clocks or borrowing candidate plaintexts.

## What was run

Ran [run.py](../../scripts/work/W023/run.py) with `python3 -B scripts/work/W023/run.py` on Python 3.9.6. A single process took 26.981 seconds, including the planted controls, input validation, and all Eye and null replays. The [compact receipt](../../results/work/W023/RESULT.json) gives the input and implementation hashes, the exact alphabet and reset decks, the text of every Eye decode, and the null profiles.

The CSV and JSON agreed at all 1,036 positions. Removing one frame per message left body lengths 98, 102, 117, 101, 136, 123, 118, 119, and 113. Each body began with glyph 66, and the sorted chart was 0–82. The script checked three hand-calculated traces and 45 planted round trips (5,103 characters). It decoded and independently re-encrypted 81 Eye bodies (9,243 characters) and 8,019 shuffled bodies (915,057 characters). The 891 accepted shuffle draws took 3,625 attempts total, with at most 43 for any one body. All validations passed.

## Results

Each cell gives the Eye value followed by the matched-null minimum, median, and maximum. Core characters are A–Z, ÅÄÖ, and space. Run length is the longest uninterrupted core run within one body, maximized across the nine bodies.

| Key | Power at space | Core chars | Spaces | Core run |
| --- | ---: | ---: | ---: | ---: |
| SALAKIELI | L | 361 (333, 376, 403) | 13 (6, 12, 22) | 6 (4, 6, 10) |
| SALAKIELI | 0 | 371 (336, 375, 424) | 12 (6, 12, 21) | 6 (5, 6, 10) |
| SALAKIELI | 1 | 361 (333, 377, 415) | 12 (6, 13, 23) | 6 (4, 6, 10) |
| KIRJOKANSI | L | 383 (326, 377, 418) | 14 (5, 12, 24) | 6 (4, 6, 12) |
| KIRJOKANSI | 0 | 392 (342, 376, 415) | 16 (5, 12, 23) | 7 (4, 6, 10) |
| KIRJOKANSI | 1 | 395 (332, 377, 409) | 20 (4, 12, 21) | 8 (4, 6, 10) |
| TAIVAANNUPPI | L | 360 (336, 374, 407) | 17 (4, 12, 19) | 5 (4, 6, 13) |
| TAIVAANNUPPI | 0 | 343 (329, 377, 409) | 12 (5, 12, 21) | 8 (5, 6, 13) |
| TAIVAANNUPPI | 1 | 370 (334, 374, 419) | 16 (4, 12, 24) | 6 (4, 6, 13) |

I read all 81 Eye outputs in full, including the mixed case, digits, and punctuation. The longest primary runs were `QLSÅÅL` (SALAKIELI/E1) and `CÄWÄ H` (KIRJOKANSI/E4), both six characters. The two constant-power runs of eight were `CÄWÄ ÅPÖ` (KIRJOKANSI/1/E4) and `QBGKÅ GÄ` (TAIVAANNUPPI/0/E5). Neither the runs nor their surrounding text formed a passage. I also read the full body of the menu-wide longest null witness, TAIVAANNUPPI/L/W1 in packet 93. Its 13-character run was `ÄPPRUGWJQTUOP` amid mixed symbols. The complete-body count was zero for all nine Eye settings.

## Limits

The result applies to the nine literal settings with body-start resets and this fixed plaintext alphabet. A different frame, reset, insert/delete convention, alphabet, deck recipe, or boundary move remains untested. Exact re-encryption checks inversion of the fixed bijection. The null ranges give only descriptive comparisons under fixed within-body glyph counts and no adjacent repeats. Readability was judged by full-text inspection. The owner recovery gate was outside this supplied-key trial.

## Next

On synthetic copies, compare full-word isomorph survival with clips that begin midword and share a visible suffix but have different completed-word lengths. Include power-zero and power-one controls to isolate the boundary-length effect. About 45 minutes.

WORK_SUMMARY id=W023 verdict=NOTHING readable=no gate=none eye_data=yes minutes=5
