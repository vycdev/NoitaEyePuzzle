# Can a graded score recover the Separator16 space move? · Step 1979

**The landscape pilot stopped the search.** With the planted move supplied,
both practice decks read all 1,027 characters from the K24 pattern crib.
With the move withheld, the best score separated two-arrow edits in English
but was much weaker in Finnish. Neither deck met the pilot rule, so there
were no random-start searches, K18 attempts, decoder control runs or fresh
plants. [Freeze](../results/moveanneal_1979_20261128/FREEZE.json)

## Landscape

ma1979-v1 compared three scores with both K24 cribs. The first counts
connected forced cells reached by the unmodified cc1976-v1 search, with a
0.12 CPU-second cap and a stop at the first complete key. The second finds
the deepest complete opening clock for which the glyphs can be assigned
distinct reset slots. The selected score counts compatible glyph-return
pairs at one common space site, including pairs of different glyphs read at
space. It uses the opening's known space positions, ordinary-letter equality
pattern and nonadjacent reader rule. Each pair can use its own reset
assignment.

| Pattern glyph-return AUC versus random | EN1 | FI1 |
| --- | ---: | ---: |
| Planted move | 1.000 | 0.900 |
| 2 arrows changed | 0.928 | 0.700 |
| 4 arrows changed | 0.830 | 0.675 |
| 8 arrows changed | 0.6994 | 0.625 |
| 12 arrows changed | 0.624 | 0.525 |
| 16 arrows changed | 0.578 | 0.600 |
| Pooled through 4 arrows | 0.882 | 0.693 |

The rule required pooled AUC ≥0.90, eight-arrow AUC ≥0.70 and nonincreasing
mean scores on both decks. English means declined at every distance.
Finnish means rose from 174.25 at 12 arrows to 174.40 at 16, and 8 of 40
random Finnish moves tied the planted score. The exact pattern search was
flat at zero across all 280 edited and random plant evaluations. The
spaces-only return score was flat across all 141 Finnish evaluations.

The pilot scored one planted move, 20 distinct legal moves at each
nonzero tested distance, and 40 random legal moves per panel. Any change
to a permutation requires at least two arrows. The edit sampler stratifies
attempts by support replacements. The selected pattern evaluations averaged
0.0089 CPU seconds for English and 0.0072 for Finnish, with a 0.0361-second
rounded-up maximum on the plants. All eight panels used 15.93 CPU seconds
across 1,128 evaluations. [Scores, timings and candidates](../results/moveanneal_1979_20261128/STAGE2.json) ·
[Candidate CSV](../results/moveanneal_1979_20261128/PILOT.csv)

Both W4 controls fell below the curve thresholds and emitted zero keys
across both cribs. The foreign reference ranked at AUC 0.113 on English W4
and 0.838 on Finnish W4. The Finnish W4 near pool scored 0.728, higher
than its Separator16 counterpart. A weak near-move preference can therefore
appear even on the mismatched deck.

## Replay

The supplied-move intake recovered EN1 in 0.059 CPU seconds with cc1976-v1
and 1.508 with sf1965-v1. The archived witness hashes matched at one and 56
nodes respectively. Across 16 toys, the planted moves maximized all scores
and recovered the full texts with both cribs. The pilot emitted three
keys, all at distance zero. EN1 spaces, EN1 pattern and FI1 pattern read
in 0.059, 0.035 and 0.032 exact-search CPU seconds. Every emitted key was
replayed. The independent audit checked 32 return counts and 168 AUCs.
All data were synthetic. About 0.64 MiB of local replay files remains.
[Intake](../results/moveanneal_1979_20261128/STAGE0.json) ·
[Toys](../results/moveanneal_1979_20261128/STAGE1.json) ·
[Audit](../results/moveanneal_1979_20261128/AUDIT.json) ·
[Reproduction](../results/moveanneal_1979_20261128/REPRODUCE.md)

NEXT: Use repeated space glyphs to constrain the move's support directly and measure support recovery on fresh synthetic Separator16 decks.
