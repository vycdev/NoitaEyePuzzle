# Frontier-first English W4 finish · Step 1926

**EN1-600 capped without a full key when the starting deck and moved positions were withheld.** The four-row prefix recovered all 83 starting cards and 22 correct moves with 515/516 letters and exact glyph replay. The finish tested 8.95 billion moves, reached four of the five free rows, and used 1,455.842 of the allotted 1,500 solver CPU seconds. The unused 44.158 seconds were reserved for the final reader handoff. [Frozen English run](../results/frontierfirst_1926_20261127/ff1926_FROZEN_EN1-600.json) · [Prefix grade](../results/frontierfirst_1926_20261127/ff1926_EN_PREFIX_GRADE.json)

## Why four free rows were expensive

The two-row English oracle read 1,025/1,027 in 0.061 CPU seconds. At four rows, the instrumented reader matched all 662 anchored routes and capped after 456,383,641 arc trials in 600 CPU seconds. Message nine accounted for 94.5% of trials. Row 23 had no supplied occurrence, and rows 16 and 25 had one each. The chronological search reached the withheld suffix with little evidence about those moves. The seven-free-row Finnish runs used 2,197 and 200 arc trials with the 20 frequent moved sets supplied. The comparison depends on the packets, supplied sets, and engines. [Intake](../results/frontierfirst_1926_20261127/ff1926_STAGE0_VERIFIED.json) · [Arc counters](../results/frontierfirst_1926_20261127/ff1926_STAGE0.json) · [Finnish benchmark](DECKWITHHELD_20261127.md)

## Pilot gate

An exact deck state determines the next letter. After a candidate move, the search checks up to 128 ticks or 96 withheld reads, stopping at a different free row. It intersects the constraints across messages and recomputes each frontier after binding the row with the fewest candidates. Row 21's initial anchor is an inferred letter in message 8, seven ticks before its archived cutoff. [Frozen pilot rule](../results/frontierfirst_1926_20261127/ff1926_STAGE1_RULE.json)

| Row (zero-based) | Starting candidates | First reduction by message | Final candidates | CPU s |
| --- | ---: | --- | ---: | ---: |
| 9 | 16,725,746 | 1 → 2 | 2 | 1.629 |
| 16 | 16,725,746 | 7 → 220 | 220 | 2.960 |
| 21 | 16,725,746 | 8 → 14,029,629 | 14,029,629 | 5.022 |
| 23 | 16,725,746 | No initial anchor | 16,725,746 | <0.001 |
| 25 | 16,725,746 | 9 → 91,323 | 91,323 | 6.804 |

All five planted moves survived. Their initial product was 9.43 × 10²¹. With the oracle reset and retained moved sets, the winning branch bound rows 9, 21, 16, 25, 23 with 2, 1, 206, 19,017, 93 conditional candidates, respectively. It read 1,022/1,027 in 20.795 CPU seconds including 0.020 seconds for the unchanged reader. Full replay certified all five differences. The 120-second read opened the next stage. [Per-message counts and replay key](../results/frontierfirst_1926_20261127/ff1926_STAGE1.json)

## Frozen panel

All 24 exhaustive toy comparisons agreed across 3,870 tuples. The hidden dropped-letter fixture exhausted three cutoffs without a key. Both Finnish build checks read, and the freeze reached origin before the panel. [Toy checks](../results/frontierfirst_1926_20261127/ff1926_STAGE2_TOYS.json) · [Freeze and push](../results/frontierfirst_1926_20261127/ff1926_FREEZE_PUSHED.json)

On both row 9 branches, the supplied reads force 30 positions to stay fixed in row 21, allowing up to 2,683,656 moves before checking withheld reads. [Row 21 diagnostic](../results/frontierfirst_1926_20261127/ff1926_AFTER_ROW9_DIAGNOSTIC.json)

| Case | Cutoff d | Correct letters / equivalent differences | Total CPU s | Menu / backbone / sets / finish CPU s |
| --- | ---: | --- | ---: | --- |
| EN1-600 | 4 | Capped, no full key | 1,455.842 | 5.804 / 5.057 / 17.222 / 1,427.760 |
| FA-480 | 2 | 1,026/1,027 · 1 | 59.833 | 19.454 / 35.545 / 4.814 / 0.020 |
| FB-480 | 2 | 1,020/1,027 · 7 | 399.705 | 41.710 / 352.257 / 5.720 / 0.020 |
| FA-360 | 2, 4, 6 | Keyless prefix menus | 2.446 | Menu only |
| Archived FA shuffle | 2, 4, 6 | Keyless prefix menus · 356 glyphs changed | 16.342 | Menu only |
| EN shuffle | 2, 4, 6 | Keyless prefix menus · 194 glyphs changed | 12.335 | Menu only |

Both Finnish 480-letter prefixes covered all nine messages. FB's inherited SAT backbone check polled between conflict batches and exceeded its nominal 300 CPU-second sublimit. Its full key independently replayed every glyph. All FA-360 cutoffs failed on known-prefix glyph routes and retained all 16 previously identified missing menu rows. Both shuffles terminated within the same case budget. [Panel and grades](../results/frontierfirst_1926_20261127/ff1926_STAGE3.json) · [Control audit](../results/frontierfirst_1926_20261127/ff1926_CONTROLS_AND_STRETCH.json)

The run began at 12:48:36 UTC. All six frozen cases finished by 3,334.011 awake seconds. The frozen source, compact replay keys, and receipts are committed. The exact move sets, wires, and full witnesses remain in 277 MiB of ignored local storage. [Retention](../results/frontierfirst_1926_20261127/ff1926_RETENTION.json)

| UTC date · step | Solver and supplied inputs | Tracked result | Budget |
| --- | --- | --- | --- |
| 2026-11-27 · 1926 | ff1926-v1, sites and known letters with copy supplies | EN1-600 0/1, Finnish 480 2/2, shuffles 0/2 keys. Opened synthetic cases, zero owner-gate credit. | 1,500 CPU s per case |

NEXT: Cache and incrementally filter the surviving move sets when a branch exposes a new exact state, starting with English row 21.
