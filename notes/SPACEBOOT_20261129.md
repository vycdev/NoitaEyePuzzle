# Space-clock bootstrap · Step 2080

**Band 1 estimated space clocks within tolerance on seven of eight practice sheets, but it forced zero move edges.** The assessed clocks carried no information about the unknown part of the move. Gate B stopped the run before repair on the move-withheld pilot or fresh P23. Readable synthetic text appeared in the supplied-key checks. [Gate B results](../results/spaceboot_2080_20261129/B.json)

| Date | Step | Solver | Family version | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-29 | 2080 | sb2080-v1 | Separator, 83 cards, unit advance, nine resets, supplied space site | 0 | B failed, 7/8 clock passes and 0/8 edge passes | Up to 12 CPU s per forcer call, one native worker, 1,500 CPU s per unreached read, 14,400 measured awake s |

Each shared glyph prefix used one state. The estimator tracked the reset slot that could emit from the space site after ordinary advances and known move edges. It compared that slot's supplied card with the glyph when the path was determined, and abstained where the path depended on an unknown edge. The eight unmarked reset cards could still cause clock errors. Gate B used clocks 0–19, as in step 2072. Its clock error rate divided missed spaces within the assessed region plus inserted spaces by positive claims. [Frozen plan](../results/spaceboot_2080_20261129/B_PLAN.json)

| Pilot sheet | Clocks assessed out of 180 | Positive claims | Missed / inserted | True spaces abstained | Correct / wrong edges | CPU s |
| --- | ---: | ---: | --- | ---: | --- | ---: |
| Archived EN1 | 85 | 9 | 4 / 0 | 18 | 0 / 0 | 0.284 |
| Archived EN2 | 57 | 9 | 0 / 0 | 26 | 0 / 0 | 0.304 |
| Archived FI1 | 93 | 9 | 0 / 0 | 11 | 0 / 0 | 0.289 |
| Archived FI2 | 79 | 9 | 0 / 0 | 12 | 0 / 0 | 0.304 |
| Fresh EN1 | 9 | 9 | 0 / 0 | 25 | 0 / 0 | 0.240 |
| Fresh EN2 | 59 | 9 | 0 / 0 | 23 | 0 / 0 | 0.317 |
| Fresh FI1 | 18 | 9 | 0 / 0 | 20 | 0 / 0 | 0.302 |
| Fresh FI2 | 69 | 9 | 0 / 0 | 17 | 0 / 0 | 0.254 |
| Total | 469/1,440 | 72 | 4 / 0 | 152 | 0 / 0 | 2.293 |

The 72 true claims covered 31.6% of the 228 band-one spaces. The glyph shuffle assessed 558 clocks and made 63 claims, with 26 misses and two insertions against the original sheet's clock positions. It preserved shared opening glyphs and the first divergences. The random deck assessed 1,414 clocks and made four claims, with 223 misses and four insertions. Both controls forced zero correct and zero wrong edges. Their solver time was 2.306 and 2.235 CPU seconds, respectively. [Per-body results and control definitions](../results/spaceboot_2080_20261129/B.json)

**The first unknown update was the wall.** The first space in a body emits before the move, so its glyph agreement is independent of the move. More generally, a space whose reset origin is determined by already forced edges gives the same agreement score under every completion. The native ranker matched all claims on two size-12 moves with disjoint moved sites in every arm. The toy audit checked 18,480 partial-row and completion pairs. An ideal first-space oracle would give 72 body claims in this band and still expose zero edges. [Design check](../results/spaceboot_2080_20261129/B_DESIGN.json) · [Sealed traces](../results/spaceboot_2080_20261129/B_SEAL.json)

The archived full-key control reproduced all 1,027 characters and re-encrypted nine bodies. The separate deck-and-move control repaired with zero edits and named 956 characters correctly, below the 98% threshold. The two controls now use separate transcript paths. Repeating the power test before grading reproduced all 24 traces apart from CPU timing. The full pilot, later bands, P23 controls and e=16 extension used zero CPU seconds. Previous full pilots read 5/8 in step 2065 (2,056.059 CPU s), 2/8 in step 2070 (10,322.037 CPU s), and 4/8 in step 2076 (10,957.567 CPU s). [Round-trip check](../results/spaceboot_2080_20261129/STAGE0.json) · [Replay audit](../results/spaceboot_2080_20261129/B_REPLAY.json) · [Gate closure](../results/spaceboot_2080_20261129/LATER_STAGES.json)

The run started at 10:15:48 UTC. Gate B closed after 516.6 measured awake seconds. The run used synthetic inputs and retained the solver, verified builds, all 24 input packets and band traces, and supplied-key deck and move transcripts. [Retention](../results/spaceboot_2080_20261129/RETAINED.json)

NEXT: Test whether two reset bodies with a shared first space and an early divergence can constrain a move edge from their post-space glyphs before estimating another clock.
