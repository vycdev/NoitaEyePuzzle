# W030 — Forced reset slots from true cribs (Codex worker, GPT-6.2 Sol, 2026-12-03T08:44:04Z–2026-12-03T08:53:35Z UTC)

## Result

All four one-swap plants forced 76–79 of the 83 reset slots from 274 crib symbols.
The two-swap median was 77.5 slots versus 77 for one swap, so the predicted drop missed the fixed lead rule.
All 860 unanimous E5 predictions at that rung matched the withheld synthetic glyphs. All 32 shuffled wrong cribs were infeasible from 64 symbols.
The result measures how far supplied readers, shuffle and a small action catalogue carry a true crib on synthetic text. The real Eye Messages stayed outside the test.

## Test as fixed before running

Protocol recorded at 2026-12-03T08:47:16Z, before generating or opening any W030 cases.

- **Inputs.** Four matched synthetic pairs on 83 cards, in published body order E1, W1, E2, W2, E3, W3, E4, W4, E5 with lengths 98, 102, 117, 101, 136, 123, 118, 119, 113. No frame or Eye glyph input. Take the local Gutenberg English *Kalevala* (PG 5186) from immediately after the standalone RUNE I. heading to the Gutenberg end marker. NFC uppercase, replace non-A–Z runs with a single space, and trim. Draw four distinct 1,027-symbol blocks uniformly without replacement from the aligned, non-overlapping complete blocks starting at normalized offset zero. Split each block at the nine body lengths. Use separate Python Random streams with decimal seeds 20261203030 (source), 20261203031–20261203034 (paired keys), and 20261203041–20261203044 (paired wrong cribs). The toy oracle uses 20261203050.
- **Plants.** A random permutation of glyph labels 0–82 initializes the same reset deck for every body. Emit D[r[a]], then update D_next[p] = D[S(T_a(p))]. Use an ordered uniform distinct read bank on A–Z plus space. Draw S uniformly subject to mapping every read site outside the bank, using a uniform injection of read sites into the complement and a uniform remaining image permutation. Draw the hidden letter uniformly from symbols occurring before a later supplied emission at the 64-cell rung and before a later E5 emission. Share text, reset deck, shuffle, readers, hidden letter and activity mask within each pair. The hidden action is active and the other letters are independently active with probability 1/2. Every active action has exactly one transposition in arm 1 and two disjoint transpositions in arm 2. Require S(T_a(p)) ≠ r[a] for every read site p, so any adjacent plaintext pair emits distinct glyphs. Elsewhere actions are identities. Draw each active action uniformly from the legal actions of its width, independently between arms conditional on the shared inputs. For the hidden letter draw eight distinct legal active actions uniformly without replacement, sort by canonical endpoint tuples, then plant a uniform catalogue index independently in each arm. Supply S, readers, all other actions and the whole catalogue. The solver receives no reset deck, planted index, or unobserved glyphs.
- **Cribs and solver.** Take nested prefixes by cycling E1 through W4 one symbol at a time for 64, 136 and 274 cells. Per-body lengths are 8 each, 17 each and 35, 35, 34, 34, 34, 34, 34, 34. For every candidate action, backtrace each observed read through earlier slot updates to its reset origin. Reject inconsistent slot→glyph or glyph→slot assignments. An injective assignment with u unbound slots extends by all u! bijections to unused glyphs. A reset slot is forced exactly when its possible glyphs across those completions and all surviving catalogue entries form a singleton. Forecast each E5 glyph from the supplied E5 source in the same way, allowing different origin sites across actions. Treat infeasible cribs as having no pins or forecasts. Seal every positive and control result, including the complete E5 prediction vectors with abstentions, before loading the evaluator answers.
- **Controls and menu.** In each pair make four wrong cribs shared by both arms. Shuffle named symbols independently within each body and each rung increment, preserving counts and nesting, with the original crib glyphs and E5 input untouched. Redraw shuffles that leave all 64 initial letters unchanged. There are eight plants and 32 matched wrong-crib panels, each tested at three rungs against eight candidates, for 120 queries and 960 candidate checks. Check forced slots, completion counts and forecast glyphs against brute-force deck enumeration on eight toy plants (6 and 7 cards, both widths) with short, long, empty and contradictory cribs. After sealing, independently replay every full plant and a completed deck for every surviving fitted branch. Grade every sealed prediction, including any from wrong cribs. Pair comparisons are descriptive for these four draws.
- **Decision.** The W030 lead requires at least three of four width-1 plants with at least 42 forced reset slots by the 274-cell rung, a strictly lower median width-2 pin count at that rung, and at least 20 E5 forecasts per qualifying width-1 plant, all replaying exactly. A failed exhaustive or replay audit leaves the result UNCLEAR. A complete valid screen that misses a lead condition is NOTHING for the stated conjunction. Report surviving wrong cribs and their forecast errors alongside the lead decision. Enumerate the fixed catalogue fully, using one process at a time and the W030 wall budget. Any incomplete screen remains UNKNOWN within its unfinished scope. This measures a supplied-component calibration, with no owner recovery-gate credit.
- **Prior overlap.** The October crib study used the same near-class update but tried to infer more key components, including 151 supplied cells with 876 latent letters in a solver rung that capped. Later work counted reset names conditional on supplied rows for W6 and tested a separate Separator reset-deck rung. The new comparison is the matched one-/two-swap forced-slot curve across the entire eight-choice catalogue with sealed E5 forecasts. The I2233-9 label is reused for an unrelated row in `notes/IDEAS.md`. The queue's intended idea is confirmed in the checker. [October crib study](../NEAR_CLASS_CRIB_FEASIBILITY_20261025.md) · [W6](../WIDE6_20261126.md) · [Separator deck rung](../DECKRUNG_20261128.md) · [I2233-9 audit](../check/CHECK_2233.md)

