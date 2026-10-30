| Tier | Task | Result | Evidence |
|---|---|---|---|
| 1 | Independent locked disjoint-window filter, DICE24 vs K0 | FAILED_CONTROL: second rebuild-selector failure invoked the required stop. Pilot p=0.0017395; preliminary 64-pair main p=7.4216e-10 is not a completed replication. | [Step 593 report](../DISJOINT_FILTER_INDEPENDENT_REPLICATION_20261030.md) |

The synthetic pilot and main showed larger K0 components, while the filter also removed most strictly guaranteed edges. The independent rebuild did not run because its book selector failed twice, so the replication remains unverified and no Eye or recovery conclusion follows.
