# Reset-first W4 at 360 Finnish

**No readable Finnish appeared.** Giving `rf1913-v1` the exact starting deck still left FA-360 and FB-360 unresolved at the CPU cutoff. FA-480, the positive control, also capped. The oracle gate closed the partial-reset ladder and unknown-reset search. The row search remained a bottleneck with the reset supplied. Whether the rows are uniquely determined remains open. [Oracle decision](../results/resetfirst_1913_20261127/rf1913_STAGE2.json)

| Case | Starting deck supplied | Result | Solver CPU s |
| --- | --- | --- | ---: |
| FA-480 | Planted | Capped, no key | 1,197.991 |
| FA-360 | Planted | Capped, no key | 1,197.115 |
| FB-360 | Planted | Capped, no key | 1,197.173 |
| FA-360 random reset 1 | Uniform random | Proved keyless at first read | 0.001 |
| FA-360 random reset 2 | Uniform random | Proved keyless at first read | 0.001 |
| FA-360 shuffle | Planted FA-360 | Capped, no key | 1,197.158 |

The 120 CPU s pilots projected search throughput. Capped pilots continued in the same solver within a nominal 1,200 CPU s case allowance. The longest pilot took 120.497 CPU s because CaDiCaL polls for termination. The shuffle preserves all 457 supplied and copied reads and changes 469 other glyphs. It uses the FA-360 reset because the shuffle has no separately planted key. Its cap leaves key existence unresolved. [Stage 3 decision](../results/resetfirst_1913_20261127/rf1913_STAGE3.json)

The solver represents a move by its active sites and their permutation. All legal W4 moves are available for each mutable row. The packet fixes row 0 to identity. A shared encrypted prefix shares card paths. The solver constrains supplied and copied reads and adds hidden reads at replay failures. Acceptance requires a legal key, exact replay and at least 1,007 of 1,027 letters correct, with the remaining differences certified by re-encryption. [Frozen rules and code pins](../results/resetfirst_1913_20261127/rf1913_FREEZE.json)

All 18 exhaustive toy comparisons agreed across 344,697 trials, including four keyless cases and an incremental reset-assumption check. Intake verified packet digests and two independent all-nine-message replays. After the decisions, the planted keys for all three oracle packets replayed every message again. [Intake](../results/resetfirst_1913_20261127/rf1913_STAGE0.json) · [Toy checks](../results/resetfirst_1913_20261127/rf1913_STAGE1.json)

The opened feasibility count is **0/2 at 360 and 0/1 at 480**. No supply reached the 3-of-4 criterion, and these trials earn zero owner-gate credit. This synthetic-only run started at 09:28:53 UTC and logged 3,063.4 awake seconds through closeout and 4,789.44 solver CPU seconds. The four source scripts, freeze and compact receipts were kept. The task scratch held 43,193 bytes and was removed after the receipts were written. The deadline bridge rebuild command is in the Stage 1 receipt. [Tracked result](../results/resetfirst_1913_20261127/rf1913_TRACKED_ROW.json) · [Closeout](../results/resetfirst_1913_20261127/rf1913_CLOSEOUT.json)

NEXT: Supply the reset and each row's moved sites on fresh Finnish 360-letter practice decks, then test whether the card permutations can be recovered jointly.
