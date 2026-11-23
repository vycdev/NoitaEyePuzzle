# Eye glyph counts across practice families

**L1249 was the only 83-card practice law with draws as uneven as the Eyes in both languages.** The Eye flatness is **0.99815414**. W4, W5 and free moves reached that value or lower only in the Finnish draws. The pilot could not distinguish the laws reliably, so these comparisons are descriptive. No Eye reading or key fit was attempted.

| Floor-reader law | English central 95% | Eye percentile | Finnish central 95% | Eye percentile |
| --- | --- | ---: | --- | ---: |
| L1249 | 0.99789330–0.99885187 | 14.29% | 0.99821014–0.99889055 | 9.52% |
| W4 | 0.99826139–0.99904266 | 4.76% | 0.99816628–0.99893623 | 9.52% |
| W5 | 0.99833355–0.99886416 | 4.76% | 0.99800395–0.99884180 | 14.29% |
| Free | 0.99837165–0.99895206 | 4.76% | 0.99808011–0.99901056 | 9.52% |

The percentiles are inclusive plus-one ranks from 20 draws per law and language. The Eye value falls inside the central 95% interval for English L1249 and Finnish W5 and free moves. Across all 24 law-pair/statistic comparisons, no central intervals were disjoint. The closest bilingual nearest-median result was **W4 vs W5 on the early-to-late collision contrast**, at **23/40 English and 25/40 Finnish**, below the frozen 32/40 requirement in each. The pilot stopped the run before Stage 3. There are no corrected p-values or law rejections. The proposed 100-draw main run would have had a corrected p-value floor of **32/101 = 0.31683**, above the requested 0.01 threshold. [Pilot freeze](../results/glypheven_1658_20261123/PILOT_PROTOCOL.json) · [Pilot comparisons](../results/glypheven_1658_20261123/PILOT.json)

## Where the unevenness sits

- The 151 shared opening positions account for **64.7%** of the excess same-glyph pairs above a uniform 83-glyph baseline, counting each ordered pair by the band of its first position. The 363 remaining copy-window positions account for **12.9%**, and the 513 other positions for **22.4%**.
- The Eye stays in the low tail after dropping 109 repeated opening positions and 196 second-window positions. Flatness rises to **0.99826512**, with **0–4 of 20** controls at or below it across the eight law/language groups. From position 31 onward, Eye flatness is **0.99824286**, with **0–1 of 20** controls at or below it in each group. In the first 30 positions it is **0.98789689**, with **1–4 of 20** at or below it. The shortfall extends beyond the openings and copy windows.
- Glyph **5** leads with 26 occurrences. Glyphs **13, 60 and 66** each occur 23 times. Glyph 66 appears at position 1 and accounts for 12 shared opening cells. The 70 glyphs that appear in the first 30 positions hold **96.48%** of the positive count excess, **12.14 percentage points** above their share of labels. That difference lies within all eight practice intervals. The pilot stop leaves the random-labelling control and individual glyph comparisons against fresh controls unevaluated. [Eye counts and bands](../results/glypheven_1658_20261123/STAGE1.json) · [Pilot band comparisons](../results/glypheven_1658_20261123/PILOT.json)

## Hand-off for lanes 1 and 2

Keep L1249 as a practice baseline for the low overall flatness. Finnish W5 and free draws also span the Eye value, while all three wider English arms stayed above it. Language and the sampled works changed which arms reached the range. The floor-reader layout was fixed, and the move-law comparisons did not isolate width. L1249 forbids all reader doubles, W4 and W5 forbid doubles on drawn bigrams, W5 requires both five-site shapes to be exercised, and free moves are uniform without repeat conditioning. Treat the late-body count shortfall as a diagnostic when judging future 83-card practice sets.

The checks exactly replayed all **40** step-1561 flatness values and ciphertext digests. Eight known-key checks recovered and re-encrypted all nine bodies, and **24** relabellings preserved every score. The 160 pilots used four opened works per language, disjoint by catalog identity and normalized title from the specified manifests. Source and S3 repair draws were paired across laws. The run started at **02:59:54 UTC** on November 23. Checks and pilot took **13.55 CPU seconds** on one worker. No task scratch or bulk outputs were kept. [Clock and disk receipts](../results/glypheven_1658_20261123/) · [Pilot draw seeds](../results/glypheven_1658_20261123/PILOT_DRAWS.jsonl)
