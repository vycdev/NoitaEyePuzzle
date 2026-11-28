# Can membership branching recover the Separator16 space move?

**It read Finnish with 12 touched cards supplied.** At K24 the Finnish
witness matched all 1,027 characters after one renaming and re-encrypted all
nine messages. Both eight-card runs capped without a key, so the pilot
stopped at the handoff rule. The unsupplied K24 run, controls, K18,
fresh plants and spaces-only diagnostic stayed gated. [Ladder](../results/supportbranch_1982_20261128/STAGE1.json)

| Touched cards supplied | EN1 | FI1 |
| --- | --- | --- |
| 12 | Capped · 600.000 CPU s · 24,205 nodes | Exact read · 1.959 CPU s · 89 nodes |
| 8 | Capped · 600.001 CPU s · 33,386 nodes | Capped · 600.001 CPU s · 19,204 nodes |
| 4 | Capped · 600.001 CPU s · 32,010 nodes | Capped · 600.002 CPU s · 10,277 nodes |

All 40 full wrong supports exhausted at the root. Each eight-member wrong
probe supplied seven true cards and one replacement, with every other card
free. Both capped at 120 CPU seconds without an exhaustion proof.
Glyph-path propagation used 92–97% of the CPU time on the six ladder
cases. [Refutation profile](../results/supportbranch_1982_20261128/PROFILE.json)

| K24 deck | One replacement, 10 supports | Two replacements, 10 supports | Eight-member probe |
| --- | --- | --- | --- |
| EN1 | 17.9–23.5 CPU ms | 18.3–21.8 CPU ms | Capped · 6,589 nodes |
| FI1 | 17.4–38.0 CPU ms | 17.4–21.1 CPU ms | Capped · 3,198 nodes |

sb1982-v1 fixes out-cards and keeps exactly 16 in-cards. It uses step
1981's exact relative reader offsets to test one-space glyph comparisons
jointly for each selected component pair, deriving forced membership and
common arrows. The ranker's floating-point scores only order branches.
The solver probes space sites, visits the smallest remaining support
counts first, then picks a card by support demands, relative score and
path touches. It tries in before out. Contradictions prune a subtree.
It uses no cross-branch learned clauses and continues with the existing
arrow and suffix search once membership is fixed.
[Freeze](../results/supportbranch_1982_20261128/PILOT_FREEZE.json)

The rebuilt step 1981 executable differed in binary hash. Both K24
witness hashes and the empty four-replacement control stream matched the
archive. Twelve six-card decks gave 48 exhaustive oracle comparisons
and 621 independently replayed keys across arms. The pilot finished at
03:41:39 UTC, 43.34 measured awake minutes after the 02:58:19 start.
[Replay](../results/supportbranch_1982_20261128/STAGE0.json) ·
[Oracle](../results/supportbranch_1982_20261128/TOYS.json) ·
[Retained files](../results/supportbranch_1982_20261128/RETAINED.json)
