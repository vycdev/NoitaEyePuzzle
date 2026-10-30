# F2 unknown-action capability — step 364

Synthetic known-text capability only; no Eye data were read or fitted. There was no readable text: the source consists of random known tokens. This is not a family exclusion, an unknown-plaintext recovery gate, or authorization for an Eye run.

The pilot passed, and three paired main plants each produced a legal fit with one unknown action. No fit was found at two or four unknown actions within the cap. The 30 projected-set comparisons, fresh toy controls, full-size controls, replay, and reconstruction passed, with one control-ordering deviation described below.

## Frozen design

F2 uses the step 344 support/image construction and exact distance/parity CEGAR, universal no-double condition, supplied-cycle conjugation, and CaDiCaL195 seed 344000000 with 500-conflict slices. Known plaintext and ciphertext, S, readers, and all but the declared actions were supplied; the initial deck and unknown actions were variables. Label sets were {0}, {0,1}, and {0,1,2,3}. No generating deck, hint, warm start, unknown-action restriction, or retained clauses was supplied. Source: three bodies of 98/102/117 random tokens with shared prefix 24, legal EN27/N83/m8 keys; the initial deck was randomly permuted, unknown to the solver. The three levels share each plant. Protocol and code hashes were frozen before the pilot draw in PROTOCOL_364.json; the fixed serialized curve/table route was rehearsed before the pilot. Each fresh worker had 300 seconds including construction, 8 GiB high-water guard, and 7.5 GiB sampled-RSS guard.

## Controls and limitation

30/30 exact projected sets matched the complete physical-oracle sets, across ten fixtures and zero/one/two unknown settings; each returned witness was physically replayed. 8/8 fresh toy cases passed, including valid partial keys and fixed-action parity violations in both original and conjugated coordinates. 4/4 N83 tests passed: supplied key with unknown deck, illegal parity, excess distance, and contradictory reset observation. Serialized SAT, timeout and induced worker-memory UNKNOWN routes passed; duplicate, missing and corrupted results were rejected. The memory test deliberately lowered the guard only in the control.

**Ordering deviation:** the fresh partially fixed toy excess-distance case was omitted before the pilot and main draws. The full-size excess-distance control had passed before either draw. The missing toy case passed after all main outputs were sealed (distance 4 versus m=2); it cannot retroactively satisfy the prescribed pre-main ordering. Treat the curve as descriptive with this protocol deviation, not a fully compliant binding-gate result.

## Pilot and paired main results

Pilot seed 364010000: SAT, 49.728 s, peak 0.948 GiB; the generating witness was physically replayed after the output seal. All three main plants used seeds 364100000–364100002.

| Seed | Unknown | Status | Total s | Build s | Search s | Verify s | Peak GiB | Variables | Clauses | CEGAR cuts | Conflicts |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 364100000 | 1 | SAT | 224.435 | 21.776 | 202.362 | 0.021 | 0.976 | 590624 | 3569364 | 169 | 208669 |
| 364100000 | 2 | UNKNOWN | 300.402 | 21.182 | 278.960 | ? | 1.029 | 613038 | 3690781 | 0 | 473381 |
| 364100000 | 4 | UNKNOWN | 300.542 | 27.510 | 272.732 | ? | 1.451 | 668282 | 3987599 | 0 | 307163 |
| 364100001 | 1 | SAT | 253.326 | 23.039 | 229.958 | 0.018 | 0.900 | 611829 | 3682338 | 0 | 227773 |
| 364100001 | 2 | UNKNOWN | 300.627 | 22.793 | 277.497 | ? | 1.444 | 675539 | 4013499 | 0 | 129819 |
| 364100001 | 4 | UNKNOWN | 300.413 | 36.826 | 263.195 | ? | 1.717 | 745023 | 4381789 | 0 | 137742 |
| 364100002 | 1 | SAT | 163.440 | 38.930 | 123.933 | 0.016 | 1.211 | 610909 | 3671987 | 0 | 25459 |
| 364100002 | 2 | UNKNOWN | 301.417 | 39.225 | 261.743 | ? | 1.215 | 628091 | 3767788 | 0 | 78163 |
| 364100002 | 4 | UNKNOWN | 300.788 | 34.894 | 265.358 | ? | 1.737 | 739079 | 4346590 | 0 | 117710 |

One unknown: 3/3; two unknown: 0/3; four unknown: 0/3. Every non-SAT case was UNKNOWN due to time; there were no memory UNKNOWNs or UNSAT results in the main curve. The paired pattern was SAT/UNKNOWN/UNKNOWN on each plant. Elapsed process time includes startup and may slightly exceed 300 seconds; killed-worker progress, when present, is a lower bound and unavailable counters are unknown. The search column is reported worker time minus construction time, not independent CPU time. Verification time is from a separate post-seal physical replay.

The three selected legal keys independently decoded and re-encrypted all 951 observed tokens, honoring every supplied component. All three recovered the generating unknown action; two used different initial decks, illustrating why key identity was not the success rule. Per-label token occurrences and distinct observed preceding-ciphertext pairs are in REGENERATION.json. TRANSITIONS.json also counts distinct physical position transitions along observed card paths, computed from the generating keys after sealing; these hidden positions were not supplied to the solver.

Pilot and all three main source/key packets and fixed projections regenerated exactly. The generating witnesses and selected keys passed physical replay, and complete curve JSON and table rebuilt identically from closed, hash-checked receipts in an initially empty destination. Timing of the supplemental distance toy is the only identified binding-order deviation. No population, scaling, exclusion, readable-text, or owner-gate claim follows.

## Reproduction and artifacts

Code and compact receipts reside in results/f2_unknown_action_capability_20261030/. INPUT_PROVENANCE.json pins copied fixture/oracle inputs and original 344 code; PROTOCOL_364.json pins the final scientific closure. GENERATED_MANIFEST.json records sizes and SHA-256 for ignored bulk. Commands and restrictions are in REPRODUCE_364.md. Full reruns would generate new timing receipts and require the same 300-second caps; rebuild uses the closed serialized outputs.
