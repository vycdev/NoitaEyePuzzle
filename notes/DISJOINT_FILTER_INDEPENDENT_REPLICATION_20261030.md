# Independent disjoint filter replication — step 593, October 30, 2026

**FILTER_REPLICATES on the frozen synthetic source and key prior. No readable unknown text appeared or was sought.** The excluded 16-pair pilot passed at p = 0.0017395; the fresh 64-pair main gave p = 7.4216e-10 for K0 having larger F components. Both language strata had positive mean paired differences. The filter also discarded most strictly guaranteed edges, so component separation alone does not establish a causal explanation or a universal family result.

## Protocol and controls

[PROTOCOL](../results/disjoint_filter_independent_replication_20261030/PROTOCOL.json), [expected fixtures](../results/disjoint_filter_independent_replication_20261030/EXPECTED_FIXTURES.json) and [pins](../results/disjoint_filter_independent_replication_20261030/FREEZE.json) preceded fresh carriers. The sole filter retains an unordered edge if two distinct canonical windows supporting it have disjoint half-open intervals in every shared body. A is the full graph, B requires two distinct windows, and F uses that disjointness rule; all 83 vertices and isolated labels count. Truth partitions are diagnostic only. Source, original A27/A30 prototypes, key generators and canonical detector are shared dependencies, with EDIT_NAMESPACE 523000000. The filter incidence, literal window-pair oracle, BFS, physical-deck replay and passage-start covariance classification are separate implementations.

All 546 input closure pins matched. Its three complete carriers reproduced A/B = 4/4, 42/42, 48/48 and F = 1, 42, 48. Predetermined tiny edge sets cover overlapping and disjoint intervals, shared and disjoint body pairs, reversal, duplicates, loops, isolates, relabeling and several overlapping witnesses with one valid pair. Exhaustive sign-flip checks include ties, zeros and inclusive tails; the production finalizer's positive, negative, missing-main and zero-denominator cases passed. Two completed 585 carriers independently replayed and agreed with every recorded classification; they are comparisons, not fresh evidence. Full receipts are in [CONTROLS](../results/disjoint_filter_independent_replication_20261030/CONTROLS.json).

## Pilot and main results

Pilot namespace 593000000+ contains 8 EN and 8 FI paired groups; main namespace 593100000+ contains 32 EN and 32 FI, balanced round-robin across each language's books. Each DICE/K0 pair used identical plaintext and source draw; all 64 main pairs were independently checked. The budget forecast passed. Signed ranks omit zeros, use doubled midranks and inclusive upper tails; the exact p-values apply to the **paired sign-symmetry null**, not arbitrary source families. Per-language tests are descriptive.

| Cohort / arm | A median (range) | B median (range) | F median (range) |
|---|---:|---:|---:|
| Main DICE24 | 75 (1–82) | 59.5 (1–81) | 15.5 (1–46) |
| Main K0 | 73.5 (41–83) | 60.5 (16–80) | 36.5 (2–55) |
| EN DICE24 / K0, F | — | — | 17 / 39 |
| FI DICE24 / K0, F | — | — | 15 / 28 |

The pooled mean paired K0−DICE F difference was 14.09, whole-pair bootstrap 95% interval [10.38, 17.94]. EN was 14.94 [9.06, 20.91], descriptive p = 0.00002263; FI was 13.25 [8.53, 18.00], descriptive p = 0.000006691. Both point differences are positive, unlike the FI median reversal in the earlier 585 main. Bootstrap intervals are 10,000 whole-pair resamples, seed 59320261030; full component distributions and per-pair values are in [SUMMARY](../results/disjoint_filter_independent_replication_20261030/SUMMARY.json) and [MAIN_ROWS](../results/disjoint_filter_independent_replication_20261030/MAIN_ROWS.json).

| F retention | Pooled numerator / denominator | Pooled ratio [95% interval] | Mean group ratio [95% interval] | Empty denominators |
|---|---:|---:|---:|---:|
| DICE cross-block | 21 / 2,292 | 0.0092 [0.0057, 0.0127] | 0.0061 [0.0035, 0.0089] | 1 |
| DICE strict guaranteed | 2,973 / 12,691 | 0.2343 [0.2071, 0.2607] | 0.2072 [0.1744, 0.2409] | 2 |
| K0 strict guaranteed | 3,191 / 22,658 | 0.1408 [0.1231, 0.1601] | 0.1302 [0.1127, 0.1490] | 0 |

K0 has one true block, so its cross-block denominator is zero by construction. Mean paired K0−DICE guarantee retention was −0.0787 [−0.1092, −0.0480], excluding pairs with an empty denominator. Differential loss of guaranteed structure therefore accompanies the component separation; these counts alone cannot determine its cause. Retained, within-block, locally equal-input and strictly guaranteed edges are distinct properties.

Among 3,506 retained DICE edges, 3,484 have a local equal-input witness, including 511 without a strict passage-start guarantee; 22 have no local witness. Among 3,672 retained K0 edges, the corresponding counts are 3,661, 470 and 11. Multiple body pairs support 3,506 DICE and 3,659 K0 retained edges. [ANATOMY](../results/disjoint_filter_independent_replication_20261030/ANATOMY.json) and SUMMARY contain the full counters and intervals.

## Replay, correction and scope

Every executed carrier was independently materialized, re-encrypted and decoded: 32 pilot carriers / 32,864 characters and 128 main carriers / 131,456 characters. A separate slow window-pair oracle checked every pilot and main edge set. An empty owned tree regenerated nine main pairs spanning all nine books; exact packets, retained edges, truth classifications and measurements matched canonical JSON, with another 18,486 characters re-encrypted. See [REPLAY](../results/disjoint_filter_independent_replication_20261030/REPLAY.json). Tables and tests were rebuilt from compact rows.

The first rebuild selector failed on an unhashable book object; its first correction used the complete object, including a changing passage offset, and failed again. The original task's repeated-failure rule was applied and `FAILED_CONTROL` recorded. The owner subsequently explicitly directed continuation; the helper was repaired to use language and book ID, and the same frozen carriers and scientific rules were then rebuilt successfully. No main packets or filter were changed, and the original failure receipt is preserved in [REBUILD_CORRECTION](../results/disjoint_filter_independent_replication_20261030/REBUILD_CORRECTION.json). The final replication verdict depends on that explicit continuation after the original procedural stop.

The conservative UTC start was 08:17:33Z, with UTC elapsed charged as awake on the owner-described never-sleeping Mac. Stage boundaries are in [CLOCK](../results/disjoint_filter_independent_replication_20261030/CLOCK.jsonl); work stayed under the three-hour cap. Bulk remains in ignored repository-local generated storage with a [size/hash manifest](../results/disjoint_filter_independent_replication_20261030/GENERATED_MANIFEST.json) and [commands](../results/disjoint_filter_independent_replication_20261030/REPRODUCE.md). No Eye input, fitting, family exclusion, recovered bits, recovery or scoreboard credit is claimed. No shared ledger or map was edited.

NEXT: Test a separately predeclared synthetic filter that improves strict guaranteed-edge retention on independent sources while maintaining cross-block suppression.
