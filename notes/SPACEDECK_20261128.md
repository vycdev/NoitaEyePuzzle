# Starting deck with the space move withheld · Step 2019

**Readable practice text appeared on the fresh size-11 English sheet. The search recovered both English starting decks and full moves, and neither Finnish deck.** The separate size-blind reader completed one of the two handoffs, matching all 1,027 characters and re-encrypting all nine bodies. G1 finished at **1/4** against a threshold of 3/4. The three controls yielded zero legal keys. The gate closed the fresh panel and Eye-run pricing. [Pilot](../results/spacedeck_2019_20261128/STAGE2.json) · [Seal](../results/spacedeck_2019_20261128/STAGE2_SEAL.json)

| Sheet | True / selected move size | Deck swaps | True support recovered | Window CPU s | co2012-v1 |
| --- | ---: | ---: | --- | ---: | --- |
| English 2, archived | 16 / 16 | 0 | Yes | 340.00 | Capped at 640/1,027 glyphs, 1,200.00 CPU s |
| English, fresh | 11 / 11 | 0 | Yes | 357.45 | 1,027/1,027 characters, nine exact replays, 384.09 CPU s |
| Finnish 1, archived | 16 / 35 | 70 | No | 900.00 | No legal deck |
| Finnish 2, archived | 16 / 33 | 70 | No | 900.00 | No legal deck |
| Wrong schedule | — / 33 | 67 from parent | No, versus parent | 900.00 | No legal deck |
| W4 | — / 34 | — | — | 900.00 | No legal deck |
| Count-preserving glyph shuffle | — / 35 | — | — | 900.00 | No legal deck |

Swaps minimize over the affine deck gauge. Support compares the selected row after rotating space to zero. The two legal window outputs matched every planted move arrow after rotation. Both Finnish rows describe provisional proposals. On the three shared archived plants, step 2008 with the move and the same space decisions supplied gave 0, 2 and 2 swaps, versus 0, 70 and 70 here. Pilot median distance was **35**, versus **2** in step 2008’s move-supplied arm (0–28) and **70** in step 2014’s move-only arm (69–70). Withholding the move was binding at the deck stage on both Finnish sheets. Each Finnish search found moves consistent with the space anchors. None of the probed moves opened a bank-compatible deck branch. On English 2, the chained reader capped while searching for the move again from the exact deck. [Audit](../results/spacedeck_2019_20261128/AUDIT.json) · [Step 2008](WINDOWBANK_20261128.md) · [Step 2014](MOVEDECK_20261128.md)

## Method and checks

sd2019-v1 walks backward from each supplied space read to constrain that glyph’s reset slot. It repairs and scouts moves across sizes 2–35 before alternating move refinement with joint deck search. It tests candidates against step 2008’s shared reader-bank rule over all nine bodies, using detector pairs as a score. The reader gets one selected legal deck, the unit advance and both language models. Three archived size-16 sheets plus one new size-11 sheet kept the pilot at two English and two Finnish plants. Each had 407–548 space/nonspace decisions before detected window entries, zero named letters and zero adjacent doubles. [Freeze](../results/spacedeck_2019_20261128/FREEZE.json) · [Packets](../results/spacedeck_2019_20261128/STAGE2_PACKETS.json)

Both archived builds reproduced their hashes. Two supplied-key practice sheets replayed all nine bodies each. The pruned search matched exhaustive replay on 2,288,160 toy keys. All seven pilot cases tried all 34 move sizes. The pilot used **5,197.46 window + 1,584.09 reader = 6,781.55 search CPU seconds**. The clock started at 15:11:21 UTC and grading finished at 5,241.346 measured awake seconds. All searched messages were synthetic. The retained builds, packets, sealed outputs and two exact decks are indexed for replay. [Intake](../results/spacedeck_2019_20261128/STAGE0.json) · [Retention](../results/spacedeck_2019_20261128/RETAINED.json) · [Reproduction](../results/spacedeck_2019_20261128/REPRODUCE.md)

NEXT: Build a move-first solver that checks the reader bank on glyphs pinned by space decisions as it assigns move arrows, and test it on fresh Finnish practice sheets.
