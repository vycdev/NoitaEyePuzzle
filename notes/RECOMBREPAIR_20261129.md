# Separator deck recombination · Step 2078

**The crossover trial stopped at Stage 0.** The known-key practice control read 1,027/1,027 characters and re-encrypted all nine bodies at score zero. The second toy pair failed the cycle decomposition check. Both pilot arms stayed unrun, so the trial gives no estimate of 64-card repair or the chance of passing P22. [Stage 0 receipt](../results/recombrepair_2078_20261129/STAGE0.json)

| Date | Step | Solver and version | Supplied | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-29 | 2078 | Frozen br2061-v1 and the rx2078 preflight build | True deck, full key and site for the round trip. Toy deck pairs for crossover. Pilot would receive glyphs, move, site and a deck with 64 scrambled cards. | 0 planned for the pilot | Known-key replay passed. Crossover preflight stopped on pair 2 of 20. | Four measured awake hours, at most two workers. Planned 1,200 CPU s per sheet per arm. Pilot, gate and extension used 0 CPU s. |

The ledger check searched `notes/IDEAS.md`, `data/research-map.json` and `research-map.html` for crossover and recombination. Steps 1348 and 1372 combined move-row banks under a different cipher family. The check found no earlier Separator deck-cycle comparison.

The rebuilt step 2046 scorer and the br2061-v1 executable matched their frozen hashes. An initial wrapper compilation found an unused entry point in the step 2074 helper. The second compilation reused only the unchanged kick and output functions. On toy pair 2, the parents differed by one swap at positions 3 and 7, and the implementation returned two empty cycles. The inverse lookup was indexed before its vector storage had been sized. The full-size wrapper uses a fixed-size array. Its crossover behavior remains unverified. [Build attempt](../results/recombrepair_2078_20261129/BUILD_ATTEMPT.json) · [Stage 0 receipt](../results/recombrepair_2078_20261129/STAGE0.json)

The run began at 09:28:08 UTC. Stage 0 stopped after 307.255 measured awake seconds, including implementation time. Its CPU accounting was never written because the toy assertion broke before the timing receipt. Neither arm ran on a scrambled practice sheet. P22 stayed unopened, and no controls or Stage 3 sheets were drawn. The task used synthetic inputs only. The ignored directory retains the rebuilt binaries, known-key packet and output, and all 20 toy inputs with the emitted toy output. There are no sealed trial sheets, trial endpoints or best-deck trajectories. [Protocol status](../results/recombrepair_2078_20261129/PROTOCOL.json) · [Retention manifest](../results/recombrepair_2078_20261129/RETAINED.json)

NEXT: Size the inverse lookup for both deck types and pass a fresh Stage 0 crossover check before freezing the 64-card pilot.
