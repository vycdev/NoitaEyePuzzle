# Separator opening range check · Step 2124

**The power pilot failed.** The frozen range model refuted all 23 bank cribs on every Separator plant, every matched shuffle, W4, and both report-only branch-local sheets. The plant–control median gap was **0.00**. All four true cribs survived at the CPU cap. The Eye file stayed closed, so there is no Eye refutation rate, survivor count, or full-bank price. No readable text appeared. [Pilot receipt](../results/rangecheck_2124_20261130/STAGE1.json) · [Eye stage disposition](../results/rangecheck_2124_20261130/STAGE2_DISPOSITION.json)

| Sheet | Role | Refuted / 23 | R | Bank CPU s per call, mean (range) |
| --- | --- | ---: | ---: | ---: |
| EN1, size 8 | Separator | 23 | 1.00 | 2.698 (2.597–2.791) |
| EN2, size 13 | Separator | 23 | 1.00 | 2.711 (2.602–2.869) |
| FI1, size 10 | Separator | 23 | 1.00 | 2.720 (2.631–2.871) |
| FI2, size 16 | Separator | 23 | 1.00 | 2.714 (2.632–2.788) |
| EN1 shuffle | Control | 23 | 1.00 | 2.716 (2.617–2.824) |
| EN2 shuffle | Control | 23 | 1.00 | 2.718 (2.581–2.796) |
| FI1 shuffle | Control | 23 | 1.00 | 2.713 (2.559–2.819) |
| FI2 shuffle | Control | 23 | 1.00 | 2.711 (2.578–2.795) |
| 2100-W4 | Control | 23 | 1.00 | 2.709 (2.588–2.789) |
| 2121 EN1 branch-local | Report only | 23 | 1.00 | 2.712 (2.576–2.877) |
| 2121 FI1 branch-local | Report only | 23 | 1.00 | 2.709 (2.606–2.859) |

All 253 bank refutations arose during the model’s opening constraint propagation. It found 151 slot–glyph conflicts, 56 incompatible cyclic reader offsets, and 46 pairs of readers forced onto the same site. The first 30 glyphs were identical within each plant–shuffle pair. A suffix change that preserves those glyphs leaves these refutations intact. Matching the fork depths alone can still change the glyph equalities within those openings. The resulting cut can reject individual cribs, but these rates cannot distinguish Separator ciphertext from the matched shuffles. The earlier stalled controls used their attached openings, whereas this comparison gave every sheet the same fixed sample of bank cribs. [Per-call receipts](../results/rangecheck_2124_20261130/PILOT_CALLS.jsonl) · [Step 2103](TWOTIERGATE_20261130.md)

The 106 frozen source hashes, launcher, memory guard and PySAT backend matched. All 12 toys agreed with brute force across 34 fixed-size comparisons and 1,417 legal keys. The separate known-key check and four pilot plants each round-tripped 1,027 glyphs with zero adjacent doubles. The known crib survived at the cap. The five-crib cost probe averaged 2.683 CPU seconds on EN1 and 2.676 on its shuffle. Those five cribs were the first entries of the fixed sample and were rerun in the pilot. The freeze fixed the 23 draws, the single 30 CPU-second all-size call, the pass rule, and the conditional Eye comparison. The plants met their 0.80 bar, but 0/5 controls met the 0.40 bar. No Eye cutoff was set and fact 188 was not added. [Hashes](../results/rangecheck_2124_20261130/IMPORTED.json) · [Stage 0](../results/rangecheck_2124_20261130/STAGE0.json) · [Freeze](../results/rangecheck_2124_20261130/FREEZE.json)

The run started at **08:04:53 UTC**. The pilot took **458.35 awake seconds**. Measured experiment CPU was **897.68 seconds**, plus an initial toy attempt that used 27.83 awake seconds and lacked a CPU measurement. Its archive comparison was corrected to normalize JSON types before the freeze. The freeze, sampler, sheets, and every call receipt are retained. Ignored scratch holds 3.73 MB of known-key replay files and call inputs, statuses, and logs. No scratch exceeded the cleanup limit. [Correction](../results/rangecheck_2124_20261130/STAGE0_CORRECTION.json) · [Closeout](../results/rangecheck_2124_20261130/CLOSEOUT.json) · [Replay instructions](../results/rangecheck_2124_20261130/REPRODUCE.md)
