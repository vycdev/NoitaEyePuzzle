# Independent passage-corruption rebuild — step 302

No readable text appeared or was sought. The independent, informed same-data rebuild produced 320/320 synthetic observations; its pooled joint-six counts are **43, 35, 21, 18, 13 of 64** at quotas 0, .10, .25, .50, .75. Its frozen comparator found zero differences in its compared scientific row fields and item tables, with no differing closure statuses. This is a descriptive fixed-cohort measurement, not a new source cohort or blinded replication.

## Results

| Quota | Passage | Extras | Offsets | Closures | Noncommuting | Triangle | All six |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 61 | 62 | 64 | 59 | 62 | 45 | 43 |
| .10 | 59 | 62 | 63 | 57 | 61 | 39 | 35 |
| .25 | 58 | 62 | 58 | 56 | 59 | 28 | 21 |
| .50 | 55 | 62 | 54 | 53 | 57 | 23 | 18 |
| .75 | 50 | 60 | 51 | 49 | 53 | 18 | 13 |

Each count is out of 64. English joint counts are 21/17/11/9/6 of 32 and Finnish counts 22/18/10/9/7 of 32. All six items, both strata, exact conditional iid reference intervals and paired gains/losses appear in [TABLES.json](../results/corruption_sensitivity_independent_rebuild_20261029/TABLES.json). Fixed books, balanced strata and repeated use of packets across quotas do not establish an iid pooled population or independent quota observations.

| Quota | Selected original witnesses | Finally broken original witnesses | Incidentally broken, outside selection | Selected restored | Newly detected | Median broken fraction | Median edits |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 | 0 | 0 | 0% | 0 |
| .10 | 207 | 1,029 | 822 | 0 | 831 | 42.0% | 3 |
| .25 | 561 | 1,664 | 1,106 | 3 | 1,321 | 68.5% | 5.5 |
| .50 | 1,157 | 2,071 | 922 | 8 | 1,540 | 87.0% | 8 |
| .75 | 1,738 | 2,250 | 534 | 22 | 1,581 | 96.6% | 10 |

There are 2,350 original witnesses across the 64 packets. Fractions are calculated per packet before the median. Later overlaps can restore a selected witness, and new passages can appear, so selection quota is not final damage and no monotone structure loss is assumed. All 3,663 selected actions match the frozen lexicographic policy; no target is unbreakable, no edit violates opening protection, and no adjacent doubles occur. In four rows the predecessor's `protected_conflicts` field counts two clipped candidate positions, not edits at protected positions; the supplementary independent recount agrees.

Closures returned EXACT/AT_LEAST/UNKNOWN counts 5/59/0, 7/57/0, 8/56/0, 11/53/0 and 15/49/0 respectively. UNKNOWN is not a numerical zero and cannot count as a hit. Thresholds are 18/13/4/69/119/25, with zero triangle conflicts required. Every emitted closure, noncommuting and triangle certificate was checked by a separately written verifier. The predecessor certificate audit checked 57,525 certificate components; the post-seal supplementary audit also checked 36,781 new noncommuting certificate entries for the historical-pair exclusion. No certificate discrepancy was found.

## Design, verification and qualifications

The six named predecessor metadata files matched `bb66a741`. The original observation stream matched the required 4,676,546-byte SHA-256 `3a41b0f26c12411bad8b8a800f89cbfc942717a265fc5d5ccf3f2aec18c54bf8`; the named baseline stream matched 19,134,241-byte SHA-256 `2c1d154f1c4a9c69b5547f16e62ce9b3b977cffc3aeb6ac55b3d8a11b1a2a370`. The first 32 English and 32 Finnish identities matched the selector, and separately written forward replay reproduced 64/64 baselines and 65,728 characters. The extractor parsed full predecessor records, which necessarily exposed their scores and statuses, but the design file retained only original coordinates/order, selected IDs and edit actions. This is informed verification; there is no outcome-blinding claim.

