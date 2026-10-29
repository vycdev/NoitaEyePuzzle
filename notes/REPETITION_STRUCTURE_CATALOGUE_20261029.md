# Repetition structure catalogue — October 29, 2026

**No readable Eye text appeared. The dose-calibration gate stops this attempt: only 4/16 cells reach a median of 12–26 passages, below the required eight-cell minimum to continue. There is no power pilot, main catalogue or Eye lookup.** This is a source-generation/calibration failure, not evidence excluding a cipher mechanism.

Owner/orchestrator Tier 1. Conservative UTC start **2026-10-29T01:03:15Z**; hard limit four hours of measured awake time, including delivery. Python monotonic checkpoints conservatively charge the initial UTC interval and take the larger of monotonic and UTC elapsed time on the owner-declared never-sleep Mac. [Clock](../results/repetition_structure_catalogue_20261029/CLOCK.jsonl), [base](../results/repetition_structure_catalogue_20261029/CLOCK_BASE.json). Stage 1 research runs 01:06:49.752–01:07:19.617 UTC, **29.864 seconds** after initial inspection and implementation; stage 2 runs 01:08:11.960–01:10:22.102 UTC, **130.142 seconds**. Calibration finishes at **427.102 measured seconds** from start. Stage 3/4 skip checkpoints and housekeeping remain within the same cap; the final clock receipt records delivery checks.

## Counter and generator checks

The new [counter](../scripts/repetition_counter_20261029.cpp) preserves the step-64 code in place and adds an optional `above` argument. It uses cycle length **≤8**, exactly the published executable statistic. It stops immediately at the first certified **1,381st closure** or **2,381st noncommuting relation**, returning status `ABOVE` and partial lower bounds. The other cycle-dependent counts then remain censored. `exact` mode retains the original complete counting behavior, with explicit time/node caps. [Native detector/counter adapter](../scripts/repetition_fingerprint_20261029.cpp).

The 32 regression packets are fixed before testing: step-64 pure rotation and anchor-site, doses 0/1, trials 0–7. **32/32 agree, zero mismatches**: **14 ABOVE** and **18 exact below-threshold** records. Every below-threshold closure, relation, off-overlap and timed count is unchanged. Every ABOVE lower bound is no greater than its complete count and exceeds at least one threshold. Both exit branches are exercised: ten closure exits and four relation exits. There are **0/64 time/node caps** across the 32 exact plus 32 early counter calls; the early-mode ABOVE rate is **14/32 = 43.75%**, a regression rate only. [Regression receipt](../results/repetition_structure_catalogue_20261029/COUNTER_REGRESSION.json).

The [generators](../scripts/repetition_structure_20261029.cjs) preserve all nine body lengths and every opening/fork character. R1 uses a same-book phrase of uniform length 24–40, independent Bernoulli p membership per body, and a uniform legal insertion position. R2 proposes k distinct same-book phrases of uniform length 24–40, each on a uniform pair, or a triple with probability 1/4, then places nonoverlapping copies in random order with uniform slack gaps. Every final retained copy is checked directly in the plaintext. Both use the unchanged step-63 nine-book source sampler, normalization, opening tree and 12% substitutions before insertion; draws are with replacement, reused across cells. No disjoint-book or unseen-corpus claim.

**R2 feasibility is a material source-law limitation.** There are only **867 unprotected plaintext positions**. A k=16 proposal requests an average **1,152 copied characters**; even length-24 copies allow only 32 separate copies across the nine bodies, so any triple at k=16 is impossible without overlap. To keep every inserted copy intact, this implementation rejects infeasible whole plans before encryption/detection, with a frozen bound of **4,096 attempts per packet**, then returns `UNPACKABLE`. Accepted R2 plans therefore follow the requested proposal **conditioned on physical fit**, rather than the unconditional pair/triple law. No detector outcome enters rejection. This deviation was recorded before calibration; the high-dose failure must not be presented as a cipher failure or repaired by silently overwriting phrases.

Generator checks: **256 deterministic replays**, **219 successfully placed test packets**, **1,246 final copies / 224,913 plaintext characters checked**, and **32 complete supplied-key encoder/decoder round trips**. The other 37 unit-test plans are explicitly UNPACKABLE; they do not count as passed placement tests. [Controls](../results/repetition_structure_catalogue_20261029/GENERATOR_CONTROLS.json). No decoder was fitted, and known synthetic source text supplies no Eye-recovery credit.

## Calibration and frozen choices

