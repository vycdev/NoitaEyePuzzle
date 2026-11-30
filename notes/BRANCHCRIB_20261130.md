# Step 2121 · True-crib checks under separate decks

**UNRESOLVED.** The shared-deck baseline read 2 of four synthetic sheets with the true 30-cell crib. The frozen rule requires three reads before comparing separate decks. The four branch-local runs and the shortened-crib test therefore stayed gated. This leaves the meaning of a positive or negative P37 Eye crib screen unresolved. [Baseline](../results/branchcrib_2121_20261130/BASELINE.json) · [Decision](../results/branchcrib_2121_20261130/STAGE1.json)

| Shared-deck sheet | Planted move size | Reader outcome | Correct / 1,027 | Open reader sizes | Reader CPU s |
| --- | ---: | --- | ---: | --- | ---: |
| EN1 | 10 | Capped | — | 10–16 | 2,399.03 |
| FI1 | 14 | KEY | 1027 | 15–16 | 2,194.95 |
| EN2 | 15 | Capped | — | 13–16 | 2,398.46 |
| FI2 | 8 | KEY | 1027 | 9–16 | 883.16 |

A read required at least 1,007 correct characters and legal re-encryption of all nine bodies, using the first reader key and P37’s crib-anchored naming rule. Open reader sizes are search outcomes. The independent proof tier was reserved for branch-local misses after a passing baseline.

## Paired checks

The four fresh draws reused P37’s public-book recipe with a new seed domain. Each pair shared its plaintext, initial deck, read sites, space move, and opening fork tree. At each fork, the branch-local arm independently completed each child’s deck while preserving the parent’s emitted labels. Both arms round-tripped **1,027/1,027** characters on all four pairs and produced zero adjacent doubles.

Each of the 36 paired bodies agreed at zero-based clocks 0 and 1 and first differed at clock 2. Thus 28 of each body’s 30 crib cells were at or beyond paired divergence, with 986 changed glyphs in 1,008 such cells. The final split for each body within its own tree was at clocks **24, 24, 24, 5, 9, 5, 20, 20, 20**, leaving **6, 6, 6, 25, 21, 25, 10, 10, 10** crib cells at or beyond those splits. [Generation and replay](../results/branchcrib_2121_20261130/STAGE0.json)

## Run record

Started at 06:31:32 UTC with a 3.5-hour awake limit. Two workers used 7,900.27 measured CPU seconds across generation and search. The runner verified the frozen P37 source and build hashes and passed only the opaque sheet and cap settings to the engine. A receipt-writing error after the English runs was fixed from the unchanged sealed engine results. Those two timings exclude controller overhead. The engine, inputs and decision rule stayed pinned. The eight synthetic sheets and four replay keys are retained locally with hashes. The harness, freezes and compact receipts are tracked. No Eye input was opened and no proof certificate was generated. [Freeze](../results/branchcrib_2121_20261130/FREEZE.json) · [Correction](../results/branchcrib_2121_20261130/HARNESS_CORRECTION.json) · [Reproduction](../results/branchcrib_2121_20261130/REPRODUCE.md)

NEXT: Compare the frozen reader with and without the true move size on fresh shared-deck sheets to isolate the baseline failure.
