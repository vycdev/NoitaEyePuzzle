# Near-truth deck descent · Step 2059

**Whole-message descent repaired every fresh deck with 8 or 16 wrong cards and all five decks left by step 2058's peel.** It needed four and eight swaps, respectively, on the fresh paired starts. Both fresh rungs read 4/4 with exact nine-body re-encryption. Three of four matched every planted letter at each rung. The fourth named 1,026/1,027 characters correctly under a legal key that reproduced every glyph. [Fresh results](../results/nearrepair_2059_20261129/STAGE2.json)

| Date | Step | Solver and version | Known letters | Result | Budget |
| --- | ---: | --- | ---: | --- | --- |
| 2026-11-29 | 2059 | Supplied-move and supplied-site whole-message descent, nd2059-v1 | 0 | P4 passed, 4/4 exact replays and 3/4 identical plaintexts at both e=8 and e=16. | 600 CPU s per run, two workers, 10,800 awake seconds. Pilot 162.206 CPU s, P4 69.767 CPU s. |

The 2046 scorer and pr2058-v1 rebuilt to their recorded hashes. Two retained decks scored zero and independently re-encrypted 18 bodies. The fixed-site native score matched 240 literal recounts and 48 toy descent paths across 15,156 one-swap evaluations. One 3,403-neighbor full-size sweep took 0.0322 CPU s. [Correctness receipt](../results/nearrepair_2059_20261129/STAGE0.json)

## Pilot and fresh gate

| Arm | New e=8 replay / identical text | New e=16 replay / identical text | Replayed 2058 stalls |
| --- | ---: | ---: | ---: |
| A · Steepest score descent | 4/4 · 2/4 | 4/4 · 2/4 | 5/5 |
| B · A with frozen peel finish | 4/4 · 2/4 | 4/4 · 2/4 | 5/5 |
| C · Two-swap first-break lookahead | 0/4 · 0/4 | 0/4 · 0/4 | 0/5 |

The five archived stalls started 5, 6, 18, 32 and 35 wrong cards away from their planted decks. B never needed its finisher. C reranked the second swap on each intermediate deck. All 13 of its stalls still had a swap that reduced both replay score and distance to truth, so the first-break search was the wall on these starts. The diagnostic gives wrong positions, vote ranks and comparison scores. [Pilot](../results/nearrepair_2059_20261129/STAGE1.json) · [Stall diagnostics](../results/nearrepair_2059_20261129/STAGE1_DIAGNOSTIC.json)

The preliminary pilot grade counted identical plaintext only. The same sealed outputs were then graded by exact nine-body replay with the standing 98% naming and equivalence requirement, without rerunning the solver. A won the frozen tie-break before the fresh draw in commit `93172a74d`. All four true decks read with zero moves. Both random-deck controls and the W4 and matched glyph-shuffle controls yielded zero legal keys. The random starts ended in score minima at 382 and 398. [Initial grading](../results/nearrepair_2059_20261129/INITIAL_EXACT_TEXT_SCREEN.json) · [Protocol](../results/nearrepair_2059_20261129/PROTOCOL.json) · [Fresh seal](../results/nearrepair_2059_20261129/STAGE2_SEAL.json) · [Fresh diagnostics](../results/nearrepair_2059_20261129/STAGE2B.json)

## Larger and scrambled starts

| Wrong cards and corruption | Exact replay | Identical text |
| --- | ---: | ---: |
| 24, paired | 2/2 | 2/2 |
| 32, paired | 2/2 | 1/2 |
| 48, paired | 0/2 | 0/2 |
| 8, scrambled | 2/2 | 1/2 |
| 16, scrambled | 1/2 | 0/2 |

The largest 2/2 rungs were 32 paired and 8 scrambled. At e=48 the two runs ended with 57 and 16 wrong cards and scores of 398 and 114, versus zero for both true decks. The failed 16-card scramble ended with six wrong cards at score 69. Each of the three final decks had no lower-scoring single swap, a local minimum of the score under the allowed move. The extension took 40.663 solver CPU s. [Extension](../results/nearrepair_2059_20261129/STAGE3.json) · [Extension diagnostics](../results/nearrepair_2059_20261129/STAGE3_DIAGNOSTIC.json)

The run began at 02:49:36 UTC. The extension checkpoint arrived after 728.581 awake seconds. Frozen builds, synthetic sheets, input packets, final decks and diagnostic sweeps remain under the ignored task directory. Scratch stayed below 1 GiB. All reads came from synthetic sheets. [Retention](../results/nearrepair_2059_20261129/RETAINED.json)

NEXT: Test whether bounded two-swap lookahead on the whole-message score escapes local minima on fresh 16-card scrambles.
