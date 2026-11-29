# Moved slots and space clocks · Step 2072

**Supplying the moved slots was insufficient.** With 16 unmarked wrong cards, all eight Separator practice sheets missed the clock tolerance. The full permutation is needed in addition to the moved slots for the tested estimator to reach that tolerance. A known-key control reproduced the practice text. The clock estimates yielded no new read, and Gate S closed Gate U, the repair pilot, and P16. No Eye glyph file was opened.

| Gate S input | Missed true spaces | Inserted false spaces |
| --- | ---: | ---: |
| True moved slots | 610/1,414 (43.14%) | 413/1,414 (29.21%) |
| Random same-size moved slots | 978/1,414 (69.17%) | 723/1,414 (51.13%) |
| Shuffled glyphs with true moved slots | 1,078/1,414 (76.24%) | 924/1,414 (65.35%) |
| Word-length prior alone | 1,266/1,414 (89.53%) | 724/1,414 (51.20%) |

The true slots beat the random slots on combined errors on 8/8 sheets. The gate required both errors at or below 10% on at least 5/8 sheets. The estimates pooled shared openings and combined the bilingual word-length prior with an inferred reader bank and a noisy deck model. Each suspected space redistributed card probabilities across the shifted moved slots. This uses the one-step derangement marginals and loses the dependence created by reusing one fixed permutation. Conditioning the deck on a suspected space improved the two separate design sheets, so that variant was locked before grading the rung-B results. [Design](../results/supportclock_2072_20261129/DESIGN.json) · [Plan](../results/supportclock_2072_20261129/STAGE1_PLAN.json) · [Seal](../results/supportclock_2072_20261129/STAGE1_SEAL.json)

| Clock range, zero-based | True spaces | Missed | Inserted |
| --- | ---: | ---: | ---: |
| 0–19 | 262 | 26 | 8 |
| 20–39 | 261 | 64 | 26 |
| 40–59 | 263 | 106 | 59 |
| 60–79 | 207 | 121 | 109 |
| 80–99 | 237 | 164 | 123 |
| 100 onward | 184 | 129 | 88 |

Across the eight sheets, bodies 1–9 had missed/inserted counts of 50/36, 37/24, 57/52, 53/35, 76/54, 78/54, 83/52, 95/55 and 81/51. The corresponding true-space counts were 133, 128, 149, 140, 179, 164, 169, 181 and 171. At previously moved physical positions the estimator missed 415/756 spaces even when the emitting card began in its correct slot. At untouched positions with the correct starting card it missed 3/368. [Per-sheet and body errors](../results/supportclock_2072_20261129/STAGE1.json) · [Exposure diagnostic](../results/supportclock_2072_20261129/E8.json)

On eight new sheets with eight wrong cards, support alone missed 381/1,326 spaces (28.73%) and inserted 285 (21.49%). It qualified on 0/8. Supplying the true move on the same sheets reduced those errors to 12/1,326 (0.90%) and 1/1,326 (0.08%), qualifying on 8/8. Halving the errors still left the hidden-permutation bottleneck. The eight- and sixteen-error cohorts differ, so their aggregate difference gives no paired estimate of the effect of halving deck errors. The 2065 packets were absent locally. The 2068 generator supplied eight replacements, and one Finnish sheet needed a fallback to another pinned Finnish book after lexical exhaustion. An interrupted replay check was corrected to ignore the oracle's CPU timing field. All 28 packet and result streams from the seven completed sheets in the first attempt matched after excluding that field. [Eight-error plan](../results/supportclock_2072_20261129/E8_PLAN.json) · [Eight-error seal](../results/supportclock_2072_20261129/E8_SEAL.json)

The run began at 06:46:39 UTC. Five solver builds matched their archived hashes. The full-key control replayed all nine bodies and 1,027 characters, and the two true-move design controls reproduced 6 misses and zero insertions in 360 spaces. Gate S used 16.02 CPU seconds. The completed eight-error diagnostic used 22.05 CPU seconds including generation with one worker. These times exclude interrupted diagnostic attempts and the rebuild. Gate U recorded no support distances, and the repair pilot and P16 each tested zero sheets. The builds and per-sheet packets and traces were kept for reproduction. [Tracked row](../results/supportclock_2072_20261129/TRACKED_ROW.json) · [Reproduction](../results/supportclock_2072_20261129/REPRODUCE.md)

NEXT: Measure how many known move assignments, alongside the moved slots, restore 10% clock accuracy on fresh practice sheets with 16 unmarked wrong cards.
