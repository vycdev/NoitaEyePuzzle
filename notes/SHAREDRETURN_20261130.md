# Unequal-clock returns after the opening forks · Step 2120

**The pilot failed.** The return score separated shared and branch-local decks well enough at sizes 8 and 12, while three branch-local cells and the suffix shuffles exceeded the false-alarm limits. None of steps 2082, 2083, 2119 or 2120 passed its gate for testing post-fork deck sharing at Eye size. Queue item 1a(iii) closes as unpowered. The shared-deck premise for P37 remains unresolved. The Eyes stayed unopened, and no readable Eye text appeared. [Pilot](../results/sharedreturn_2120_20261130/STAGE1.json) · [Eye disposition](../results/sharedreturn_2120_20261130/EYE_DISPOSITION.json)

## Why the previous null scored high

On step 2119’s 120 archived Separator nulls, the pooled rate was 22.96 equal-clock hits per 1,000 comparisons versus 12.42 for the mean of its four offsets. Of 2,466 equal-clock hits, 1,305 fell inside deeper prefixes copied literally from the shared-deck plant in both branches. Another 101 hits used labels fixed in both prefixes with at least one endpoint outside them. The new null completes each child deck independently at each split, fixing the prefix its parent has already emitted. Deeper prefixes develop from the new decks. The fork tree, literal root prefix, plaintext, readers, moves and per-body glyph multiplicities remain paired. Step 2119’s decision stands. [Diagnosis and checks](../results/sharedreturn_2120_20261130/STAGE0_CHECKS.json) · [Step 2119](SHAREDPOST_20261130.md)

## Frozen score and pilot

The score pools 36 leaf pairs after their first mismatch. It masks both ends of all 18 repaired copy windows and drops glyphs from each pair’s common prefix. Unit advance and separated read sites make clean neighboring-phase returns at absolute lags 1 and 82 impossible. Distance-two returns at lags 2 and 81 and same-reader returns at lag 83 can be enriched. The score subtracts each pair’s histogram-based expectation and discounts older comparisons as moves accumulate. The frozen primary uses both full suffixes so it can observe a complete 83-clock turn. [Freeze](../results/sharedreturn_2120_20261130/FREEZE.json)

Each cutoff is the 90th percentile of 80 separate branch-local calibration sheets of that size, 40 per source kind. Each pilot cell contains 20 fresh sheets per hypothesis, evenly split between English and Finnish. Columns list AUC for **prose / shifted templates**. Flags count scores strictly above the cutoff.

| Move size | Cutoff | Pooled AUC | Early AUC, forks 2/5/9 | Late AUC, forks 20/24 | Branch-local flags |
| --- | ---: | ---: | ---: | ---: | ---: |
| 8 | 4.452 | .9125 / .9825 | .9025 / .9750 | .7525 / .7750 | 4/20 / 1/20 |
| 12 | 4.623 | .9900 / .8550 | .9775 / .8400 | .8375 / .7375 | 1/20 / 2/20 |
| 16 | 4.116 | .7300 / .8300 | .7275 / .8075 | .6275 / .7250 | 4/20 / 4/20 |
| Two movers, descriptive | 4.003 | .9075 / .9450 | .9000 / .9375 | .7425 / .8300 | 3/20 / 2/20 |

The gate required a prose AUC of .90 and a template AUC of .85 at two sizes, at most 3/20 branch-local flags in every Separator cell and at most 2/20 shuffle flags. The preselected size-12 template plant’s tree-preserving suffix shuffles flagged **9/20**. The full suffix gave the best mean AUC across Separator cells (.8833), followed by 32, 64 and 16 clocks (.8704, .8692, .8521). [Cutoffs](../results/sharedreturn_2120_20261130/STAGE0.json) · [Pilot](../results/sharedreturn_2120_20261130/STAGE1.json)

Step 2082 missed its size-16 power bar. Step 2083 separated independent resets in practice, then stopped at its mover-law gate. Step 2119 missed its branch-local false-alarm bar. The new pilot leaves the shared-deck assumption unvalidated. [Step 2082](SAMECLOCK_20261129.md) · [Step 2083](FORKDEPTH_20261129.md) · [Step 2119](SHAREDPOST_20261130.md)

## Checks and retention

The hand examples matched, all six known-key sheets round-tripped 1,027 glyphs with zero doubles, and an independent Cartesian counter agreed on five sheets. The initial freeze return failed before any sheet draw due to a shadowed path variable. Both freezes are retained and agree on the protocol. The run began at 06:14:59 UTC and used 61.61 measured stage CPU seconds on one worker. The frozen scripts, compact scores and 10.9 MB of local calibration, pilot and audit sheets remain for replay. [Reproduction](../results/sharedreturn_2120_20261130/REPRODUCE.md)

NEXT: Benchmark a branch-local P37 control on fresh synthetic openings with separate decks after each fork.
