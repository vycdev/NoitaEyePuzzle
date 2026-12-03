# W037 — Read the Alchemist’s two melodies as a feedback key (Codex worker, GPT-6.2 Sol, 2026-12-03T09:04:45Z–2026-12-03T09:10:48Z UTC)

## Result

The Alchemist’s two printed melodies yielded no sustained Finnish or English under the specified ciphertext-feedback rule.
Reversing the pitches and setting all pitch steps to zero also yielded no coherent passage.
All known answers passed, and independent encoding reproduced all nine Eye bodies under each setting and every shuffled control.
This closes the exact supplied-key menu. Other ways the melodies might relate to the Eyes remain unknown.

## Test as fixed before running

Recorded 2026-12-03T09:07:33Z, before opening the Eye CSV or decoding any Eye or null output.

Use the canonical forward order in [trigrams.csv](../../data/derived/trigrams.csv), E1, W1, E2, W2, E3, W3, E4, W4, E5. Drop raw CSV index 0 only. Canonical body cell 0 is glyph 66 and is encrypted data in this item. Rank the sorted union of canonical body glyphs once from 0 through 82. Map plaintext ranks to W004's alphabet A–Z, Å, Ä, Ö, space, then the first unused printable ASCII characters in code-point order through 83 entries. Keep the output verbatim. [Queue framing and W037](IDEA_QUEUE.md) · [W004 alphabet](WORK_W004.md#test-as-fixed-before-running)

