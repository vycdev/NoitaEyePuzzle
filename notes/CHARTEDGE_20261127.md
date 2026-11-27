# Eye chart edges · Step 1888

**The practice pilot fell short of the power bar. The test leaves open whether the Eye charts persist beyond their ends and which move law best describes them.** The Eye flank score stayed closed. No readable text appeared. [Pilot results](../results/chartedge_1888_20261127/PILOT.json)

## Practice results

| Offsets past the conflict | EN L1249 vs free | EN W4 vs free | FI L1249 vs free | FI W4 vs free |
| --- | ---: | ---: | ---: | ---: |
| 1–12 | 0.690 | 0.840 | 0.580 | 0.790 |
| 1–6 | 0.605 | 0.625 | 0.610 | 0.650 |

Each comparison used ten untouched decks per law and language. The frozen gate required all four AUCs to reach 0.80. The predeclared fallback used the same decks with a shorter band. W6's median primary score was 0.00689 in English and 0.01452 in Finnish, compared with free-move medians of 0.00001 and 0.00384. These are pilot scores. The gate kept the main cutoff, hit and false-alarm rates, matched shuffles, Eye odds, and flank-tie export closed. [Per-deck scores](../results/chartedge_1888_20261127/PILOT_CASES.json) · [Independent AUC recount and arm summaries](../results/chartedge_1888_20261127/CLOSEOUT.json)

## Score and replay

The replay rebuilt all 18 windows. The original window ties failed the chart check. Removing `es1884-0587` left 148 passing ties and 918 hard letter-cell classes. In 32 known-key decks, the true chart matched all 6,005 same-letter positions and rejected all 55,019 different-letter positions. The initial replay compared catalogue order with detector order. Sorting the archived coordinates restored exact coordinate comparison before the pilot. [Replay](../results/chartedge_1888_20261127/STAGE0.json)

Each chart used nine-glyph trims on both ends. On each side, a temporary chart located the first forward or inverse conflict. The frozen window chart then scored the positions beyond it. The mask removed pairs touching another trimmed window or either endpoint of the release. Undefined arrows counted as misses. The score averaged the excess over charts sharing neither message, with equal weight per eligible side. [Pilot freeze](../results/chartedge_1888_20261127/PILOT_PROTOCOL.json)

All 80 nine-message decks kept the exact 18 trimmed coordinates, the shared openings, and the 1886 edited E4/E5 passage. Projection to the raw-window copy coordinates changed 167–199 additional letters per deck. Geometry selection took 324 key draws. Across the 720 sides per law, the conflict fell before the nominal raw edge on 157 free, 39 L1249, 47 W4, and 48 W6 sides. The scores describe these geometry-selected practice decks. They establish no Eye move-menu preference.

Started at 01:09:04 UTC. Research and replay used 33.2 measured CPU seconds. The frozen pilot and compact receipts are retained. No flank ties were added and the hard class count remains 918. [Start](../results/chartedge_1888_20261127/START.json) · [Stage checkpoints](../results/chartedge_1888_20261127/CLOCK.jsonl)