## What was run

- Ran the [experiment driver](../../scripts/work/W030/experiment.py) and [solver](../../scripts/work/W030/solve.py) with Python 3.9.6, one process at a time, and no search caps. The frozen command sequence, source and script hashes are in the [freeze receipt](../../results/work/W030/freeze.json).
- Generated four text blocks at normalized offsets 86,268, 485,771, 527,878 and 659,334. The paired hidden symbols were S, I, space and R. Generation took 0.27 s. The solver packet contained only the three training prefixes per body, the matched controls, the supplied components and the E5 source.
- The toy oracle took 8.62 s and compared 40 queries over 184,320 possible action–deck pairs across eight toys. The main solver took 0.14 s for 120 queries and 960 candidate checks. The output was sealed at 2026-12-03T08:51:06Z. Evaluation took 0.64 s after sealing. [Toy oracle](../../results/work/W030/toy_oracle.json) · [input commitments](../../results/work/W030/inputs.json) · [output seal](../../results/work/W030/seal.json)

## Results

Each table cell gives **forced reset slots / unanimous E5 forecasts**. The forecast denominator is 113 glyphs per body.

| Pair | Active swaps per action | 64 crib cells | 136 crib cells | 274 crib cells |
| --- | ---: | ---: | ---: | ---: |
| 1 | 1 | 42 / 65 | 67 / 95 | 79 / 112 |
| 1 | 2 | 43 / 52 | 68 / 91 | 79 / 105 |
| 2 | 1 | 45 / 62 | 66 / 88 | 78 / 108 |
| 2 | 2 | 44 / 65 | 70 / 96 | 81 / 111 |
| 3 | 1 | 40 / 61 | 65 / 95 | 76 / 113 |
| 3 | 2 | 40 / 60 | 63 / 87 | 76 / 111 |
| 4 | 1 | 30 / 41 | 62 / 89 | 76 / 108 |
| 4 | 2 | 32 / 23 | 54 / 74 | 70 / 92 |

All eight plants exceeded 42 pins by 274 cells. The two-swap arm pinned more slots in one pair, fewer in one and tied in two. The planted action was the only surviving catalogue entry in 3/8, 7/8 and 8/8 plants across the three rungs. All 429, 715 and 860 E5 forecasts at the respective rungs matched. The remaining 44 E5 cells at the longest rung were left uncalled.

The 32 wrong-crib panels yielded zero surviving actions and zero predictions at each rung. The oracle matched all toy completion counts and consensus values, including all eight contradictory cases. Independent card-position replay reproduced all 8,216 planted glyphs and checked 55 surviving branch witnesses against 5,992 crib glyphs and their forecast positions. The earlier one-swap encoder also reproduced all 4,108 one-swap glyphs after applying the planted reset labels. A separate forward-origin audit matched all 960 branch decisions and all 120 consensus vectors.

The first 16 E5 forecasts for pair 1 at 274 cells were reviewed against the withheld sequence. The one-swap values were `0 50 42 2 15 5 31 39 75 41 80 28 81 5 31 63`. The two-swap values were `0 50 42 2 15 23 31 30 75 41 13 48 81 23 31 63`. Both matched exactly. These are synthetic glyph labels. [Per-query results and replay counts](../../results/work/W030/summary.json)

## Limits

Four paired English windows support a descriptive calibration for this source and key prior. Each plant supplied the complete shuffle and reader bank, all action rows except one, a catalogue of eight legal choices for that row, and E5's plaintext symbols. At 274 cells each catalogue had narrowed to the true action, so the residual uncertainty came from reset slots left untouched by the crib. Wider action catalogues, additional hidden rows, unknown readers and shorter cribs with other placement schemes remain open. No Eye file was opened, hashed or fit. The owner recovery gate was outside this calibration.

## Next

Use the same supplied actions in both arms of 32 fresh paired plants and vary only the width of the hidden action. Compare the early-rung pin and forecast counts with their fully supplied-action ceilings to separate catalogue ambiguity from crib coverage. About 30 minutes.

WORK_SUMMARY id=W030 verdict=NOTHING readable=no gate=none eye_data=no minutes=10
