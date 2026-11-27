# Learning the moved sets with the starting deck withheld · Step 1925

**Readable Finnish appeared on the synthetic packets.** The learning search matched the original at **8 mutable rows free** and did not extend the 120-second ladder. The successful pilot witnesses matched the planted free moved sets 0/7 at k=1, 0/8 at k=2.

| Extra withheld k | Mutable rows free | Original dw1923-v1 | Original arc trials | Learning ls1925-v1 |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 6 | 1,021/1,027 in 0.026s | 2,197 | — |
| 1 | 7 | 1,021/1,027 in 0.017s | 1,468 | 1,025/1,027 in 0.567s |
| 2 | 8 | 1,020/1,027 in 0.015s | 5,108 | 1,025/1,027 in 0.539s |
| 4 | 10 | capped in 120.001s | 150,577,212 | capped in 120.358s |
| 7 | 13 | capped in 120.001s | 162,772,339 | capped in 120.062s |
| 10 | 16 | — | — | capped in 120.332s |
| 13 | 19 | — | — | capped in 120.369s |

These are FA-360 results at 120 process CPU seconds per run. Reported times include final output, which accounts for small overruns on the learning caps. The frozen frequency order withholds the least frequent of the original 20 supplied rows first. The k=7 wires use the same 13 supplied rows as step 1921. All cases withhold all starting cards and supply the read sites. There are 26 mutable rows plus fixed identity row zero. The requested count of seven free at the starting rung therefore represents six mutable rows. The packet's 360 added clues are in addition to 97 opening clues for FA and 125 for FB. [Baseline](../results/learnfree_1925_20261127/ls1925_STAGE0.json) · [Pilot](../results/learnfree_1925_20261127/ls1925_STAGE2.json) · [Row and clue counts](../results/learnfree_1925_20261127/ls1925_SCOPE_ACCOUNTING.json)

**One-row ambiguity.** Row 2 is absent from a sealed FA-360 reading when every other moved set is supplied. Replacing it with identity or a cycle on any two, three, or four selected positions leaves all nine messages intact. Exhaustive enumeration certified **1,932,905/1,932,905** consistent sets in 6.853 CPU seconds, with endpoint replays across the four sizes. This exact construction replaced the planned repeated native searches. The six ladder runs used their original frozen settings. [Ambiguity](../results/learnfree_1925_20261127/ls1925_AMBIGUITY_PROOF.json)

The engine traces a glyph backward to its starting slot and records which row and late plaintext choices justify each binding. It branches on a whole moved set when a free row first constrains a trace, prioritizing the watched row with the fewest remaining candidate sets by a relaxed count. An exhausted branch resolves through its alternatives. A conflict that omits the latest choice jumps past it. Conflicts containing only moved-set and row-move choices can be kept and reused. None of the 262,156 retained pilot clauses excluded the planted rows. The solver caps the retained table at 65,536 clauses per run.

The full-size replay panel read 5/5. The original top-20 replays gave FA 1,021/1,027 in 0.026 CPU seconds and FB 1,027/1,027 in 0.019. The new FA replay gave 1,025 with two replay-equivalent differences, and FB gave 1,027. All readings reproduced all nine messages and matched all 83 starting cards. Exhaustive agreement covered 80 toy decks, 482,198 candidate tables, 460 complete keys, 18 keyless decks and 32 ambiguous decks. [Replay checks](../results/learnfree_1925_20261127/ls1925_REPLAYS.json) · [Toy checks](../results/learnfree_1925_20261127/ls1925_TOYS.json)

The pilot gate stayed closed. The 1,200-second cases, shuffle, wrong-set control, and all-free stretch were gated. These reused synthetic plants give zero owner-gate credit. [Freeze](../results/learnfree_1925_20261127/ls1925_FREEZE.json)

| UTC date | Step | Solver | Version | Rows free | Known letters | Result | Budget |
| --- | ---: | --- | --- | --- | --- | --- | --- |
| 2026-11-27 | 1925 | Lazy W4 card trace | ls1925-v1 | 8 mutable (9 nominal) | 360 + openings | FA-360 1,025/1,027, no gain over the original | 120 CPU s per rung, 3 h awake limit |

Started at 12:38:29 UTC and froze at commit `348d17ffcb` before the pilot. The local 1923 copies matched the archived pins. Lane 2's archived shuffle was available and its reset-first directory was absent. Folded the two requested pending ledger files. The frozen source, binary, inputs and sealed witnesses remain under the ignored task directory, totaling 27.1 MiB at closeout. [Retention](../results/learnfree_1925_20261127/ls1925_RETENTION.json)

NEXT: Isolate one row that occurs in the FA-360 clues, starting with row 6, and count its exact moved-set alternatives with the other sets supplied.
