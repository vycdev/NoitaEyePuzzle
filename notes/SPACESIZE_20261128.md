# Separator space-move size · Step 1996

**The frozen pilot failed. The Eye glyphs stayed closed, so the guessed-opening Separator attempt still has to carry the space-move size blind.** English covered the true size on 195/200 sheets (97.5%) and excluded at least 17 of the 34 sizes on 87/200 (43.5%). Finnish covered 177/200 (88.5%) and narrowed 103/200 (51.5%). The gate required 180 covered, 100 narrow and at most four narrow shuffles per language. The shuffles gave 31/40 English and 29/40 Finnish narrow sets. No readable candidate appeared. [Pilot and gate](../results/spacesize_1996_20261128/STAGE2.json) · [Eye disposition](../results/spacesize_1996_20261128/STAGE3.json)

| Planted size | EN covered / narrow | FI covered / narrow |
| --- | ---: | ---: |
| 4 | 40 / 33 | 35 / 35 |
| 8 | 38 / 27 | 37 / 36 |
| 16 | 39 / 4 | 36 / 16 |
| 24 | 40 / 9 | 38 / 8 |
| 32 | 38 / 14 | 31 / 8 |

Each cell counts outcomes among 40 sheets. A narrow set contains at most 17 sizes. All 60 narrow shuffles included size 35, and their median smallest included size was 24. Low agreement can resemble a large space move even on shuffled glyphs. The frozen typicality check returned all 34 sizes on 6 English and 7 Finnish shuffles. [Sheet receipts](../results/spacesize_1996_20261128/PILOT_SHEETS.jsonl)

| Control | EN width min / median / max | EN narrow | FI width min / median / max | FI narrow |
| --- | ---: | ---: | ---: | ---: |
| W4 | 14 / 23 / 34 | 5/40 (12.5%) | 10 / 21.5 / 28 | 7/40 (17.5%) |
| L1249 | 13 / 22.5 / 34 | 6/40 (15%) | 10 / 23 / 34 | 4/40 (10%) |
| Glyph shuffle | 11 / 13.5 / 34 | 31/40 (77.5%) | 11 / 13 / 34 | 29/40 (72.5%) |

The three counts measure equal glyphs at the same clock 1–24 or 25+ cells after a known opening fork, and at clocks 83 apart. Copy cells are masked and shared opening observations are counted once. A unilateral space changes exactly \(m\) deck positions relative to an ordinary advance. Later space moves can overlap or cancel. The fork clocks are known, while the space histories are latent. The estimator uses the three counts together and pools the languages. It inverts a Gaussian likelihood ratio with per-size 90% leave-one-out calibration, interpolating between the eight development sizes. Coverage was tested at five sizes under the sampled source and key priors. [Protocol](../results/spacesize_1996_20261128/PROTOCOL.json) · [Estimator](../results/spacesize_1996_20261128/ESTIMATOR.json)

All 12 known-key sheets replayed exactly at sizes 2, 4, 8, 16, 24 and 35 in both languages. The generator uses step 1993’s key draw and step 1988’s nine-body layout, opening tree, copied spans and reset convention. Space rows were conditioned on universal adjacent distinctness. Development used 320 sheets from Gutenberg 1400 and 65928, and the pilot used held-out books 1260 and 71242. W4 and L1249 share each size-16 parent’s source, reset and readers. The parent’s glyph shuffle preserves its histogram per body, its opening tree and zero adjacent repeats. No key was fitted. [Intake](../results/spacesize_1996_20261128/STAGE0.json)

The run started at **07:39:40 UTC** with **109.10 GiB** free, published the freeze at **400.427 awake seconds**, sealed 640 pilot rows before grading and recorded the Eye stop at **441.629 seconds**. A separate arithmetic check agreed with the sealed pilot counts and widths. The protocol lists the input pins, seeds and scripts. No new ignored bulk or cache files were retained. [Freeze](../results/spacesize_1996_20261128/ORIGIN_FREEZE.json) · [Seal](../results/spacesize_1996_20261128/PILOT_SEAL.json) · [Clock](../results/spacesize_1996_20261128/CLOCK.jsonl)

NEXT: Benchmark a blind size round-robin on fresh off-16 Separator practice decks with guessed openings and a fixed total CPU budget.
