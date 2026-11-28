# Can copied passages reveal the Separator16 space move?

**Both searches capped with zero verified moves, even with every space position and all 18 verified copy windows supplied.** The total number of fitting moves remains unresolved. With the planted move supplied, the earlier depth-first solver read all 1,027 characters on both copied practice decks from 12 opening characters per message. [Move search](../results/movewindow_1977_20261128/RUNG_A.json) · [Intake](../results/movewindow_1977_20261128/STAGE0.json)

| Test | English | Finnish |
| --- | --- | --- |
| Supplied-move intake, 39 distinct opening cells | 1,027/1,027, first key in 0.247 CPU s | 1,027/1,027, first key in 246.164 CPU s |
| A, verified windows and all space positions | 0 verified classes, capped in 1,200.23 CPU s | 0 verified classes, capped in 1,205.09 CPU s |
| B, verified windows and first 24 space flags | Gated out | Gated out |
| C, detector windows and first 24 space flags | Gated out | Gated out |

The uncopied English intake reproduced 56 nodes and the archived witness hash. The two copied decks matched the frozen detector's 17 windows each, and the planted geometry gave 365 distinct aligned pairs per deck. Both supplied-move reads independently re-encrypted all nine messages. The Finnish intake kept searching after its first read and stopped at the 20-minute awake cutoff. Full witness replay and compression finished 16.75 seconds later. [Ceiling check](../results/movewindow_1977_20261128/STAGE0_CEILING.json) · [Intake details](../results/movewindow_1977_20261128/STAGE0.json)

At each aligned pair the solver requires the two observed glyphs to come from the same reader site. The entry decks then predict one fixed relabelling throughout that copied segment. The model reads before advancing, applies the same 16-card pull after every space, resets each body, and enforces a cyclically nonadjacent reader bank. A class is a full move with space fixed at site zero to remove the shared rotation. Reset labels, reader sites and unknown space positions are existential. The move phase uses glyph values only inside selected windows. The detector rung is built to minimize dropped four-cell segments globally. [Freeze](../results/movewindow_1977_20261128/FREEZE.json)

The build matched brute force in 144 comparisons across 24 toy decks at zero, one and three windows, with space positions supplied and withheld. Eight glyph renamings preserved the move sets, and eight contaminated toys matched the exact minimum-drop result. The independent native checker matched 19,836 fixed-move tests. After A was sealed, that checker verified both planted moves against every window and rejected 1,296 nearby legal variants per deck with reset and readers free. No arrow was shown to vary in that neighborhood. Global arrow freedom remains unresolved. [Toy validation](../results/movewindow_1977_20261128/STAGE1.json) · [Arrow checks](../results/movewindow_1977_20261128/A_ANATOMY.json)

The final solver batches exceeded the 1,200 CPU-second targets by 0.23 and 5.09 seconds and yielded zero moves. The frozen stop closed candidate hand-offs, all eight controls, and the four fresh plants and four shuffles. The run started at 01:09:09 UTC and completed the arrow checks after 41.05 awake minutes. About 100 MiB of ignored files remains, including the two solver binaries, frozen packets, intake witnesses and the two diagnostic move witnesses. All trials used synthetic practice glyphs. [Tracked row](../results/movewindow_1977_20261128/TRACKED_ROW.json) · [Retention](../results/movewindow_1977_20261128/RETAINED.json) · [Reproduction](../results/movewindow_1977_20261128/REPRODUCE.md)

NEXT: Build and test direct reverse-path constraints from repeated glyphs at known spaces to narrow the move before the full search.
