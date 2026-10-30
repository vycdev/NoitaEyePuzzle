# Stationary A3 first-return replication — step 590

**AGREES.** Independent synthetic-only full-word physical enumeration and killed-relative-state DP reproduce all three step 437 stationary-input counterexamples and the step 490 A2 witness. No readable text appeared or was sought. One valid example refutes universal falling first-return hazard; the new panel frequencies describe only the specified 48 keys, not all permutation keys or natural prose. There was no Eye access or fitting, origin test, key-bit reduction, recovery-gate credit, or Tier 2 promotion.

## Scope and timing

Queue 277, owner-directed lane 7. Start 2026-10-30 08:05:44 UTC, three-hour awake cap; the Mac is described as nonsleeping, so UTC elapsed is charged. Duplication precheck inspected IDEAS and the research map: step 490 and its independent A2 action-class census are existing work, not this A3 fork/source panel. Producer definitions and tables were read, but no producer counter, DP, classifier, or report routine was imported. Control stage finished 08:06:34; largest N9 pilot 08:06:47; full study 08:06:53–08:10:38; clean rebuild 08:10:43–08:14:27; summary checkpoint 08:14:38 UTC. One numerical worker, numerical pools set to one. The initial invocation `python` was unavailable; the venv interpreter was used, with no computation lost. One harness refinement before the final controls explicitly calculated the geometric survival chain and checked risk mutation; controls were rerun successfully before the pilot. After the main run, a storage-only edit put the rebuild in its own empty subdirectory; the algorithm and frozen settings did not change. At 08:15:24 the same mutation controls were additionally asserted on the A2 witness and the controls passed again; the main tables were unaffected.

The N9 pilot took 0.724 seconds for one key/fork with all laws and validation; twice the projected 306 key/fork configurations took 443.27 seconds, plus the required 1,200-second delivery reserve, within the 10,736 seconds then remaining. [Controls](../results/stationary_a3_first_return_replication_20261030/CONTROLS.json), [pilot](../results/stationary_a3_first_return_replication_20261030/PILOT.json), [frozen specification](../results/stationary_a3_first_return_replication_20261030/SPEC.json), [full summary](../results/stationary_a3_first_return_replication_20261030/SUMMARY.json), and [code](../results/stationary_a3_first_return_replication_20261030/run590.py) give the receipts.

## Definitions and controls

Decks map sites to labels. Starting from the identity, the fork emits at readers for unequal letters and then applies the corresponding actions; lag 1 is the next emission. Each suffix word is emitted before its update. For arbitrary two input letters a,b, the independently implemented relative state is Δ = D⁻¹E, return iff Δ(r_b)=r_a, and Δ' = U_a⁻¹ Δ U_b. For a shared suffix a=b. The physical implementation carries both complete decks, independently checks one fixed label relabelling on every tick, verifies unequal postfork decks never merge, and checks the all-reader no-double property. Equal-action forks remain in the panel and are tracked as equal decks, rather than falsely called nonmerging unequal decks.

Physical enumeration uses integer weights for full words; the separate DP propagates both unconditional and killed relative-state distributions. The three arrays are unconditional occupancy, first-event risk and first events, on a common full-word denominator. First events remove subsequent risk, while occupancy counts repeated returns. Early and late hazards divide summed event masses by summed risk masses for lags 1–4 and 5–8 respectively; H is late/early. Undefined denominators, including a zero early event rate for H, remain null. Hazard-curve classification is strict nondecreasing or nonincreasing with at least one strict step, constant, nonmonotone, or undefined if any lag has zero risk. Pooled H>1 is a separate property and does not imply a monotone curve.

Abstract fixtures check immediate all-return and zero later risk, no return, an event at lag 4, repeated returns, and right censoring; a one-state killed chain gives eight hazards 1/2, and the equal mixture of geometric hazards 1/4 and 3/4 gives 1/2 then 3/8. Full-word A3 N7 and A2 physical/DP controls agree at all eight lags; reversed conjugation, emission-after-update and recurrent-opportunity-as-risk mutations are detected. Serialization and empty-storage rebuild were rehearsed. Quasi-stationarity is a property of the fork-conditioned killed state, not a consequence of stationary iid source letters.

## Archived witnesses and convention

Step 437 uses fork (0,1), readers (0,2,4), and a uniform three-letter shared suffix. Its prefix-sized tables multiply each lag by 3^(8−lag) before pooling. Our full-word masses use that same weighting; no convention discrepancy was found, and every risk and first-event value matches exactly.