The [plan](../results/repetition_structure_catalogue_20261029/PLAN.json) is written before calibration; source/key/phrase seed ranges, tie breaking, missing-data treatment and stop rules are explicit. Calibration uses trials **10,000–10,023**, 24 requested plants per mechanism/structure/dose, with at most two single-thread native workers plus a waiting controller. All nine pinned books are present and hash-checked. There are no mechanism substitutions: `nonabelian_letter_permutations` is the step-63 name for `full_xgak`; `U1_register1` / `U4_packet36` are the requested U1_reg1 / U4_pkt36 aliases, and the cycle-three law is `cycle83_cycle3_50`.

Of **1,728 requested packets**, **1,432 are generated, round-trip checked and measured** with the frozen independent detector; **296 are UNPACKABLE**, all in R2 at k11/k16. No counter runs on the calibration plants because this stage requests passages only. Only doses with all **24/24** valid measurements are eligible; choose the smallest absolute median distance from 18, breaking ties toward the lower dose. A chosen dose is calibrated only if its median lies in [12,26]. [Full ladder/ranges/placement costs](../results/repetition_structure_catalogue_20261029/CALIBRATION.json), [chosen doses](../results/repetition_structure_catalogue_20261029/DOSES.json), [dose commitment](../results/repetition_structure_catalogue_20261029/DOSE_FREEZE.json).

| Mechanism | R1 chosen p | Median passages | In [12,26]? | R2 chosen k | Median passages | In [12,26]? |
| --- | ---: | ---: | --- | ---: | ---: | --- |
| pure_rotation | 0.75 | 23.5 | yes | 7 | 11 | no |
| cycle83_anchor_site | 0.5 | 12.5 | yes | 7 | 10.5 | no |
| cycle83_swap1_100 | 0.5 | 12 | yes | 7 | 11 | no |
| cycle83_cycle3_50 | 0.75 | 25 | yes | 7 | 11.5 | no |
| nonabelian_letter_permutations | 0.5 | 11 | no | 7 | 11 | no |
| U1_register1 | 0.75 | 1 | no | 7 | 1 | no |
| U2_3x5 | 0.15 | 0 | no | 2 | 0 | no |
| U4_packet36 | 0.75 | 8 | no | 7 | 3.5 | no |

Numbers below are median passages, followed by the number successfully placed and measured. Partial medians at k11 are descriptive and ineligible; they are not substituted for 24-plant doses.

### R1 ladder

| Mechanism | 0.15 | 0.3 | 0.5 | 0.75 |
| --- | ---: | ---: | ---: | ---: |
| pure_rotation | 0 (24/24) | 2 (24/24) | 7.5 (24/24) | 23.5 (24/24) |
| cycle83_anchor_site | 2 (24/24) | 5 (24/24) | 12.5 (24/24) | 32 (24/24) |
| cycle83_swap1_100 | 2 (24/24) | 3 (24/24) | 12 (24/24) | 31.5 (24/24) |
| cycle83_cycle3_50 | 1 (24/24) | 2 (24/24) | 7 (24/24) | 25 (24/24) |
| nonabelian_letter_permutations | 3 (24/24) | 3 (24/24) | 11 (24/24) | 27.5 (24/24) |
| U1_register1 | 0 (24/24) | 0 (24/24) | 0 (24/24) | 1 (24/24) |
| U2_3x5 | 0 (24/24) | 0 (24/24) | 0 (24/24) | 0 (24/24) |
| U4_packet36 | 2.5 (24/24) | 3 (24/24) | 4.5 (24/24) | 8 (24/24) |

### R2 ladder

| Mechanism | 2 | 4 | 7 | 11 | 16 |
| --- | ---: | ---: | ---: | ---: | ---: |
| pure_rotation | 3 (24/24) | 6.5 (24/24) | 11 (24/24) | 13 (11/24) | unavailable (0/24) |
| cycle83_anchor_site | 6.5 (24/24) | 9 (24/24) | 10.5 (24/24) | 14 (11/24) | unavailable (0/24) |
| cycle83_swap1_100 | 5 (24/24) | 10 (24/24) | 11 (24/24) | 15 (11/24) | unavailable (0/24) |
| cycle83_cycle3_50 | 4.5 (24/24) | 7.5 (24/24) | 11.5 (24/24) | 12 (11/24) | unavailable (0/24) |
| nonabelian_letter_permutations | 5 (24/24) | 8 (24/24) | 11 (24/24) | 13 (11/24) | unavailable (0/24) |
| U1_register1 | 0 (24/24) | 0 (24/24) | 1 (24/24) | 1 (11/24) | unavailable (0/24) |
| U2_3x5 | 0 (24/24) | 0 (24/24) | 0 (24/24) | 0 (11/24) | unavailable (0/24) |
| U4_packet36 | 2 (24/24) | 3 (24/24) | 3.5 (24/24) | 6 (11/24) | unavailable (0/24) |

