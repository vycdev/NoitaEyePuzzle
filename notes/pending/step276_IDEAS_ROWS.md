### Step 276 — Tier 1 handoff

An independent, informed rebuild reproduces the frozen fork-relative kernel's 9/28 external-cell failure, with 26/28 S2 and 10/28 E8 passes. The fit and total forecasts were sealed before evaluation, but a cell-ID correction was required after freeze and lag-bin/table reconstruction followed historical numerical exposure, so this is computational reproduction rather than a fully pre-frozen blind validation.

| Date / tier / ID | Hypothesis / expected observation | Test | Result / numerical line | Limit |
|---|---|---|---|---|
| 2026-10-29 / Tier 1 / step276 independent kernel | An independent implementation reproduces step260's negative forecast result. | 144/144 split, 448 external candidates, 736 physical replays, scalar clock/probability oracle and historical comparison. | NOTHING / KERNEL FAIL 9/28 both versus 22 required; S2 26/28, E8 10/28; maximum coefficient difference 6.56e-15 and packet forecast difference 1.85e-13. | Exposed saved cohorts; post-freeze cell-ID repair and post-exposure bin/table reconstruction; within-group dependence and ratio-of-expectations qualification. No Eye input, readable text, recovery credit or family-wide exclusion. [Report](../FORK_KERNEL_INDEPENDENT_REBUILD_20261029.md). |
