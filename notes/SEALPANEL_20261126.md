# Sealed 840-letter panel, step 1820

**The panel missed the three-read threshold.** Two of four plants yielded readable synthetic text, one English and one Finnish. Both returned keys replayed all nine messages exactly. The other plants yielded no key, so at most two could qualify. The matched shuffle was proved keyless by a same-glyph, different-reader contradiction at the common reset path. [Sealed decisions](../results/freesite7_1817_20261126/STAGE5_SEALED.json) · [Tracked result](../results/sealpanel_1820_20261126/TRACKED_ROW.json)

| Case | Correct letters of 1,027 | Reader CPU s | Release alternatives tried | Decision |
| --- | ---: | ---: | ---: | --- |
| English 0 | Ungraded | 149.94 | 0 | Legal key, no cap |
| Finnish 0 | No key | 884.92 | 6 | Alternatives exhausted, no CPU cap |
| English 1 | No key | 1,498.72 | 4 | CPU cap |
| Finnish 1 | Ungraded | 51.77 | 0 | Legal key, no cap |
| Matched shuffle | N/A | 8.54 | 0 | Proved keyless, no cap |

The run started at 07:24:00 UTC on November 26. The five packets and 15 native assets matched their size and SHA-256 pins. A regenerated known-key deck replayed 1,027 letters across nine messages in both directions. The unchanged reader ran serially with 27 sites withheld, 840 supplied letters and 1,500 reader CPU seconds per case. The seal on origin matched the local file byte for byte at 08:28:06 UTC. [Copy pins](../results/sealpanel_1820_20261126/INPUT_PINS.json) · [Round trip](../results/sealpanel_1820_20261126/ROUND_TRIP.json) · [Origin seal](../results/sealpanel_1820_20261126/ORIGIN_SEAL.json)

The frozen handoff places grading in lane 2. Step 1820 directed grading in lane 3 to keep it beside the solver outputs. The sandbox returned `EPERM` when lifting the first lane 2 answer file's mode, so the frozen grader never started. All five vault files remained mode `000`. Exact letter counts and the ranks of released wrong pins await the lane 2 grader. The ignored decision inputs, outputs and witnesses are retained for that handoff. The five copied masked packets are slated for removal after push. No vault copies were made, and the ignored working set was about 112 MiB. This was a synthetic panel with zero Eye recovery-gate credit. [Vault handoff](../results/sealpanel_1820_20261126/VAULT_HANDOFF.json)
