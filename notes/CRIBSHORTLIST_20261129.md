# Can a short screen make full opening-guess reads affordable?

**The recorded banks passed the price rule, and the full reader failed
the practice test.** No readable text appeared. The estimated
90th-percentile shortlist contained two openings, including the true
one, against a limit of eight. [Census](../results/cribshortlist_2093_20261129/STAGE1.json)

## How many guesses are close?

One edit changes a shared opening cell under step 2089's token replacement
rules. A pair qualifies in either legal direction. Counts below are
median / 90th percentile / maximum.

| Source bank | Patterns | Within one edit | Within two edits | Within three edits | Connected groups |
| --- | ---: | ---: | ---: | ---: | ---: |
| Step 980 | 4,400 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 4,400 |
| Step 1132 | 3,840 | 0 / 0 / 1 | 0 / 1 / 2 | 1 / 3 / 6 | 2,210 |
| Both | 8,240 | 0 / 0 / 1 | 0 / 0 / 2 | 0 / 2 / 6 | 6,610 |

There were 620 groups of two or more, a largest group of 21 and zero
links between banks. At 30 CPU seconds, near misses survived at rates of
45/56, 35/56 and 24/48 for one, two and three edits. For a uniformly drawn
true guess, the projected shortlist averages **1.278 reads and 2,300 CPU
seconds**. Its **90th percentile is two reads and 3,600 CPU seconds**,
with one read for step 980 and three for step 1132. Keeping every close
neighbour would put the combined 90th percentile at three. These
estimates assume other wrong guesses are ruled out and exclude shuffles.
The projected first pass costs **18,095 CPU seconds**, using the
2.196-second mean measured on step 980 guesses.
[Method](../results/cribshortlist_2093_20261129/REPRODUCE.md)

## What did the full reader recover?

The pilot selected the first six sheets in step 2089's book order. All
six true openings had survived the 30-second filter. The full reader used
an exact 16-card move and 1,800 CPU seconds per call. A read required
1,007 of 1,027 correct characters and exact re-encryption of all nine
bodies. It read **0/6** and stopped after two completed failures.

| Practice sheet | Planted move size | Full-budget result | CPU seconds |
| --- | ---: | --- | ---: |
| EN1 | 15 | Proved keyless | 425.35 |
| EN2 | 10 | CPU cap | 1,802.59 |

Near-miss and shuffle calls stayed gated at 0/3 and 0/2 attempted.
P28 stayed closed before protocol freeze, plant sealing or execution.
Eye glyph files stayed closed.
[Pilot](../results/cribshortlist_2093_20261129/STAGE2.json) · [P28](../results/cribshortlist_2093_20261129/STAGE3.json)

The 2020 result of 3/4 reads came from 16-card sheets. Both completed
calls here used smaller planted moves. Independent replay checked all
nine bodies under each of those planted keys.

## Run record

The run began at 15:41:38 UTC. Frozen build hashes matched, and the
archived calls reproduced their decision and log bytes. Raw timers,
sampled counters and one CPU-limit signal varied. A fresh known-key
sheet replayed all nine bodies. The initial filename listing exceeded
the intended scope. Intake polling was corrected before the pilot.

Step 2091 became active during the pilot. The two workers overlapped it
until the switch was detected roughly 13 minutes later. The pilot was
then interrupted and resumed with one worker and the same frozen settings.
The completed pilot calls used 2,227.93 CPU seconds, or
2,260.37 including intake replays. The two interrupted calls used
at least another 2,775.20 CPU seconds and carry no score.
Retained 923,937 local bytes for the frozen build, census, synthetic
inputs and replay receipts.
[Worker handoff](../results/cribshortlist_2093_20261129/WORKER_HANDOFF.json)
[Intake](../results/cribshortlist_2093_20261129/STAGE0_CORRECTNESS.json) · [Retained files](../results/cribshortlist_2093_20261129/RETAINED.json)

NEXT: Benchmark a reader covering moves of 8–16 cards against the frozen 16-card reader on fresh practice sheets with true 30-cell openings.
