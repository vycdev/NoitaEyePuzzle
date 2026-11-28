# Separator16 root speed and the rule-shrinking gate

Readable text appeared in the supplied-card practice replays. The optimized
check preserved every tested root result and exceeded the root speed target on
both practice decks. The original three deletion sweeps still cost a median
**2.28 CPU seconds on EN1 and 1.15 on FI1**.
The one-second gate kept the fresh, move-and-support-withheld K24 search closed.
The best unsupplied practice result is K36 with jc1966-v2.
[Timing receipt](../results/fastcheck_1987_20261128/STAGE1.json)

| Deck | Root check, CPU ms | Paired root speedup | Full read, CPU ms | Cold full read, CPU ms | Shrink, CPU s |
| --- | --- | --- | --- | --- | --- |
| EN1 | 16.90 → 2.39 | 7.56× | 65.51 → 41.50 | 65.11 → 48.95 | 2.94 → 2.28 |
| FI1 | 18.84 → 2.61 | 7.57× | 74.40 → 48.17 | 74.07 → 63.38 | 1.52 → 1.15 |

Each time column runs from reference to fc1987. Root medians use the same 2,000
queries per deck, and the speedup is the median of their paired ratios. Full reads
use the true support. The warm figure is the median of nine in-process reads.
The cold figure is one command-line replay. Shrinking uses twenty refuted pilot
proposals per deck and engine with the original probe caps and sweep order.
Across those sweeps, capped deletion probes went from 1,133 to 1,033 on EN1
and from 669 to 685 on FI1. Median paired root speedups on the W4 and
glyph-shuffle controls were 5.09× and 9.75×.
[Published timing protocol](../results/fastcheck_1987_20261128/SPEED_FREEZE.json)

The runner rebuilt all three archived binaries from origin and matched all five
witness-stream hashes. The two true-support reads and the Finnish 12-card read
each recovered 1,027 characters and replayed all nine messages exactly. Two
replay-harness attempts failed while loading the archived wire's companion
grading packet. The repaired harness reran the full intake. On the 40 archived
short checks per practice deck, packet preparation used 76%
of EN1 CPU and 83% of FI1 CPU. Glyph propagation used
21% and 16%. Its forward traversal used about
68% and 72% of the glyph time.
[Intake](../results/fastcheck_1987_20261128/STAGE0.json) ·
[Instrumented profile](../results/fastcheck_1987_20261128/PROFILE_DETAIL.json)

The rewrite uses bit-set work queues in the same event order, with precomputed
glyph and clue indices. A prepared packet reuses its crib and bridge tables
across membership tests that use the space reader as the coordinate origin.
The search state starts fresh on each check. The oracle matched 8,000 root verdicts and
SHA-256 state hashes across EN1, FI1, W4 and glyph shuffle. It hashed the final
state on surviving roots and the state at the first contradiction on rejected
roots. The full-support keys matched byte for byte. Exhaustive enumeration on
12 six-card toys agreed on 212 support checks and all 24 key occurrences.
[Oracle](../results/fastcheck_1987_20261128/ORACLE.json) ·
[Toys](../results/fastcheck_1987_20261128/TOYS.json)

A 48-hour job with two continuously running workers could make roughly
20.4M → 144.6M EN1-like root checks
or 18.3M → 132.6M FI1-like checks.
Charging one root check and one shrink per opening guess gives about
117k → 152k EN1-like guesses and
224k → 301k FI1-like guesses.
These are projections from the medians. Unique openings may need fresh packet
preparation, and any opening that needs several proposals reduces throughput.

UTC start 05:12:21 on November 28, 2026. All checks used synthetic inputs.
The fresh learned search and K18 ladder stayed gated. The retained native
builds, query sets, packets and witnesses support exact replay, and the timing
receipt contains the verified shrink cores.
[Replay](../results/fastcheck_1987_20261128/REPRODUCE.md) ·
[Retained files](../results/fastcheck_1987_20261128/RETAINED.json)

**Next task.** Track which membership facts each root contradiction uses, then check whether those facts alone reproduce the rejection without deletion sweeps.
