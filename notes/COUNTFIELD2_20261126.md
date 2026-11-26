# Counting fields with independent class gates · Step 1859

**Neither powered rule flagged on the nine Eye messages.** Arithmetic lengths and counted padding both passed practice, then missed on the Eyes. Opening counters and length congruences failed practice. The run yielded no crib positions for the frozen sites-supplied W4 reader and no readable Eye text. [Eye receipt](../results/countfield2_1859_20261126/cf1859_stage3.json) · [Pilot](../results/countfield2_1859_20261126/cf1859_pilot.json)

| Class | Planted flags | Unplanted flags | Eye score / 36 | Best Eye rule, with score ties | Eye permutation tail | Eye book tail |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| A · Arithmetic lengths | 10/10 | 0/20 | 2 | Interleaved progression, tied with separate east/west progressions | .94820 | 88/241 = .365145 |
| B · Counted padding | 10/10 | 0/20 | 1 | Length minus deepest opening fork, tied with length minus raw frame | 1.00000 | 210/241 = .871369 |
| C · Digit or number-word openings | 0/10 | 0/20 | — | Unpowered | — | — |
| D · Length modulo index or frame | 0/10 | 0/20 | — | Unpowered | — | — |

The interleaved A rule's maximum residual was 17 characters. The two-line tie had residual 16. The B fork and frame rules had residuals 27 and 35. A and B were scored in one pass over the published length, frame and opening-depth arrays. The absence of flags left the leave-one-message-out and crib handoff conditions unmet. [Rule witnesses and all score ties](../results/countfield2_1859_20261126/cf1859_stage3.json)

## Calibration

The step 1856 receipts and clock log show that its Eye statistic was never opened. Recounting the original pilot gives 10/10 joint flags for A, B and D, 0/10 for C and 0/20 unplanted. The new freeze retained all 170 distinct scores and used the maximum within each class. A, B and D used 99,999 independent length/frame shuffles with the tree held fixed and 240 topology-matched reference packets. C used the natural book tail alone. The cutoff was .0125 per class. The numerical tail floors were .000010, .004149 and .000999 for the permutation, topology-book and natural-book references. [Blindness check](../results/countfield2_1859_20261126/cf1859_stage0.json) · [Protocol](../results/countfield2_1859_20261126/cf1859_protocol.json)

C's bilingual reference used 1,000 disjoint groups of nine consecutive paragraph openings, with 921 distinct depth vectors and 817 labeled tree shapes. Its overall common-prefix depths were zero in 999 groups and one in one group. All ten C plants scored 36. So did 33 natural groups, including all 30 groups with equal depth for every pair. That made the smallest possible C book tail 34/1,001 = .033966. D also reached 36 on every plant. Three topology-matched references reached 36, giving a minimum book tail of 4/241 = .016598, and four D plants passed the permutation tail. The C reference describes the selected books and paragraph units. [Reference histograms](../results/countfield2_1859_20261126/cf1859_reference.json) · [Pilot decisions](../results/countfield2_1859_20261126/cf1859_pilot.json)

## Reproduction

The protocol and reference hashes were published at `e678d9782` before pilot generation. The source audit examined 18,637 allowed metadata and code paths and excluded 27 reserved lane paths. It excluded all 7,346 recorded step 1856 fragment hashes, including the superseded preflight. Hand-built progression, padding, modulo and English/Finnish number-word controls passed. The two complete reference banks replayed byte for byte before the pilot. With the pinned local sources, rerun `PYTHONDONTWRITEBYTECODE=1 python scripts/cf1859_run.py replay` to verify the reference packets. [Publication](../results/countfield2_1859_20261126/cf1859_publication.json) · [Source audit](../results/countfield2_1859_20261126/cf1859_source_audit.json) · [Book manifest](../results/countfield2_1859_20261126/cf1859_sources.json)

The run began at **16:42:51 UTC** and verified closeout at **1,358.853 measured awake seconds**, using **826.159 instrumented CPU seconds**. The 26.4 MB of ignored public books, provenance and replay records are retained for reproduction. [Clock](../results/countfield2_1859_20261126/cf1859_clock.jsonl) · [Closeout](../results/countfield2_1859_20261126/cf1859_closeout.json)
