# Step 1255 — lane 2 pending rows

The lazy-nogood solver passed exact correctness checks but did not improve the largest two-plant rung over frozen 1253: both reach k=4.
No new readable text appeared, the conditional cohort was ineligible, and the full-family known-letter minimum remains unestablished.

|Tier 1 hypothesis|Test and expected observation|Result|Numerical evidence|
|---|---|---|---|
|SWAPCEGAR1255: incremental support-cell CDCL with exact simulation nogoods improves the B-supplied one-swap scale boundary.|Pushed solver freeze, same two fresh EN/FI plants for new/frozen1253 at k=4/8/16/26; require complete legal nine-body replay in300s.|UNCLEAR for family; no scale improvement in this pilot; no exclusion, SIGNAL or gate credit.|New: 2/2 at k=4, 1/2 at k=8, 0/2 at k=16, 0/2 at k=26. Baseline: 2/2 at k=4, 1/2 at k=8, 0/2 at k=16, 0/2 at k=26. Both k*=4. English new solver stalls after its first proposal at k8/16/26. Lost terminal counters are reported separately from initial-proposal replay.|
|SWAPCEGAR1255 semantic qualification.|Known-key simulator replay, exhaustive reduced solution sets and direct clause checks, two faults.|PASS; semantics only.|10,270 characters;18 sets/22,152 complete keys;1,817,655 antecedent checks;8,424 solution/clause checks;2/2 faults rejected.|

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-10|1255|SWAPCEGAR v1|B supplied, s=2, k=4/8/16/26; 83 cards/A27; space swap supplied|Not established; all 98–136 letters/body (1,027 total) supplied; no qualifying four-plant cohort|300s/call; conditional 600s cohort ineligible|

B supplied gives more than the family allows; q, all plaintext and all other swaps are also supplied. Nominal k counts absent letters; FI k8 uses only four unknown letters. No shared ledger/map edit.

Report: [SWAPCEGAR](../SWAPCEGAR_20261110.md). Receipts: `results/swapcegar_1255_20261110/`.

NEXT: Prove and add conditional forced-partner clauses to SWAPCEGAR on reduced exhaustive decks, then test fresh k=8 plants with B supplied.
