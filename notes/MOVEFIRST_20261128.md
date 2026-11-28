# Move first with supplied spaces · Step 2023

**The move-first search failed to recover the Finnish moves.** The planted move passed the bank check on all four archived sheets, but the search reached 270 CPU seconds per sheet without emitting a complete move. Supplying the move let the deck search with early full-body checks recover both Finnish decks exactly. The G1 rank requirement failed, closing the fresh pilot and panel. [Pilot](../results/movefirst_2023_20261128/STAGE1.json)

| Archived sheet | True move size | Supplied decisions | Complete moves seen at each size 2–35 | Deck swaps with move supplied, prefix / full-body checks | Full-body deck CPU s |
| --- | ---: | ---: | --- | --- | ---: |
| English 2 | 16 | 548 | 0, no rank | 0 / 0 | 0.010 |
| English size 11 | 11 | 421 | 0, no rank | 0 / 0 | 0.009 |
| Finnish 1 | 16 | 472 | 0, no rank | 2 provisional / 0 | 2.838 |
| Finnish 2 | 16 | 407 | 0, no rank | 2 provisional / 0 | 1.682 |

The four move searches visited 40,022,404 nodes. The observed counts are lower bounds and the true ranks are unresolved. Separate searches exhausted sizes 2 and 3 on both English sheets and found zero candidates. Both Finnish low-size searches reached their caps. All four full-body deck controls recovered the exact deck and re-encrypted nine bodies using the archived reader names. [Auxiliary checks](../results/movefirst_2023_20261128/STAGE1_AUX.json) · [Audit](../results/movefirst_2023_20261128/AUDIT.json)

## What the bank added

A glyph read at a supplied space is pinned to reader zero. The search follows pinned glyphs forward and backward as it assigns move arrows. It rejects conflicting reset slots, violations of known space decisions, and required read sites that cannot fit one bank of 27 separated readers with the no-double rule. A literal coordinate-deck audit agreed on all 1,428 probes. The 1,420 sampled wrong moves included eight draws at every size and 83 two-arrow changes per sheet. All failed, at median depths of 10, 16, 16 and 21 assigned arrows in table order. Holding the planted pinned trajectories and the no-double arrow fixed determined all 83 arrows on each archive. [Probe audit](../results/movefirst_2023_20261128/AUDIT.json) · [Arrow coverage](../results/movefirst_2023_20261128/STAGE1_TAILS.json)

Both Finnish sheets begin every body with a space, giving each just one distinct first-space anchor. They had 54 and 42 pinned reads immediately beside supplied spaces, compared with 150 and 95 in English. The old anchor check passed 13 and 6 of the 83 respective two-arrow changes, and the bank rejected all 19. Step 2019 logged zero-conflict proposals but reached no Finnish deck leaves. Its selected provisional moves were sizes 35 and 33 with 45/83 and 40/83 arrows correct. The new bank rejected those rows at depths 13 and 2. The old logs leave open whether the search ever visited the exact moves. [Step 2019](SPACEDECK_20261128.md) · [Pilot](../results/movefirst_2023_20261128/STAGE1.json)

## Replay and closeout

All three archived executables rebuilt byte for byte. The English size-11 rerun recovered its exact deck and move in 358.04 CPU seconds and the archived reader key replayed 1,027/1,027 characters. Both readers replayed the supplied-key Finnish sheet. Exhaustive toy checks agreed on 2,640,080 move rows over 20 cases with leading spaces. The pilot and independent audits used 1,234.22 CPU seconds. The awake clock started at 16:45:34 UTC and the pilot closed at 1,826.657 seconds. The move-first pipeline yielded no new readable text, and G1 gated all fresh plants, controls and Eye pricing. About 19.1 MiB of builds, packets, outputs and exact supplied-move decks are retained. [Intake](../results/movefirst_2023_20261128/STAGE0.json) · [Gates](../results/movefirst_2023_20261128/GATES.json) · [Retention](../results/movefirst_2023_20261128/RETAINED.json)

NEXT: Propagate possible read sites through entire unpinned intervals before branching on move arrows, then test the move ranks on fresh Finnish sheets with leading spaces.
