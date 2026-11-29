# Separator deck crossover at 64 wrong cards

**The pilot read 0 of 6 sheets with crossover and 0 of 6 with independent restarts.** Crossover lowered the final score on all six sheets, but none yielded a legal full replay. The four fresh P22 sheets and their controls stayed undrawn under the frozen pilot rule. The known-key preflight read all nine practice bodies. [Pilot grade](../results/recombrepair_2079_20261129/STAGE1.json)

| Date | Step | Solver and version | Supplied | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-29 | 2079 | rx2079-v1 crossover and independent frozen br2061-v1 K restarts | Nine synthetic glyph bodies, move, space site and an unmarked deck with 64 scrambled cards | 0 | 0/6 exact and 0/6 certified at 98% for each arm. P22 undrawn. | 1,200 CPU s per sheet per arm, two workers. 14,399.744 pilot CPU s. Four measured awake hours. |

Stage 0 rebuilt the step 2046 scorer and br2061-v1 to their frozen hashes. A supplied-key round trip read 1,027/1,027 characters and re-encrypted all nine bodies at (S=0). The shared bounds-checked crossover passed 20 toy pairs, four edge cases and 20 full-size stalled-deck pairs, with 2,166 child checks against independent replay. The first full-size sampling attempt yielded too few distinct start endpoints on one dev sheet because three runs converged to the same deck. The recheck sampled independent scrambles for the short runs and completed all the required checks. The core checks used 111.480 CPU s across both attempts. Step 2078's ledger check still holds. Steps 1348 and 1372 combined bank rows in a different family, and step 2078 stopped before attempting a Separator pilot. [Stage 0](../results/recombrepair_2079_20261129/STAGE0.json) · [Sampling receipt](../results/recombrepair_2079_20261129/STAGE0_SAMPLING.json)

Both arms used 12-CPU-second runs from identical inputs and seed streams. Crossover started with eight independent runs, then mixed the cycles of pairs of decks and kept distinct improvements. Of 413 mixed children, 16 scored strictly below both parents before descent and 127 did so after descent. Another 139 pair draws lacked a proper mixture and fell back to an independent restart. Mean pairwise card distance fell from 15.4–36.7 positions after the eighth run to 7.5–16.0 at the end. That distance stayed below half its round-eight value from 288 CPU s on b24-fi2 and 384 CPU s on b48-fi1. The other four reached that point in the last 156 CPU s. The final populations agreed on 48–68 of 83 positions. Crossover ended with fewer wrong cards than the baseline on three sheets and more on three. [Frozen protocol](../results/recombrepair_2079_20261129/PROTOCOL.json) · [Seal](../results/recombrepair_2079_20261129/STAGE1_SEAL.json)

| Practice sheet | Crossover wrong / score | Independent wrong / score | Mixed children beating both parents after descent |
| --- | ---: | ---: | ---: |
| b24-en1 | 54 / 298 | 61 / 339 | 35 |
| b24-en2 | 60 / 305 | 62 / 339 | 23 |
| b24-fi1 | 70 / 356 | 66 / 387 | 22 |
| b24-fi2 | 67 / 342 | 65 / 348 | 9 |
| b48-en1 | 67 / 323 | 63 / 337 | 20 |
| b48-fi1 | 73 / 336 | 75 / 345 | 18 |

The run started at 09:38:41 UTC. The pilot finished after 7,897.630 awake seconds. P22 and Stage 3 each used zero CPU seconds. The retained files include the frozen build, evaluator sheets, sealed native outputs, final decks and all twelve best-member trajectories. The run used synthetic data exclusively. [Retention manifest](../results/recombrepair_2079_20261129/RETAINED.json)

NEXT: Measure score barriers along truth-directed swap paths from the six retained crossover stalls.