A direct aligned partial-bijection scan redetected complete catalogues. A separately written first-occurrence-signature checker verified every emitted passage, its attributes and boundary maximality; p0 catalogues matched all original passage identities and ordering. The reconstruction checked quota floors, shuffled nested selections, original reset for every quota, protected openings, allowed labels and action-time versus final break status. The new scorer and verifier independently recount uncapped graph quantities; closure uses the original 20,000,000-node cap and stops at 69. Action choices were separately recomputed against the ordered single/two-site policy. Damaged strings are not claimed to re-encrypt with the baseline key.

An eight-packet development probe preceded formal rehearsal; it is not the formal pilot. Before the main run, serialized tests rejected missing, duplicated, truncated, edited, denominator and status corruption, protected/clipped mutations, three false graph certificates, and a score mutation after recomputing its fixture hash. Reloaded synthetic fixtures checked an empty catalogue, a breaking carrier that changed passage count, global relabelling invariance, and a simple restoration. A predecessor-format comparator fixture and the actual report writer passed; the detector output regenerated byte for byte on the development probe. The formal eight-packet/40-observation pilot passed in 17.49 seconds; twice the scaled pilot time plus the 1,200-second reserve was 1,479.8 seconds, within the remaining cap. [Pilot](../results/corruption_sensitivity_independent_rebuild_20261029/PILOT_V1.json), [freeze](../results/corruption_sensitivity_independent_rebuild_20261029/FREEZE_V1.json) and [controls](../results/corruption_sensitivity_independent_rebuild_20261029/CONTROLS.json) preserve this ordering.

The 320 new rows and tables were closed and hashed before comparison with the authenticated predecessor outputs. The frozen comparator found zero differences for the checked passage bodies/catalogues, graph fields, action totals and item counts, intervals and paired changes. A separate **post-seal** audit checked additional action statuses, clipping counts, certificate metadata, aggregate ranges and historical exclusions, with zero remaining differences; it is not represented as part of the pre-pilot frozen comparator. The first version of that supplementary audit misinterpreted four clipped candidate counts and later treated an undefined fraction as an object of nulls; these were audit schema mistakes, corrected and rerun without changing the frozen measurements. Clean regeneration in a separate owned directory reproduced the measurements, closed rows and tables byte for byte. See [comparison](../results/corruption_sensitivity_independent_rebuild_20261029/COMPARISON.json), [supplementary audit](../results/corruption_sensitivity_independent_rebuild_20261029/POSTHOC_AUDIT.json) and [regeneration](../results/corruption_sensitivity_independent_rebuild_20261029/REGENERATION.json).

**Preparation limitations:** the first attempt replayed selected baseline packets before writing its owned copy; the corrected preflight wrote the selected baseline copy before replay, but the full authenticated original streams were read directly from their source clones rather than first copied in full. The pre-main tiny no-action fixture reasoned from an empty set of protected sites; a subsequent actual-chooser no-single/no-two fixture was run only post-seal. The pre-main clean regeneration rehearsal covered detector measurements, while the full finalizer/table clean regeneration occurred after main. These are ordering/coverage deviations, not repaired retroactively by the later checks. The original step 282 preparation-order qualification and its informed same-data continuation remain unchanged; see [its report](STRUCTURE_FLOOR_CORRUPTION_SENSITIVITY_20261029.md).

Started 2026-10-29 20:48:17 UTC under the three-hour awake cap; the Mac is owner-described as non-sleeping. One worker and numerical pools of one were used. No Eye arrays, private fixture or historical answer were read or fitted. The results do not establish physical cipher robustness, a universal covariance obstruction, source rescue, an Eye likelihood, weights, key-bit reduction or recovery-gate credit. Commands, dependencies and ignored bulk hashes are in [REPRODUCE.md](../results/corruption_sensitivity_independent_rebuild_20261029/REPRODUCE.md) and [MANIFEST.json](../results/corruption_sensitivity_independent_rebuild_20261029/MANIFEST.json).

NEXT: Run a freshly frozen source-cohort corruption sensitivity study with the full production-path and impossible-edit fixtures rehearsed before its pilot.
