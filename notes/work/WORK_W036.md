# W036 — Test the Babylonian messenger formula at Eye openings (Codex worker, GPT-6.2 Sol, 2026-12-03 09:01:46–09:07:27 UTC)

## Result

The literal messenger formula yielded zero joint placements across the nine Eye openings.
Every opening fails the repeated `A` in `ANA`, and the repeat-free bodies cannot carry the adjacent `MM` in `QIBIMAUMMA` under a fixed substitution.
The planted control returned its exact length vector. The corrupted plant and all 199 repeat-free nulls returned zero.
This closes the specified spelling and placement under one fixed substitution. Other two-part openings remain unresolved.

## Test as fixed before running

Fixed at 2026-12-03T09:03:35Z before opening the derived Eye inputs or running any score. The source is F2266-39 and its independent source check. Frankena gives *ana PN qibima umma PN₂-ma*. W036 keeps the fixed letters `ANA` and `QIBIMAUMMA`, strips the space and diacritic in the reporting clause, and leaves the sender and its trailing `-ma` unchecked. [Gathering note](../gather/GATHER_2266.md) · [Checker](../check/CHECK_2266.md) · [Frankena, p. 223](https://www.dbnl.org/tekst/_han005196001_01/_han005196001_01_0053.php)

- Use `data/derived/trigrams.csv` in natural order E1,W1,E2,W2,E3,W3,E4,W4,E5. Drop CSV index 0 as the frame. Use body clocks `[0,25)` for scoring, with body clock `t` at CSV index `t+1`. Use `data/derived/messages.json` for independent replay of positions, and the frame and next cell only to check the null's edge adjacencies. No raw-data regeneration.
- Place `ANA` at body clocks 0–2. Try each recipient length `L=3,…,12`, with `QIBIMAUMMA` at body clocks `3+L` through `12+L`, inclusive. Compare only the 13 fixed letters per body. Equal letters must have equal glyphs and distinct letters distinct glyphs, within and across bodies. Count distinct ordered length vectors on all nine bodies under one common partial letter–glyph bijection. Require at least two distinct lengths. The single formula gives 10 starts per body, 90 local candidates and `10^9` ordered vectors before removing the 10 all-equal vectors. No offsets, alternative spellings, or tests of the name slots.
- The main scan groups local candidates by the exact sequence of their 13 fixed glyphs after checking the letter equality pattern. For each signature shared by all nine, count the product of its length counts minus its all-equal assignments. A separate replay reads explicit indexed cells and compares all pairs of fixed letters and glyphs, independently checks the local classifications and recounts the shared length vectors.
- First use one nine-body substitution plant with recipients `KEL`, `DORU`, `SEKUL`, `TALUKE`, `BELUTAR`, `KADUSELO`, `TULASEKOR`, `KETALURESO`, `SELKADORUTEB`, in natural order. Append respective senders `TEKOR`, `DELI`, `UKARO`, `SENUL`, `KERU`, `TUROL`, `DERAS`, `NULERO`, `VERUL` and the fixed continuation `PILESUKOTORANED`. Assign A–Z distinct labels by shuffling 0–82 with Python `random.Random(20261203036)` and taking the first 26. The planted length vector must replay under that substitution. Then replace only the second adjacent `M` in E5 with the glyph for `Z`; the corrupted packet must have zero joint assignments. The positive plant deliberately has the adjacent repeat that the fixed clause requires.
- Draw 199 null packets with `random.Random(20261203136)`. At each clock in `[0,25)`, independently shuffle the observed corpus label universe, applying the same bijection to all nine messages at that clock. Reject and redraw the whole packet if any body acquires adjacent equal glyphs in the window or across either of its edges to an unchanged glyph. Verify the 25 same-clock equality partitions and all 36 opening depths in each accepted draw. Cap proposals at 10,000 total. Score the same full menu on each accepted packet. The inclusive upper tail is `(1 + number of null counts >= Eye count)/200`.
- A zero Eye count with passing controls closes this exact template. A positive replayed count and inclusive tail ≤.05 gives a conditional crib lead. A replayed positive count above .05 is UNCLEAR. A failed control or replay is BLOCKED, and a capped null is UNCLEAR with its tail UNKNOWN. `QIBIMAUMMA` itself requires an adjacent `MM`, so by construction the no-double nulls cannot qualify. The reported rank measures this conditional comparison only. The published split at body clock 2 also implies that a common `ANA` cannot accept all nine.

The targeted prior search found the literal pairwise rejoin profiles and the existing opening-tree census. They count alignments or post-fork agreements. W036 requires one specific two-part letter pattern to resume at independently chosen, bounded recipient lengths across all nine bodies. The I2266-12 review identifies that distinction. No prior run of this literal transliteration turned up in `notes/IDEAS.md` or `data/research-map.json`. [Prior divergence profiles](../DIVERGENCE_PROFILES_AND_TEXT_HUNT_20261023.md) · [I2266-12 review](../check/CHECK_2266.md)

## What was run

`python3 -B -m scripts.work.W036.screen` completed in 2.96 seconds, starting at 2026-12-03T09:06:28Z. The single process ran the positive and corrupted plants before opening the Eye files, then scored the Eyes and 199 accepted nulls using the frozen menu. CSV and JSON sequences agreed in all nine messages. The independent replay used the indexed JSON values for the Eye score and explicitly checked each local placement. A separate CSV check verified the two required repeat conditions directly at their indices. The receipt contains the freeze hash, full null counts and per-body diagnostics. [Script](../../scripts/work/W036/screen.py) · [Receipt](../../results/work/W036/screen.json)

## Results

| Packet | Qualifying joint assignments | Replay |
| --- | ---: | --- |
| Nine-body substitution plant | 1 | Exact lengths `(3,4,5,6,7,8,9,10,12)`, supplied-key round trips 9/9 |
| Same packet with the second adjacent `M` changed to `Z` in E5 | 0 | Edit at body clock 23, CSV index 24. The other eight local placements still pass. |
| Eye openings | 0 | `ANA` passes in 0/9 bodies, `QIBIMAUMMA` passes at 0/90 local placements |
| 199 clock-shuffled Eye packets | 0 in every packet | 1,079 proposals, 880 discarded for doubles. Each accepted packet preserves 25 same-clock equality partitions and all 36 opening depths. |

`ANA` requires equality at CSV indices 1 and 3. Index 1 is 66 in all nine, while index 3 is 48 in E1/W1/E2 and 49 in the other six. For each recipient length `L`, the clause requires equality at CSV indices `L+11` and `L+12`. All 90 of those adjacent pairs are unequal. The Eye count ties all 199 null counts, so the inclusive tail is `200/200 = 1.000`. This tie follows from the required adjacent repeat and the null's no-double condition. No Eye plaintext candidates were produced.

## Limits

The result applies to the two normalized strings at the declared body coordinates, with one glyph per letter, one shared injective substitution and recipient lengths 3–12. Other spellings, syllabic or state-dependent encodings, name slots as a source of structure, and meaningful plaintext remain unresolved. The plant checks the matcher on the declared formula. The no-double null has zero support for that formula by construction and supplies no power estimate for a generic two-part opening. No unknown-key recovery gate was run.

## Next

Test the two-part structure without a literal spelling. Fix the two-glyph opening and look for a common six-glyph continuation at starts 6–15 in all nine bodies, with at least two gap lengths. Use the same opening-tree-preserving null and freeze the rule in advance. About 30 minutes.

WORK_SUMMARY id=W036 verdict=NOTHING readable=no gate=none eye_data=yes minutes=6
