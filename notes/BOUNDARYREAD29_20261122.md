# BOUNDARYREAD29 · November 22, 2026 · Step 1619

**Readable synthetic English appeared in the unchanged EN0 replay with 1,018 of 1,027 letters correct. A legal alternative key reproduced all nine messages and certified all nine differences.** The frozen C1 language selector abstained. The boundary arm reached its prefix cap without a key and produced no legal ending in the fallback. The pilot yielded zero qualifying reads in either arm, so the other three pairs and their shuffle checks stayed closed. [Pilot stop](../results/boundaryread29_1619_20261122/PILOT.json) · [Replay audit](../results/boundaryread29_1619_20261122/WITNESS_AUDIT.json)

## EN0 pilot at 770 known letters

| Arm | First verified prefix key | Prefix awake / CPU seconds | Ending awake / CPU seconds | Legal endings | C1 qualifying reads |
| --- | --- | ---: | ---: | ---: | ---: |
| Unchanged | 779.170 s | 779.801 / 771.317 | 119.930 / 119.269, cap | 1 | 0 |
| First hidden glyph | No key by 900 s | 900.152 / 895.583, cap | 120.079 / 119.462, cap | 0 | 0 |

The unchanged arm reproduced step 1610's 396,173-conflict search and the same 1,018-letter grade. It found its legal ending in fixed-key replay, then entered the frozen fallback after C1 abstained. The four-gram score was −2.552 against the −2.460 selection floor. The worst-message score was −5.768 against the English guarded threshold of −3.606. The 120-second search returned no additional legal witness. The boundary arm reached 459,537 prefix conflicts and produced no key, and its ending worker ran the same fallback without key preferences. Both ending phases capped. The timed searches produced zero impossibility proofs. [Unchanged arm](../results/boundaryread29_1619_20261122/ARM_EN0-unchanged.json) · [Boundary arm](../results/boundaryread29_1619_20261122/ARM_EN0-boundary.json)

| Tracked development setting | Known letters | Unchanged qualifying reads | Boundary qualifying reads | Fixed caps per arm | Shuffle outcome |
| --- | ---: | ---: | ---: | --- | --- |
| W4, 29 cards, floor readers, opened step 1605 panel | 770 | 0/1 attempted | 0/1 attempted | 900 s prefix, 120 s ending | 0 triggered, 4 precomputed |

FI1, FI0 and EN1 remained unrun. The paired stage therefore measured zero gains or losses across zero additional pairs. The pilot supplies one prefix-key difference and no qualifying-read difference. This opened synthetic comparison earns zero owner-gate credit. [Research close](../results/boundaryread29_1619_20261122/RESEARCH_CLOSE.json)

## What changed and what the controls proved

The floor layout has 27 reader sites and two unread sites. At the end of each known prefix, a bijective deck contains the first hidden glyph exactly once. The boundary clauses forbid it at both unread sites. When the prefix formula already has the required state, the clauses use that state. Otherwise, for each selected move arc into an unread site, the clauses exclude the glyph from that arc's source before the last known update. The selected arc implements precisely the last move. Repeated observations on the same state share their clauses. A body fully covered by the crib contributes none. On all four full-size packets, the change added 504 clauses and zero variables.

Independent complete-deck enumeration agreed with the two formulas on all six finite cases, across 10,248 baseline and 5,836 boundary key memberships. Two identical observations shared one projected state. A legal four-cycle moved the sought glyph onto a reader, and the complete-body case added zero clauses. In the negative, a fixed key emitted the known prefix and moved the next observed glyph off the reader bank. The unchanged formula accepted that key and the boundary formula proved it impossible. The four archived planted keys passed both formulas and independently replayed 36 full messages and 4,108 glyphs. Each also replayed its 770-letter crop and all nine boundary conditions. [Build and independent checks](../results/boundaryread29_1619_20261122/BUILD.json)

The freeze verified 94 historical pins, the stock 770 exports, the four already released synthetic witnesses, and the same W4 prefix and C1 ending programs. The boundary worker received only the crop and nine first hidden glyphs. The frozen seeds precomputed four comparison packets with each 770-letter crop, all protected positions and each body's glyph counts preserved. The runs used the identical first-key and scoring rule in both arms. [Plan](../results/boundaryread29_1619_20261122/PLAN.md) · [Frozen inputs and schedule](../results/boundaryread29_1619_20261122/FREEZE.json)

## Time and retained evidence

The clock started at 17:13:24 UTC with 127.03 GiB free disk. Research ended after 2,392.913 awake seconds. Nine reaped single-thread children totaled 2,038.689 awake and 2,021.467 CPU seconds, and the controller used 1.644 CPU seconds. Peak child memory was 2.90 GiB. Watchdog polling and reaping can make elapsed process times slightly exceed the caps. Compact receipts retain the replayable move rows, reset, grades and hashes. The temporary packets, outputs and logs were removed. [Timing](../results/boundaryread29_1619_20261122/RESEARCH_CLOSE.json) · [Retention](../results/boundaryread29_1619_20261122/RETENTION.json) · [Reproduction](../results/boundaryread29_1619_20261122/REPRODUCE.md)

NEXT: Screen exact fixed-key replays of the four opened 770-letter roots with the pinned C1 selector and choose a passing positive for a new paired prefix pilot.
