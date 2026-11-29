# Same-clock coincidence after the opening forks · Step 2082

**Unpowered for Separator16.** The pilot needed at least 18 of 20 shared-reset sheets above the cutoff at every size. Sizes 8, 12 and 16 cleared it on **20/20, 18/20 and 12/20**, respectively. The gate stopped the Eye read, so the run gives no shared-reset verdict, new letter links or move-size bracket. No readable Eye text appeared. [Pilot](../results/sameclock_2082_20261129/STAGE1.json) · [Eye disposition](../results/sameclock_2082_20261129/STAGE2.json)

The score (K) counts equal glyphs from each pair's first clock after its mismatch through body clock 63. Body clock zero is original glyph 1 after stripping glyph 0. The ledger search found no exact family-matched calibration. Step 1272's published counts by fork depth and distance reconstruct **K = 77/2,028**, with bands **5/342, 33/534, 39/1,152, 21/1,547, and 0/0**. This is a replay of published counts. Step 1988 compared Separator16 with a shorter masked score, and step 1996 combined fork-relative and lag-83 counts. The Eye-shuffle and Separator16 percentiles, masked Eye bands and Eye offset scan stayed gated. [Ledger replay](../results/sameclock_2082_20261129/STAGE0.json) · [Step 1272](POSTDIV_20261110.md) · [Step 1988](POSTFORKLAW_20261128.md) · [Step 1996](SPACESIZE_20261128.md)

## Practice results

The inverse-CDF 95th percentile of 40 pooled controls was **59**. Two independent-reset controls and zero position shuffles exceeded it. One shuffle equaled it. FREE16, a separate reference arm, gave zero exceedances.

| Arm | Mean K | Above 59 | 0–15 | 16–31 | 32–63 | 64–127 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shared, size 8 | 94.40 | 20/20 | 28.50 | 29.35 | 36.55 | 28.70 |
| Shared, size 12 | 78.55 | 18/20 | 25.45 | 23.30 | 29.80 | 24.35 |
| Shared, size 16 | 68.05 | 12/20 | 23.70 | 22.40 | 21.95 | 20.75 |
| Independent reset | 41.95 | 2/20 | 14.95 | 9.95 | 17.05 | 18.25 |
| FREE16 | 31.45 | 0/20 | 10.70 | 8.00 | 12.75 | 20.40 |
| Position shuffle | 36.30 | 0/20 | 13.65 | 9.10 | 13.55 | 19.25 |

Unmasked band denominators are 342, 534, 1,152 and 1,547. Masking either endpoint in a repaired copy span leaves 342, 534, 443 and 529 comparisons. The first two means are unchanged. The masked 32–63 / 64–127 means, in table order, are **14.80/9.30, 10.60/7.70, 8.20/7.15, 5.60/6.30, 4.85/6.50 and 5.95/6.50**. No pair reaches clock 128. [Sheet manifest and band counts](../results/sameclock_2082_20261129/PILOT_SHEETS.json)

| Move-size pair | Unmasked AUC by band | Masked AUC by band |
| --- | --- | --- |
| 8 vs 12 | .550 / .690 / .725 / .709 | .550 / .690 / .838 / .638 |
| 8 vs 16 | .580 / .728 / .946 / .874 | .580 / .728 / .946 / .678 |
| 12 vs 16 | .526 / .535 / .788 / .724 | .526 / .535 / .684 / .564 |

AUC gives the smaller size credit for the larger count and half credit to ties. Clock band 32–63 separated sizes best in this sample. The pilot gate depended only on (K). [Pilot](../results/sameclock_2082_20261129/STAGE1.json)

## Controls and checks

All six arms used the same 20 sources, ten English and ten Finnish from four public books held out from the checks. Step 2034 supplied the 36 forks, lengths, copied passages and no-double key law. Each donor had one matched independent-reset control and one position shuffle from the same parent, assigned sizes 8/12/16 in a fixed 7/6/7 split. The independent resets changed only the starting decks, conditioned on preserving literal emissions through each body's last fork. The shuffles kept those emissions, per-body counts, lengths and zero doubles. This opening condition can preserve some coincidences after the forks. [Frozen protocol](../results/sameclock_2082_20261129/PROTOCOL.json)

Both counters agreed on all scores and offsets for 20 archived practice sheets. The untouched toy matched the letter coincidences exactly, and the known-key intake re-encrypted all nine bodies and 1,027 glyphs. The run began at **10:51:25 UTC** with about 79 GiB free. The completed research stages used **11.29 CPU seconds** with one worker. The frozen statistic, manifests and 20 local donor bundles (about 1.3 MiB) remain for replay. No Eye shuffles ran. Two syntax-check bytecode files briefly landed in `scripts/__pycache__` and were removed. [Checks](../results/sameclock_2082_20261129/STAGE0.json) · [Retention](../results/sameclock_2082_20261129/STAGE3.json)

NEXT: On fresh Separator16 sheets, test whether removing coincidences on glyphs fixed by both opening prefixes improves discrimination from independent resets.
