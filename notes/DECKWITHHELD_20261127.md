# Starting deck withheld · Step 1923

**Readable Finnish appeared on all three synthetic packets with the starting deck withheld.** With every true moved set supplied, FA-480, FA-360 and FB-360 each recovered all 83 starting cards and all 1,027 letters. Both 360-letter packets also read with only the 20 most frequent mutable rows supplied. The matched glyph shuffle and the wrong-support control were proved keyless. [Frozen runs](../results/deckwithheld_1923_20261127/dw1923_STAGE3.json)

| FA-480 pilot slots supplied | Letters correct | CPU s | Arc trials |
| ---: | ---: | ---: | ---: |
| 83 | 1,027 | 0.021541 | 184 |
| 40 | 1,027 | 0.008780 | 184 |
| 10 | 1,027 | 0.019422 | 187 |
| 0 | 1,027 | 0.019874 | 188 |

The pilot used nested slot samples from seed 192301 and allowed 120 CPU seconds per rung. The 40-slot read opened the main panel. Every pilot witness bound 83 slots, left zero unbound, and matched all 83 planted slots. [Pilot](../results/deckwithheld_1923_20261127/dw1923_STAGE2.json)

| Withheld-deck case | Letters correct | Bound / unbound | Replay-equivalent differences | CPU s | Arc trials |
| --- | ---: | --- | ---: | ---: | ---: |
| FA-480 · all sets | 1,027 | 83 / 0 | 0 | 0.019402 | 188 |
| FA-360 · all sets | 1,027 | 83 / 0 | 0 | 0.014999 | 214 |
| FB-360 · all sets | 1,027 | 83 / 0 | 0 | 0.018574 | 200 |
| FA-360 · 20 sets | 1,021 | 83 / 0 | 6 | 0.025802 | 2,197 |
| FB-360 · 20 sets | 1,027 | 83 / 0 | 0 | 0.008234 | 200 |
| FA-480 glyph shuffle · keyless | — | 83 / 0 at peak | — | 0.008405 | 72 |
| FA-480 wrong set · keyless | — | 0 / 83 at peak | — | 0.000984 | 0 |

All five legal witnesses exactly re-encrypted all nine messages. FA-360’s six differences occur in message nine and are certified by its exact replay. The shuffle was byte-identical to step 1917’s packet. The legal two-slot set on row 26 forced equality at a supplied pair with unequal glyphs. Both controls received the same 1,200 CPU-second allowance as the plants and finished early. [Grades and controls](../results/deckwithheld_1923_20261127/dw1923_STAGE3.json) · [Control construction](../results/deckwithheld_1923_20261127/dw1923_FREEZE.json)

The backtracker traces each read to its starting slot and binds the glyph there while checking that no other slot has it. It undoes bindings with the row decisions that forced them and retains the clamped engine’s row and arc ordering. Unread slots stay unbound in the fitted map. A deterministic completion supplies a legal replay witness when needed. Step 1333 used lazy positions under L1249, step 1673 tried unhinted W4 on smaller decks, and step 1399 compared full-text L1249 with true and deranged names. This test isolates the starting deck with true W4 moved sets in the clamped engine. [History](IDEAS.md) · [Frozen patch](../scripts/dw1923_search.patch)

Intake matched the frozen digest and reproduced both baseline inputs and witnesses byte for byte. FA-480 Arm P read 1,027/1,027 in 0.019421 CPU seconds, and FA-360 with 20 supplied sets read 1,021/1,027 in 0.019408. Each plant read all 83 slots under its true key. The solver agreed with brute force on 48 toys and 40,435 complete tuples, including 10 keyless and 11 partly identified toys. It reproduced Arm P’s witness and 184 arc trials and rejected a swap of two read slots. [Intake](../results/deckwithheld_1923_20261127/dw1923_STAGE0.json) · [Checks](../results/deckwithheld_1923_20261127/dw1923_STAGE1.json)

| UTC date · step | Solver and supplied information | Tracked number | Budget |
| --- | --- | --- | --- |
| 2026-11-27 · 1923 | dw1923-v1, readers and true moved sets | 3/3 packets across two planted keys. At 360 given letters, 2/2 with all sets and 2/2 with 20 sets. The common-rung 3-of-4 count remains unmeasured. | 120 CPU s/pilot and 1,200 CPU s/main case. 412.461 awake s through the main checkpoint. |

Started at 12:24:43 UTC. The frozen C++ source, binary and run inputs are kept under the ignored task directory. These are opened synthetic feasibility tests with zero owner-gate credit. [Tracked row](../results/deckwithheld_1923_20261127/dw1923_TRACKED_ROW.json) · [Retention](../results/deckwithheld_1923_20261127/dw1923_RETENTION.json)

NEXT: On fresh 360-letter synthetic decks, use exact origin conflicts to recover one withheld frequent W4 moved set with the starting deck also withheld.
