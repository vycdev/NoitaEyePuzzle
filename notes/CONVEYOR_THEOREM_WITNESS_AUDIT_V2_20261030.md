# Conveyor theorem witness audit V2 — step 552

No readable text appeared or was sought. The synthetic full-graph conveyor census is complete, the 12-arm K-resolved phase calculation agrees with steps 504 and 521, and the normalized rebuild passes. The requested “ratio above bound” rule flags **12/12 arms**, but this is not a violation of the theorem: its bound is a **lower** bound. All 12 ratios are above it as the theorem permits; **0/12 fall below it**. The audit corrects the scope of the prior step 543 pilot and the description of the supplied N8 witness, not the predictions of 504 or 521.

## Frozen census

All counts weight every ordered pair of distinct readers and every ordered pair of legal site permutations, via reader relabelling and stabilizer orbits. Universal no doubles means `U_a(r_b) != r_a` for all inputs `a,b`; it does not require each action to send both readers outside the whole reader bank. The fork is `(0,1)` at time zero and the reported output pattern uses the all-0 common suffix. The full-graph conveyor means no fixed-site visit by **either** reader along **any** binary common word of lengths 0–3, and at least one such visit at lengths 4–7. The separate suffix-only count requires four zero early bits and at least one late one. A rising pattern has strictly more returns at lags 5–8 than 1–4. The nonconveyor count uses the stronger full-graph definition.

| N | Labelled legal cases | Full-graph conveyors | All-0 suffix conveyors | Rising, nonconveyor | Minimum rising S2 |
|---|---:|---:|---:|---:|---:|
| 6 | 6,912,000 | 0 | 251,280 | 611,280 | 180 |
| 7 | 544,320,000 | 80,640 | 33,435,360 | 58,101,120 | 144 |
| 8 | 51,209,625,600 | 46,126,080 | 4,332,222,720 | 6,249,600,000 | 144 |

Full-graph counts include conveyors whose particular all-0 suffix does not rise: the rising full-graph subset has 0, 10,080 and 7,539,840 cases respectively. The exact `00001111` suffix has 0, 0 and 1,451,520 cases. The N8 example from 504 is a correct suffix witness, but reader 4 is already in its relative fixed set at path length zero; it is not a full-graph conveyor. This corrects an interpretation, not its eight output bits. N4/N5 literal enumeration validates both classifications. For every output mask, S2 and graph flag, the weighted frequency is in the N-specific census receipt.

S2 here is **36 times the number of returns in lags 1–32** for the hypothetical replication of this one pair-pattern over 36 uncensored pairs. It is not a measured nine-book statistic or a lower bound for unrelated sources. Orbit counts N6/N7/N8 are 28/52/90, with 13,440/187,200/2,721,600 representative action pairs. Total counts equal `N(N−1) × legal_actions²`.

## Twelve-arm phase table

Each paired book retains its own order-zero symbol counts and historical K histogram. The exact receipt for each arm includes all eight unequal/common lag contributions and individual weighted K=1,…,8 and K≥9 contributions for all nine books. Summing the K components exactly reproduces every book's phase totals. Books are equally weighted within language, then the two languages equally. The displayed `L/early` is the theorem's sufficient **lower bound** on the actual ratio; it drops nonnegative late unequal-phase returns. It is not an upper bound.

| Arm | Early | Late | Ratio | Lower bound L/early |
|---|---:|---:|---:|---:|
| ADD83 | .012082321 | .011104268 | .919051 | .332948 |
| AFF83 | .011995011 | .012054768 | 1.004982 | .414657 |
| BRAID | .032516612 | .032781387 | 1.008143 | .574399 |
| COR30 | .032535890 | .047249863 | 1.452238 | .895618 |
| CREASE | .050264905 | .063127033 | 1.255887 | 1.006315 |
| D41 | .022447876 | .021993208 | .979746 | .341173 |
| HUNT41 | .022350025 | .021349843 | .955249 | .375995 |
| JUG3 | .049536823 | .053330787 | 1.076589 | .811618 |
| PN41 | .036504316 | .039200349 | 1.073855 | .672942 |
| Q80 | .022787172 | .022492090 | .987051 | .342259 |
| THROAT | .050337074 | .067630639 | 1.343555 | 1.045287 |
| WARD40 | .027239858 | .030673926 | 1.126068 | .623303 |

**Requested literal discrepancy rule:** all 12 ratios exceed the displayed lower bound, so its literal above-bound criterion flags 12. **Mathematical theorem discrepancies:** zero, because `late = L + late_unequal` and `late_unequal ≥ 0`; a ratio below L/early would contradict the theorem. The sufficient threshold test `L ≥ 1.5 early` proves a 1.5 rise for none of these arms. Failing a sufficient condition does not rule out a rise.

## Controls, chronology and comparison

Start 2026-10-30 06:59:13 UTC, treated as awake time; final control and freeze before the authoritative census, 07:10:16; census checkpoint 07:10:17; phase checkpoint 07:27:27; rebuild start 07:27:39, final normalized comparison 07:43:25. The phase took about 17m10s, below 30m; the census took under two seconds, below 75m; preparation was under 45m. No sleep or power inspection was needed. Each expected control was printed before execution: N4/N5 literal versus symmetry-reduced and compiled mask/cost/graph census agree on 1,728/103,680 labelled cases; physical deck pairs, relative recursion, N6 literal source-word enumeration and the exact phase engine agree for K=1,4,8,9 with weights 1/3,2/3; a separate inverse-location check passes; wrong-reader, swapped-action and doubled-reader mutations are rejected; all 24 menu banks pass legality. Result comparisons and rebuilt JSON are round-tripped through JSON and compared in sorted-key form. See [controls](../results/conveyor_theorem_witness_audit_v2_20261030/CONTROLS.json), [freeze](../results/conveyor_theorem_witness_audit_v2_20261030/FREEZE.json) and [reproduction](../results/conveyor_theorem_witness_audit_v2_20261030/REPRODUCE.md).

A library load-path build issue and a pipeline syntax error were fixed before a successful run. Subsequent preparatory runs exposed that inherited 543 enumeration used the stricter condition `U_a(r_b)` outside the entire reader set, that the compiled cost census needed its own literal control, and that suffix-only witnesses did not establish the all-reader graph condition. Those runs and their earlier freezes are development only: the code was corrected, controls rerun, and the final freeze replaced before the authoritative census was rerun. An initial phase pass did not retain per-K components; the code was extended, controls rerun, and the final freeze, census, phase pass and rebuild rerun. Nothing from those earlier counts was used as the final census. The final output was sealed before historical numerical comparison.

**504: AGREES** for the 12 balanced early, late and ratio predictions, maximum absolute floating difference 2.220446049250313e−16; **521: AGREES** on all 36 corresponding exact fractions. No comparison of S2 or lags beyond eight is claimed for the phase table. **CORRECTS** the 543 pilot's overly restrictive legal-space scope and distinguishes 504's suffix witness from the stronger full-graph condition. An empty output directory and newly compiled binaries reproduced all normalized census and K-resolved phase JSON exactly; the rebuild uses the same frozen implementation, so it is a reproducibility check rather than a second independent implementation. [Comparison](../results/conveyor_theorem_witness_audit_v2_20261030/COMPARISON.json), [seal](../results/conveyor_theorem_witness_audit_v2_20261030/RESULT_SEAL.json) and the per-arm/per-N receipts retain the exact differences and results.

The finite no-double two-input result and order-zero/K surrogate predictions do not fit or exclude the Eye cipher. No actual Eye input, private fixture, recovery gate, game, login, external contact, installation or power settings were touched. No cipher signal or readable plaintext was produced.