Each R2 dose has the same placement validity across mechanisms because the source/phrase plans are paired. At k2/k4/k7/k11 the retained triple counts are **9/48, 22/96, 26/168 and 13/121** phrases, respectively; these differ from the proposal probability 1/4 because of fit conditioning and finite sampling. k11 needs 81,230 proposed plans for 11 successes and 13 bounded failures; k16 needs 98,304 proposals for 24 bounded failures. k7 completes all 24 in 172 proposals. These are exact generator-work figures per mechanism; the same plans are reused across mechanisms.

## Stopped stages and statistical limits

**Power coverage and separation: unavailable, zero power plants generated.** Within-mechanism R1/R2 separation is also unavailable. **Compatible Eye cells, per-feature Eye ranks, bits removed, mechanism-versus-structure variance, R1/R2 closure/passage medians and relation/passage medians: unavailable.** No main plants, dose-zero controls or positive-control cohort are generated. Main cap/ABOVE rates are unavailable, not 0%. The 120-second packet cap and ABOVE policy were prepared, but never applied to a main cohort. [Stop receipt](../results/repetition_structure_catalogue_20261029/STOP.json), [guard checks](../results/repetition_structure_catalogue_20261029/GUARD_CHECK.json).

The prospective joint rule in PLAN uses 64 pilot plants per cell split 16 reference / 32 calibration / 16 held-out, five features, inclusive two-sided rank depth on log1p closure/passage and relation/passage plus off-overlap agreement share, extras/passage and maximum offsets. Split-conformal rank-product calibration supplies joint 95% predictive containment; power requires ≥90% pooled own-cell coverage and ≥80% rejection for some ordered pair. ABOVE means +infinity for both ratios; undefined/censored off-overlap share gets conservative interval support [0,1]; caps stay unavailable. Prepared main splitting is 64 reference / 192 calibration from 256 plants: nominal per-feature rank resolution 1/257 and joint resolution 1/193. These are **prospective, unmeasured resolutions**, not attained p-values. No final stage-3 PROTOCOL/FREEZE is issued after this gate failure.

If a future cohort includes ABOVE, variance in uncapped log ratios cannot be computed exactly; the plan would report that limitation and a separately labeled ordinal sensitivity rather than drop censored cases. This also remains unmeasured. The draft stage-3/4 implementation was not exercised beyond its early guards and earns no statistical validation. The sole allowed published Eye receipt was never opened, read, hashed or scored. Historical task/notes already supplied the reference vector and ratios; this attempt adds **zero Eye contact** and no raw ciphertext/map access.

## Delivery and preservation

Owned paths are the new `scripts/repetition_*_20261029.*`, this result directory, this note, IDEAS, and the existing research-map/README brief. Implementation occurs in `results/repetition_structure_catalogue_20261029/generated/checkout` on an isolated branch based at ca0e69bd. Existing counter/detector/encoder/protocol files and AGENTS are unchanged. The 98% plus proven-equivalence recovery gate is preserved, with zero recovery-gate credit, new cipher SIGNAL or Tier 2 promotion. No private fixture, scratch search, game/save/login access, installation/download, contact, external research post, unrelated-process intervention, power/event-log access or persistent setting change occurs. All writes/caches/bulk are repository-local; all helpers are awaited. Python is invoked by its venv absolute path because the tool shell did not expose the `python` alias.

[Source audit](../results/repetition_structure_catalogue_20261029/SOURCE_AUDIT.json), [bulk hash/size manifest](../results/repetition_structure_catalogue_20261029/GENERATED_MANIFEST.json), [reproduction](../results/repetition_structure_catalogue_20261029/REPRODUCE.md). Pending IDEAS rows are folded and removed if present; the daily summary has five full sentences. Research-map, artifact-budget and pre-publication checks are recorded in CHECKS.json; the final response and Git history record publication. AGENTS receives no new Completed section.

NEXT: Pre-register a packing-feasible sparse-phrase dose ladder and calibrate it on fresh synthetic plants before another fingerprint power pilot.
