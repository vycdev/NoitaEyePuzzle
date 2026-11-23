# Recursive width-five practice search · November 23, 2026 UTC

The recursive search produced no new readable practice text. The opened panel stands at **1/4**, including the prior FI0 read. This was a 29-card search with floor readers, a common reset and full source text supplied. It earns zero owner recovery-gate credit. [Tracked row](../results/widthfiveresplit29_1661_20261123/TRACKED_ROW.json)

Eager SAT, the recursive tree and literal card walks agreed on 2,802 legal keys across 14 tiny puzzles. Six fixtures forced re-splits at two levels. Independent Glucose instances confirmed 3 empty branches and 212 exhausted branches after the already counted keys were removed. [Exactness](../results/widthfiveresplit29_1661_20261123/STAGE1.json)

EN0's pilot closed 0 parent branches and 544 descendants in 600.02 awake seconds (577.39 CPU seconds). The combined rate was **54.400** per minute against the frozen 0.265 cutoff. The parent-only rate was 0.000. The pilot decision was **PASS**. [Pilot](../results/widthfiveresplit29_1661_20261123/STAGE2.json)

| Root | Outcome | Awake / CPU seconds | Parents closed / entered | Descendants closed | Open terminals | Depth | True parent → child ranks |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| EN0 | ARM_CAP | 2,700.18 / 2,537.90 | 0 / 7 | 4699 | 1317 | 3 | 1/7 → 1/64 → 25/64 |
| EN1 | ARM_CAP | 3,300.12 / 3,115.98 | 0 / 16 | 5613 | 1470 | 3 | 1/16 → 6/64 → 6/64 |
| FI1 | SKIPPED | — / — | — / — | — | — | — | — |
| FI1-shuffle | SKIPPED | — / — | — / — | — | — | — | — |

The two English shuffles remain ruled out by step 1655. FI1 and its shuffle were skipped because both English roots had to succeed. The recursive search reused the 1655 and 1656 exclusions. Branch budgets were 8, 12 and 16 native seconds before a re-split, up to depth three, with learning shared within each root. Child ranks include propagation-rejected siblings. The planted keys were opened after the outputs were sealed. The table's awake times include process reaping. [Freeze](../results/widthfiveresplit29_1661_20261123/FREEZE.json) · [Diagnosis](../results/widthfiveresplit29_1661_20261123/STAGE5.json)

Started at 2026-11-23T04:08:02+00:00. The run removed 44 owned scratch files (2,907,580 bytes). The branch closures, ranks, timing and input commitments are in the tracked receipts. [Retention](../results/widthfiveresplit29_1661_20261123/RETENTION.json)

[Unsubmitted one-worker proposal](../results/widthfiveresplit29_1661_20261123/LONG_JOB_PROPOSAL.md)

NEXT: Continue the remaining EN0 branches under the unsubmitted one-worker proposal.
