# W045 — Kalevala eye lines and a double-letter reset (Codex worker, GPT-6.2 Sol, 2026-12-03T09:13:08Z–2026-12-03T09:17:52Z UTC)

## Result

Five quoted Kalevala lines were tested at four registered passage pairs.
Two lines had an early enough double, giving eight eligible assignments. All eight already disagree at the first glyph after the double.
The matched synthetic controls passed, and independent physical-row replay confirmed every first mismatch.
This falsifies those eight fixed copy assignments under a full reset after the double. Other placements, the three ineligible lines, and the cipher itself remain open.

## Test as fixed before running

Frozen at 2026-12-03T09:15:23Z before opening the derived corpus or running the synthetic controls.

Use only the five W045 quotes, in this order, from the [Kalevala gathering note](../gather/GATHER_2253.md#information).

| ID | Quote |
| --- | --- |
| Q1 | UKKO POHJOLAN SOKEA |
| Q2 | UNTAMOLAN UMPISILMÄ |
| Q3 | TYTTÖ OLI TUONELAN SOKEA |
| Q4 | PESI SILMÄT SIRKEÄKSI |
| Q5 | LOI SILMÄNSÄ LUOTEHELLE |

Retain only uppercase letters in `ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ`. Use forward canonical trigram values from `data/derived/trigrams.csv`, dropping raw index 0 from each panel. In each row, put the same quote at relative position 0 on both sides. Use the exact zero-based half-open body intervals from the [passage atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md#passage-table).

| Passage | Left | Right |
| --- | --- | --- |
| P01 | E1 [52,77) | E2 [64,89) |
| P03 | W1 [28,56) | E2 [33,61) |
| P09 | E4 [67,101) | W4 [70,104) |
| P18 | W4 [33,66) | E5 [32,65) |

The menu is 20 cells. A cell is eligible if the whole quote fits both windows and at least five letters follow its earliest double. With `d` the zero-based index of the second letter in that double, compare literal glyph values at all quote offsets in `[d+1, length)`. The premise is a shared deterministic rule that emits once per retained letter, then resets the complete effective state after emitting the second letter of a source double. Any clock, feedback, or other variable affecting later emission belongs to that state. Once both copies enter the same reset state, each subsequent identical input gives identical output and next state. The glyph emitted at the double itself need not agree. Record the first mismatch per eligible cell and independently replay it from the physical rows in `data/derived/messages.json`, reconstructing canonical trigrams with the existing corpus routines. Check all earlier offsets in the compared suffix before accepting a first mismatch.

Before opening the Eye CSV, test two copies of each eligible quote in a deterministic feedback encoder. In the alphabet order above, emit `g = (state + letter_rank) mod 83` and update `state = (state + g) mod 83`. Keep the prior source letter as the double detector. The entering states have feedback registers 11 and 47, with both prior letters empty. After emitting a repeated letter, set the register to 0 while recording that letter as the prior letter on both copies. For the matched no-reset control, omit the reset and keep the same update, quotes and entering states. Require identical post-double suffixes with reset, distinct outputs through the second letter inclusive, and distinct outputs at each compared offset without reset. These are deterministic controls. There is no statistical claim or random null.

With the controls and replay passing, zero survivors means NOTHING and falsifies the eligible fixed assignments under the joint premise. Any survivor means UNCLEAR and gives conditional compatibility only. A failed control, failed independent replay or cap leaves the affected conclusion UNCLEAR. No offsets, quotes, normalizations, fit parameters or scores will be added after access.

Targeted checks of `notes/IDEAS.md` and `data/research-map.json` found I2162-3 recorded as gathered and older stationary/whole-source tests, including `kalevala-single` and `aki-repeated-reset-kalevala-screen`. The latter tests reset symbols and full source windows under fixed register movements. The W045 distinction is an after-emission reset triggered by the earliest source double in five exact quotes at four registered starts. The atlas already reports at most one literal equality over any of these four full windows, which implies that a suffix of five or more equal glyphs cannot fit. This run checks quote eligibility and provides coordinate-level witnesses. It is an audit of a known consequence of those aggregates.

## What was run

- [Screen](../../scripts/work/W045/screen.py), via `python3 -B -m scripts.work.W045.screen`. It ran two reset and two no-reset pairs with entry registers 11 and 47 before reading the Eye CSV, then evaluated the 20 cells. Successful run started at 2026-12-03T09:17:08Z and took 0.18 seconds wall time. [Screen receipt](../../results/work/W045/SCREEN.json)
- [Replay](../../scripts/work/W045/replay.py), via `python3 -B -m scripts.work.W045.replay`. It independently derived eligibility and reconstructed canonical glyphs from the physical eye rows, using `scripts/corpus.py` without regenerating derived data. It replayed 124 paired offsets and verified all eight first contradictions. It finished at 2026-12-03T09:17:08Z and took 0.21 seconds wall time. [Replay receipt](../../results/work/W045/REPLAY.json)

The initial `python` launch found no executable by that name. The first `python3` launch stopped during the synthetic controls because Python 3.9.6 lacks `zip(strict=True)`. Explicit length checks replaced that option before the successful run opened either Eye file. The frozen test and grading rule were unchanged.

## Results

All five quotes fit each registered interval. Two quotes had no double, and Q5 had one letter after its first double.

| Quote | Retained letters | First double offsets | Later letters | Eligible cells |
| --- | ---: | --- | ---: | ---: |
| Q1 | 17 | KK at 1–2 | 14 | 4 |
| Q2 | 18 | None | — | 0 |
| Q3 | 21 | TT at 2–3 | 17 | 4 |
| Q4 | 19 | None | — | 0 |
| Q5 | 21 | LL at 18–19 | 1 | 0 |

Both reset pairs differed through the second letter of the double, then agreed at 14/14 and 17/17 later offsets. The matched no-reset pairs agreed at 0/14 and 0/17 later offsets.

The Eye screen returned 8 contradictions, 0 survivors and 12 ineligible cells. Of 124 compared offsets, 122 disagreed. First contradictions are below. Body and quote indices are zero-based, and glyph values are decimal canonical trigram values.

| Passage | Quote | First contradicted quote offset | Left body cell and glyph | Right body cell and glyph | Suffix mismatches |
| --- | --- | --- | --- | --- | ---: |
| P01 | Q1 | 3 (O) | E1[55] = 59 | E2[67] = 70 | 13/14 |
| P01 | Q3 | 4 (Ö) | E1[56] = 67 | E2[68] = 21 | 16/17 |
| P03 | Q1 | 3 (O) | W1[31] = 0 | E2[36] = 78 | 14/14 |
| P03 | Q3 | 4 (Ö) | W1[32] = 25 | E2[37] = 3 | 17/17 |
| P09 | Q1 | 3 (O) | E4[70] = 56 | W4[73] = 19 | 14/14 |
| P09 | Q3 | 4 (Ö) | E4[71] = 22 | W4[74] = 43 | 17/17 |
| P18 | Q1 | 3 (O) | W4[36] = 17 | E5[35] = 5 | 14/14 |
| P18 | Q3 | 4 (Ö) | W4[37] = 74 | E5[36] = 49 | 17/17 |

All eight witnesses and both synthetic quote comparisons were inspected. The Finnish lines were supplied cribs. The outputs were glyph comparisons.

## Limits

The contradiction applies to the conjunction of exact quote, registered start, one glyph per retained letter, and a common deterministic state restored after emission of the second doubled letter. A reset that leaves any input to later emission, such as a per-panel clock or key component, different across the copies remains UNKNOWN. The three ineligible quotes, other quotes and other placements remain UNKNOWN. The atlas's aggregate literal-match counts already implied the negative outcome for any eligible cell in this menu. The new evidence is the precise quote eligibility and replayed coordinates. This was a conditional crib screen with no recovery-gate credit.

## Next

If independent source evidence pins a copied line to a different passage pair, freeze those coordinates and run the first-double comparison there. About 30 minutes once the source and coordinates are available.

WORK_SUMMARY id=W045 verdict=NOTHING readable=no gate=none eye_data=yes minutes=5
