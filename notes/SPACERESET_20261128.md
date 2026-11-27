# Space-reset segmentation · Step 1964

**Excluded.** The nine Eye bodies admit no segmentation into 1–12-letter words under a single fixed deck reset at every space, with 27 non-adjacent fixed readers. The one frozen read returned CP-SAT **INFEASIBLE** on the unrestricted model after **82.945 CPU seconds** for the whole check. No readable text appeared. [Rule](../results/spacereset_1964_20261128/RULE.json) · [Eye receipt](../results/spacereset_1964_20261128/STAGE3.json)

The model strips each frame glyph and starts every body at age zero. A space reads before resetting. The last cell can finish a word or cut it short. Rotating the coordinate system puts the space reader at zero. At age `a`, glyph `g` reads from site `c(g) − a mod 83`. A word's space is exactly the cell for which `c(g) = a`, with `1 ≤ a ≤ 12`. The encoding enforces that transition, the full glyph bijection and the cyclic reader spacing at every cell. Conversely, any satisfying assignment gives a deck order and a reader set that reproduce the bodies by physical replay. The opening and window observations impose no additional source ties. This was the third angle on the [step 1960 shortlist](../results/trailer_1960_20261128/SHORTLIST.md).

## Correctness and pilot

Independent brute force and CP-SAT agreed on **40/40** toy decks, with **21 feasible and 19 infeasible**. All **20** supplied toy keys round-tripped and passed with their planted ages and coordinates. The solver received only glyphs. All eight full-size supplied plant witnesses passed after the solver outputs were sealed. [Toy checks](../results/spacereset_1964_20261128/STAGE1.json) · [Pilot results](../results/spacereset_1964_20261128/STAGE2.json)

| Synthetic arm | SAT | UNSAT | Capped | Solve CPU seconds |
| --- | ---: | ---: | ---: | ---: |
| Reset plants, four English and four Finnish | 8 | 0 | 0 | 53.287 |
| Separator16 | 0 | 8 | 0 | 120.413 |
| W4 | 0 | 8 | 0 | 127.542 |

Each sheet preserved the nine lengths, exact opening tree and zero doubles. The plants retained **13–14** nominated window locations per sheet as literal copies, covering all 18 locations across the eight sheets. They produced zero exact low-agreement detector windows and zero matches to the step 1961 synthetic signatures. Literal copied text under a reset synchronizes at the first shared space, which prevents the low agreement required by the detector at these widths. Plant words were sampled from local English and Finnish dictionaries, with three-letter words making up **1,933 of 2,053** visible words. The plants included **24** truncated final words. Both controls retained all **18** inherited synthetic window patterns and the terminal-letter condition. Their inherited space schedule also produced consecutive spaces and words over 12 letters, so the control counts apply to these particular non-reset sources. [Step 1961 generator](MARKEDCARDS_20261128.md) · [Per-sheet matches](../results/spacereset_1964_20261128/STAGE2.json)

## Eye check and windows

The space-only relaxation capped at **74.678 CPU seconds**. The unrestricted model proved infeasibility in **4.152 CPU seconds**, with 284 branches and 54 conflicts. No solution enumeration was triggered. [Eye access](../results/spacereset_1964_20261128/EYE_ACCESS.json) · [Solver receipt](../results/spacereset_1964_20261128/STAGE3.json)

The longest unequal runs for windows 1–18 were **13, 28, 25, 27, 25, 28, 28, 28, 33, 34, 30, 28, 28, 26, 33, 33, 28, 28**. Windows 2–18 differ at every aligned cell. If a window carries the same aligned text including spaces, the first shared space forces exact agreement at every later cell. An entirely unequal window of these widths would require a word longer than 12 under that premise. This observation was separate from the feasibility verdict. [Window coordinates and runs](../results/spacereset_1964_20261128/WINDOWS.json)

The run began at **22:40:33 UTC on November 27** and the Eye verdict was sealed after **1,034.8 measured awake seconds**. The ignored synthetic replay files total about **0.91 MiB**. Their digests and replay commands are in the [closeout receipt](../results/spacereset_1964_20261128/CLOSEOUT.json).
