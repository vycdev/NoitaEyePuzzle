The K24 equality pattern and 12 supplied touched cards let the solver read the Finnish practice deck end to end. Both decks reached the CPU cap with eight cards supplied, and all 40 wrong full supports exhausted at the root.

| Date | Step | Tier | Idea | Outcome | Evidence |
| --- | --- | --- | --- | --- | --- |
| 2026-11-28 | 1982 | 1 | Branch on whether each card belongs to the Separator16 space move, using exact one-space glyph constraints and the prior arrow propagation. | All 40 wrong full supports exhausted in one node each. Both eight-member wrong probes capped. FI1 read 1,027/1,027 and re-encrypted 9/9 with 12 in-cards, and the other five ladder cases capped keyless. | [Report](../SUPPORTBRANCH_20261128.md) |

| Date | Step | Solver | Family version | Crib and K | Result | Budget |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-11-28 | 1982 | sb1982-v1 | Separator16 with partly supplied space-move support | Equality pattern at K24, 107 distinct tree cells per deck | FI1 read at 12 supplied in-cards in 1.959 CPU s and 89 nodes. EN1 at 12 and both decks at eight and four capped without a key. The unsupplied stage was gated out. | 600 CPU s per ladder case, 120 per refutation probe, two workers. |