The primary pitch steps are (7, 3, 7, 4, 9, 4, 0, 11, 8, 5), obtained by concatenating G D♯ G E A and E C B G♯ F in printed order with C=0 and semitones ascending. The two decoys are the complete reversed ten-note order and the printed order with all pitch steps set to zero. Test exactly these three settings. For each body start the phase at zero and set the virtual previous ciphertext rank to zero. At each position, subtract the current phase and previous ciphertext rank from the current ciphertext rank modulo 83. Then advance the phase by the cyclic pitch modulo 83 and retain the current ciphertext rank as the next predecessor. The source supplies pitches, and W037 supplies the feedback law and alphabet. [F2213-38](../gather/GATHER_2213.md#information) · [Check 2213](../check/CHECK_2213.md) · [I2257-12 check](../check/CHECK_2257.md)

Before reading Eye data, check the hand-calculated known answer `ABC ` with identity glyph ranks. Each setting must produce the specified ciphertext ranks and recover the same input. Printed must yield (0, 8, 20, 66), reverse (0, 6, 21, 74), and zero pitch (0, 1, 3, 32). Also round-trip the first two W004 authored synthetic bodies, English and Finnish, under each setting with a nonidentity sparse chart, and confirm the two wrong settings change each text. Independently re-encode each plant, Eye body and null body from the cumulative plaintext sum plus the weighted pitch sum, with each earlier pitch weighted by the number of phase values it contributes to. Rebuild the Eye reference from the CSV base-5 digits independently of its numeric value column.

Make 99 null packets by shuffling each complete canonical body independently subject to its glyph histogram and no adjacent repeats. Body cell 0 can move in the nulls. Use the existing rejection sampler in [latin_homophonic_search.py](../../scripts/latin_homophonic_search.py), with its 10,000 attempts per body. Draw one 64-bit packet seed at a time from Python Random(20261203037), in replicate order. Use the same packet for all three settings and validate its constraints before decoding. The nulls control for accidental readable fragments under the same menu. They preserve neither a fixed initial 66 nor the shared opening tree. Record the count of A–Z, Å, Ä, Ö and space for each packet and the longest uninterrupted run of ordinary prose characters for each body as descriptive diagnostics. For the latter, use uppercase and lowercase letters, decimal digits, space and the punctuation `.,;:!?'"-()`. Read the full three null bodies per setting with the longest such runs, ties in replicate and natural body order, and any additional null body with a run of at least 50. These diagnostics are for inspection and carry no p-value.

Read all 27 Eye outputs as written. SIGNAL requires the printed setting to yield at least two complete coherent bodies in Finnish or English, with a coherent continuation of at least one full sentence or intelligible multi-clause passage in a third body and independent exact replay of all nine. Accidental words and fragments do not qualify. If credible readable text appears, stop widening and verify it by independent replay. A readable decoy alone would leave the printed hypothesis UNCLEAR. Zero qualifying output and completed controls yield NOTHING for the supplied-key menu. A failed implementation control or capped null makes the screen UNCLEAR. No unknown parameter is fitted, and no owner recovery-gate credit is sought.

Targeted checks of [IDEAS.md](../IDEAS.md) and [research-map.json](../../data/research-map.json) found related but distinct work. The A02 Kantele and A10 melody trials tested motifs and pitch intervals. The October 11 Crystal Key source audit found flag checks and a count in one script and ran no cipher trial. October 11's direct ciphertext-autokey trial already covered lag-one rank differencing on conditional suffixes across 29 alphabet orders. W037 retains that operation as a zero-pitch decoy with a specified complete frame, primer and W004 alphabet. The new primary test and reverse control prescribe cumulative rotations from the exact printed melodies. [A02/A10 source scripts](../../scripts/tier1_melody.py) · [Prior Crystal Key source finding](../../results/source_crystal_key_mechanism_20261011/FINDINGS.md) · [Prior autokey body screen](../../results/tier1_ciphertext_autokey_bodies_20261011/RESULT.json)

## What was run

The screen ran from 2026-12-03T09:08:46Z to 2026-12-03T09:08:53Z in one Python 3.9.6 process, with 7.124 seconds of measured script time. Regenerate from the repository root with `python3 -B scripts/work/W037/screen.py`. The output digest in the receipt covers the complete literal Eye and null strings. [Screen](../../scripts/work/W037/screen.py) · [Receipt](../../results/work/W037/receipt.json)

The sorted body glyph chart was exactly 0–82. After dropping raw index 0, the nine body lengths were 98, 102, 117, 101, 136, 123, 118, 119 and 113, for 1,027 total glyphs. Each body retained its initial glyph 66. Both CSV representations agreed at every raw position.

The three short known-answer vectors and six 300-character bilingual plant round-trips passed. All twelve wrong-setting reads changed the corresponding planted text. Each of the 99 shuffled packets preserved every body’s histogram and had no adjacent repeats. The packets changed 983–1,016 cells each, with at most 25 attempts for any body. The receipt gives the packet seeds in draw order and the full per-body replay diagnostics.

## Results

I read all 27 Eye outputs verbatim. Each of the three settings yielded 0 of 9 coherent bodies and 0 sustained passages. Under the printed setting, E1 begins `_P$mN#D/hL8OL@b[Bn.[jÄia`. The independent encoder replayed 27/27 Eye bodies and 2,673/2,673 null bodies, covering 3,081 and 305,019 glyphs respectively.

| Setting | Eye letter or space count / 1,027 | Null packet minimum–maximum | Longest Eye prose-character run | Longest null prose-character run |
|---|---:|---:|---:|---:|
| Printed | 382 | 341–411 | 24 | 45 |
| Reversed | 382 | 339–412 | 22 | 40 |
| Zero pitch | 377 | 331–416 | 25 | 38 |

I also read the nine null bodies with the longest ordinary prose-character runs, three per setting. The printed selections were W2 in draws 87 and 58 and E2 in draw 70. The reverse selections were W1 in draw 28, W2 in draw 98 and E1 in draw 68. The zero-pitch selections were E5 in draw 10, W4 in draw 76 and E3 in draw 33. None yielded a coherent passage. No null body reached the threshold for additional inspection.

## Limits

The test covers one glyph chart, one plaintext alphabet, one reset, a lag-one predecessor and three pitch schedules. Re-encryption checks the arithmetic and framing because the specified transform is invertible for every glyph stream. The manually inspected outputs determine the verdict. The null checks address body histograms and adjacent repeats, with shared openings allowed to change. Readability was judged by inspection, and the counts in the table are descriptive. Other frames and melody-derived transformations remain untested. No fitted key or planted recovery gate was run.

## Next

If a specific game artifact links the melodies to an alphabet operation for the Eyes, verify that operation on the artifact’s own known output before considering another Eye screen. Estimated cost 30 minutes once such an artifact is identified.

WORK_SUMMARY id=W037 verdict=NOTHING readable=no gate=none eye_data=yes minutes=6
