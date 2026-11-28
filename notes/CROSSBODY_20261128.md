# Opening-tree clauses in Separator16 · Step 1978

**Both solvers capped on both practice decks at 24 cells. Extending the baseline to 3,600 CPU seconds per deck yielded zero reads and only one additional fixed reader site after the first sample. A 48-hour job at 24 or 18 cells is unwarranted under this encoding.**

The 36-cell Finnish replay recovered all 1,027 characters in 31.21 CPU seconds, re-encrypted all nine messages and matched the archived witness byte for byte. Both archived pilots already match the same 2-, 5-, 9-, 20- and 24-cell fork depths in plaintext and ciphertext. [Intake](../results/crossbody_1978_20261128/STAGE0.json)

**Why the clauses preserve every legal key.** (a) A body starts from the same reset deck as every other body. The clock and the prior space flags determine the sequence of advances and moves, so equal histories imply equal decks. Within one permutation, two reads select the same site exactly when their glyphs agree. (b) At a space, the emitted card advances from site 0 to site −1 modulo 83. The shared move sends it to one common destination across all histories. At a later read with no intervening space, the destination minus the number of intervening advances is the unique site of that glyph. The clause enforces this for repeat observations within one deck turn and excludes other glyphs from the same site at the first four following reads. (c) Project (a) onto site 0. Equal glyphs require matching space flags. Different glyphs forbid two spaces under the same history. [Freeze](../results/crossbody_1978_20261128/FREEZE.json)

**Validation.** Twenty-four shared-opening toys had 712 legal keys and 276 replay classes in total. Exhaustive physical replay matched the full key and class sets with all families off, each family alone and all three together. The planted keys survived all eight full-size checks at 36, 24, 18 and 12 cells. With all families off, the Finnish 36-cell run returned the same witness as the archive. [Toy enumeration](../results/crossbody_1978_20261128/TOYS.json) · [Full-size checks](../results/crossbody_1978_20261128/STAGE1_VALIDATION.json)

The information check supplied the complete planted space masks only for counting. It counted distinct cells in separate ciphertext branches and recorded equality links separately. At 24, English compared 9 cells with 0 equality ties, and Finnish compared 27 cells with 6 equality ties. At 12, the counts were 29 and 53 compared, with 4 and 8 equality ties respectively. The timed runs received only the crib's spaces and equality pattern. [Information check](../results/crossbody_1978_20261128/STAGE2.json)

| Opening cells per message | v1 English | v1 Finnish | v2 English | v2 Finnish |
| --- | --- | --- | --- | --- |
| 24 | capped, 901.22 CPU s | capped, 901.16 CPU s | capped, 901.20 CPU s | capped, 901.25 CPU s |
| 18 | — | — | — | — |
| 12 | — | — | — | — |

The 24-cell ladder used 107 distinct opening-tree cells and a 900 CPU-second limit per case. The table reports whole-process CPU use collected after each limit signal. [24-cell receipts](../results/crossbody_1978_20261128/K24.json)

The longer run used v2 on both decks. The frozen comparison ranked prefix keys at 56, 36 and 24 cells, then root-bound reader sites and conflicts per CPU second, summed across both pilots. The tuples were v1 [0, 0, 0, 16, 1228.750724], v2 [0, 0, 0, 16, 1791.114618]. [Selection](../results/crossbody_1978_20261128/STAGE5_SELECTION.json)

| Deck | Result | Bound readers, first to last | Conflicts, first to last | Retained learned clauses, first to last |
| --- | --- | --- | --- | --- |
| EN1 | capped, 3,603.94 CPU s | 3 → 3 | 171,306 → 2,116,309 | 53,893 → 324,474 |
| FI1 | capped, 3,603.27 CPU s | 10 → 11 | 202,471 → 1,387,831 | 51,069 → 2,279,064 |

English stayed at three bound readers and 1,749 site choices throughout the sampled full-horizon search.

Finnish added one bound reader by the 600-second sample, then held at eleven. Remaining site choices fell from 861 to 754. All nine tentative candidates failed the full move constraints.

The diagnostic receipt contains the 300-CPU-second checkpoints and the near-cap sample. A cap leaves the deck unresolved. [Diagnostic](../results/crossbody_1978_20261128/STAGE5.json)

The short-crib read requirement closed the 18- and 12-cell rungs, individual-family runs, eight controls, class counts and four fresh cases.

The run began November 28 at 01:57:19 UTC. The timed stages ended after 102.3 awake minutes. It used only synthetic practice packets. The local build, frozen packets, logs and replay witnesses are retained under the step's ignored generated directory. [Clock](../results/crossbody_1978_20261128/START.json) · [Replay](../results/crossbody_1978_20261128/REPRODUCE.md)

NEXT: Split the 24-cell practice search by the space card’s landing site and test whether that fixes more reader sites.
