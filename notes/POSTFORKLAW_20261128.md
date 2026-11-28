# Post-fork agreement under Separator16 · Step 1988

**The practice classifier could not distinguish Separator16 from W4 or L1249 at the required accuracy.** Separator16 had more matches on average in both languages, but reached 10:1 against both alternatives on only **5/100 English** and **3/100 Finnish** sheets. The gate required 70/100 in each language. The Eye glyph file stayed closed, so there are no new Eye odds or crib constraints. No readable text appeared. [Pilot](../results/postforklaw_1988_20261128/PILOT.json) · [Eye disposition](../results/postforklaw_1988_20261128/STAGE2.json)

Each entry below gives the count per 100 sheets of each true law, in the order named. “Reversed” means a likelihood ratio of at least 10:1 for the other law. The gate used the Separator16–W4 and Separator16–L1249 rows and required at most five reversals per arm and language.

| Comparison | EN correct | EN reversed | FI correct | FI reversed | AUC EN / FI |
| --- | ---: | ---: | ---: | ---: | ---: |
| Separator16 vs W4 | 6 / 0 | 0 / 4 | 8 / 0 | 2 / 3 | .515 / .673 |
| Separator16 vs L1249 | 6 / 1 | 1 / 2 | 14 / 2 | 0 / 5 | .512 / .670 |
| W4 vs L1249 | 2 / 2 | 2 / 2 | 3 / 1 | 1 / 4 | .474 / .543 |
| Separator16 vs free | 51 / 60 | 0 / 1 | 70 / 83 | 2 / 0 | .968 / .990 |
| W4 vs free | 40 / 34 | 0 / 1 | 48 / 39 | 2 / 0 | .948 / .956 |
| L1249 vs free | 44 / 34 | 0 / 1 | 47 / 43 | 1 / 0 | .956 / .968 |

Mean pair matches for Separator16, W4, L1249 and free were **37.42 / 31.77 / 32.62 / 9.14** in English and **43.45 / 34.67 / 33.64 / 9.28** in Finnish. Resampling independent sheets and summing their log ratios gave about **52 sheets** for the Finnish W4 contrast. Neither English contrast, the Finnish L1249 contrast, nor the joint gate reached the bar through 256. The English reference also assigned a mean log ratio favoring Separator16 to true W4 and L1249 sheets. More practice draws would refine these estimates. Pooling independent sheets would require observations beyond the single Eye sheet. [Profiles](../results/postforklaw_1988_20261128/PILOT_PROFILES.jsonl) · [Sizing](../results/postforklaw_1988_20261128/PILOT.json)

## Intake and scope

The committed position list reproduced **34 credited Eye positions**. Two historical receipts agreed on the cutoff **31**, and 29 exceedances in 9,999 draws give **p=.003**. The two regenerated practice scores were **33 / .0037** (step 1848 English) and **33 / .0049** (step 1850 Finnish), with exact null histograms. Twelve known-key sheets per law passed, and 1,632 toy comparisons verified that matching pre-read space histories make glyph equality equivalent to letter equality. The fork itself can emit a space on one branch, so the first post-fork read already needs a guard. Steps 1967 and 1975 use that same shared-history rule in their censuses. [Intake](../results/postforklaw_1988_20261128/STAGE0.json) · [Step 1967](OPENSCHED_20261128.md) · [Step 1975](OPENPATTERN_20261128b.md)

The frozen rule used 765 eligible comparisons across all 36 pairs at clocks 1–24. Each practice sheet had the exact opening tree, nine lengths, 18 paired window isomorphisms and zero adjacent doubles. The 1,600 development sheets used Gutenberg 1400 and 65928, and the 800 pilot sheets used 1260 and 71242. All 800 pilot sheets replayed from seeds, and 96 scalar density calculations agreed. The sampled key and edited-prose priors limit the comparison. Initial filename discovery ranged beyond the results allowlist, with subsequent reads restricted to named inputs. The intake adapter was corrected to pass mutable token lists before freezing. The run started at **05:25:04 UTC** and used one worker. Compact receipts and scripts remain, with no new bulk data retained. [Protocol](../results/postforklaw_1988_20261128/PROTOCOL.json) · [Reference seal](../results/postforklaw_1988_20261128/REFERENCE_SEAL.json) · [Clock](../results/postforklaw_1988_20261128/CLOCK.jsonl)
