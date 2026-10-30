# Step 564 pending IDEAS rows

| Tier | Task | Result | Evidence |
|---|---|---|---|
| 1 | LF4-TC6 versus K0 cohort-median bands by group size | SEPARATES_BY_16; E8 held-out resample accuracy 99.1% / 99.95% / 100% at 8 / 16 / 32, conditional on 32 LF4 and 384 K0 saved groups | notes/LF4_K0_BAND_WIDTHS_BY_GROUP_SIZE_20261030.md |

The saved synthetic groups have separated E8 median bands at all three sizes, while S2 and occupancy-difference bands overlap. The train and test bootstrap cohorts reuse the same original groups, so independent matched-source groups are needed to assess generalization.