|N|Early hazard|Late hazard|H = late / early|
|---:|---:|---:|---:|
|7|32/99|1136/3111|2343/2074|
|8|31/291|859/6672|83323/68944|
|9|7/30|1691/4686|8455/5467|

The A2 control under its own uniform law gives **13/32**, **45/92**, H **360/299**, with 256 full words. The three archived A3 keys were each checked for all six ordered unequal forks and all three source laws, over 118,098 physical suffix paths. With fork (0,1), H remains above 1 under weights (3,2,1) for all three keys; under (6,1,1), it falls below 1 for N7 and N8 but remains above 1 for N9. For N7 the four ordered forks involving letter 2 have undefined H; for N9 fork (0,2) has H=803/1890 under uniform input. Reversing a fork preserves equality and the results. Exact full fork/law ratios appear in SUMMARY.json.

## Frozen fresh panel

The generator independently shuffles three permutations using Python `random.Random(590000000+N)`, rejecting the entire proposed key only when `U_a(r_b)=r_a` for any readers a,b. It accepts the first 16 keys for each N, with no hazard selection: 16/113, 16/70, and 16/67 proposals for N7, N8, and N9 respectively. Readers are (0,2,4); all six ordered unequal forks are used. Every fork uses all 3^8=6,561 words under weights (1,1,1), (3,2,1), and (6,1,1), corresponding to probabilities (1/3,1/3,1/3), (1/2,1/3,1/6), and (3/4,1/8,1/8). This is 1,889,568 fresh physical paths, 5,668,704 weighted word cases and 864 exact DP/physical vector comparisons. The same physical paths contribute to all three laws. No stronger sampling or random-family claim follows from these rejection counts.

|N|H>1 fork/law cells, uniform / medium / skew|H defined, each law|Uniform reference-fork H>1 keys|Of those, all forks uniform|Of those, all laws at reference fork|Of those, all 18 cells|
|---:|---|---:|---:|---:|---:|---:|
|7|26 / 28 / 32|56/96|2|0|2|0|
|8|34 / 42 / 46|72/96|6|2|4|1|
|9|38 / 36 / 30|64/96|6|0|4|0|

The reference fork is ordered (0,1). Undefined H cells are not counted as H>1. Full-curve classifications for the uniform law, out of 96 ordered fork cells per N: N7 4 rising, 0 falling, 50 nonmonotone, 42 constant, 0 undefined; N8 2 rising, 0 falling, 66 nonmonotone, 26 constant, 2 undefined; N9 4 rising, 0 falling, 60 nonmonotone, 32 constant, 0 undefined. Other laws and all exact per-lag masses are in the receipts. Curve undefined and H undefined have different denominators and therefore different counts.

## Rebuild and preservation

The entire panel, including archived keys, was regenerated from the frozen spec and seed rule into initially empty owned storage and compared as canonical JSON: **AGREES**, including every physical/DP assertion. [Manifest](../results/stationary_a3_first_return_replication_20261030/GENERATED_MANIFEST.json) pins both generated outputs by size and SHA-256. To regenerate from repository root, using the supplied Python 3.12 environment and one worker:

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export TMPDIR="$PWD/results/stationary_a3_first_return_replication_20261030/generated"
/Users/vycdev/eyeloop/venv/bin/python results/stationary_a3_first_return_replication_20261030/run590.py control
/Users/vycdev/eyeloop/venv/bin/python results/stationary_a3_first_return_replication_20261030/run590.py main
rm -f results/stationary_a3_first_return_replication_20261030/generated/empty_rebuild/panel.json
/Users/vycdev/eyeloop/venv/bin/python results/stationary_a3_first_return_replication_20261030/run590.py rebuild
/Users/vycdev/eyeloop/venv/bin/python results/stationary_a3_first_return_replication_20261030/summarize590.py
```

Generated bulk is ignored and confined to the owned task directory. Producer files, shared ledgers and maps were preserved. No private fixture, historical answer, game, saves, login, install, external contact or post, other-process intervention, setting or power/event log was accessed. The standing 98%-plus-proven-equivalence recovery gate remains unchanged.

NEXT: Analyze why some fixed-action fork pairs have undefined pooled H or constant first-return hazards, using fresh synthetic keys and exact relative-state graph structure.
