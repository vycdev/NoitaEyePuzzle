# Copy-window equalities in Separator16 · Step 1969

**The detected windows did not lower the opening requirement.** Both practice decks read all 1,027 characters at 36 with the prior solver. Forcing every detected window to be an exact copy made both decks provably keyless at 36 and 24. These were practice messages. The run did not access Eye ciphertext.

The original English and Finnish practice decks and the four archived fresh decks planted zero copy windows. The rebuilt v2 reproduced the archived English 36-character read in 163.39 CPU seconds, matching the input and witness hashes and re-encrypting all nine messages. Applying step 1942’s copy projection to the original practice texts gave each replacement pilot 18 planted spans of 25–34 glyphs while retaining its key. Overlaps leave 365 distinct planted cell pairs per deck. The receipt lists all message pairs and offsets. [Archive replay](../results/windowjoin_1969_20261128/ARCHIVE_REPLAY.json) · [Copy geometry](../results/windowjoin_1969_20261128/INTAKE_GEOMETRY.json)

The frozen detector used the full untrimmed spans from the historical glyph-only scan. On the two replacement pilots and eight further draws, it recovered **3,150/3,650 planted pairs (86.30% recall)**. Of 3,566 detected pairs, **3,244 had equal plaintext (90.97% precision)** and 3,150 belonged to explicitly planted spans (88.33%). Per-draw recall ranged from 64.38% to 100%. The two pilots each returned 17 windows, with 30 and 45 false cell equalities respectively. [Detector audit](../results/windowjoin_1969_20261128/STAGE1.json)

jc1969-v3 makes each aligned pair read the same site under an individually named window assumption. It also channels the observed glyph map across the two entry decks and rules out jointly incompatible overlapping or touching windows. All 84 toy checks agreed with exhaustive enumeration, covering 36 keyless, 36 unique and 12 ambiguous cases. With windows switched off, v3 reproduced both archived reads and witness hashes in 177.12 and 32.97 CPU seconds. The archived v2 figures were 63.19 and 12.20 seconds. [Freeze](../results/windowjoin_1969_20261128/FREEZE.json) · [Toys](../results/windowjoin_1969_20261128/TOYS.json) · [Windows off](../results/windowjoin_1969_20261128/WINDOWS_OFF.json)

| Pilot run | English | Finnish |
| --- | --- | --- |
| v2 at 36, copied pilots | 1,027/1,027 in 195.46 CPU s | 1,027/1,027 in 35.32 CPU s |
| v3 at 36, detected windows | Keyless in 9.91 CPU s | Keyless in 6.29 CPU s |
| v3 at 24, detected windows | Keyless in 7.28 CPU s | Keyless in 5.44 CPU s |

At 24, each solver core identified two spans whose combined copy would map one glyph to two different glyphs. The same-diagonal union must share one bijection if both spans are true. The historical 24-character v2 caps apply to the original uncopied decks. The frozen power gate stopped the run before the 18, 12, 6 and 0 rungs, controls, contamination tests, replay-class searches or fresh generation. The four committed fresh seeds remain unused. [Pilot and stop](../results/windowjoin_1969_20261128/STAGE3.json) · [Glyph contradictions](../results/windowjoin_1969_20261128/CORE_WITNESSES.json) · [Tracked row](../results/windowjoin_1969_20261128/TRACKED_ROW.json)

The run started November 27 at 23:50:16 UTC and closed the pilot after 717 awake seconds. An intake launch briefly overlapped three workers. The two overlapping replacement jobs were stopped and reaped, and those attempts were excluded. About 0.6 MiB of ignored build, evaluator and replay files remains for reproduction. The frozen solver, detector, seeds, packets and decisions are tracked. [Retention](../results/windowjoin_1969_20261128/RETAINED.json) · [Reproduction](../results/windowjoin_1969_20261128/REPRODUCE.md)

NEXT: Test a window solver that can drop conflicting aligned cells on a sealed synthetic panel at 24 opening characters per message.
