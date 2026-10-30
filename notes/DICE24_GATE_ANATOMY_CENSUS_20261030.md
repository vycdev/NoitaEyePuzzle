# DICE24 gate anatomy on the saved step 616 blocks

Step 634, lane 8, synthetic only. Started 2026-10-30 09:42:50 UTC; clock checkpoints and elapsed seconds are in `results/dice24_gate_anatomy_census_20261030/CLOCK.jsonl`. No Eye arrays, Eye fit, unknown plaintext recovery, or new source cohort were used. No recovered readable text appeared. The source passages are deliberately readable public synthetic inputs, not discoveries.

## Scope and authentication

The exact saved lane-10 `generated/main.jsonl` matched the step-616 manifest: 13,538,441 bytes, SHA-256 `b1f730bbfb06e4c9303746b42143848e04f0cf483f25e803d4572f3b27f95cea`. There were 128 distinct matched blocks, 64 per language, four named roles per block, no missing or duplicated carriers, no null FAIL, and identical book/source metadata within each block. See AUTHENTICATION.json, IDENTITIES.json and ALLOWLIST.json in the results directory; the 44 frozen generator closure entries all matched their hashes and sizes. Pilot, interrupted pilot and replay duplicates were excluded. The packet is an exposed reconstruction target, not a prospective hypothesis.

Measurements are rebuilt from nine raw bodies and passage maps, not the saved decisions. Five floors are passage count >=18, extras >=13, closure >=69 with UNKNOWN failing, noncommutation >=119, and triangle support >=25 with zero conflicts. The separate return gate R requires 45 <= S2 <= 95, actual-opportunity occupancy 1–4 <= 6/144, and occupancy 5–8 >= 8/144; an undefined occupancy fails R and remains marked undefined. C5 is J5 and R. The fourth-offset floor is separate and gives J6/C6. Full patterns and strata, including separate low/high S2, undefined states, each floor intersected with R, overlapping failures, conditional denominators, joint contingencies and paired pattern transitions are in `results/dice24_gate_anatomy_census_20261030/TABLES.json`. The frozen arm order in the disk report is DICE24, DICE24_NULL, K0, K0_NULL. Zero denominators are null, not zero rates.

## Results

| Arm | n | J5 | R | C5 | C5/J5 | C5/R | J6 | C6 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DICE24 | 128 | 97 | 32 | 23 | 23/97 | 23/32 | 70 | 17 |
| DICE24_NULL | 128 | 103 | 4 | 4 | 4/103 | 4/4 | 76 | 4 |
| K0 | 128 | 57 | 11 | 5 | 5/57 | 5/11 | 57 | 5 |
| K0_NULL | 128 | 79 | 9 | 3 | 3/79 | 3/9 | 77 | 2 |

Within J5, overlapping failures of S2, early occupancy and late occupancy respectively are DICE24 30/26/55 of 97; DICE24_NULL 90/11/81 of 103; K0 17/49/4 of 57; K0_NULL 63/17/53 of 79. Failures overlap and cannot be added to find the number failing R. S2 too low/inside/too high within J5 are DICE24 19/67/11, DICE24_NULL 89/13/1, K0 4/40/13 and K0_NULL 62/16/1. No occupancy was undefined in this cohort.

Paired transitions are ordered original/null as 00, 01, 10, 11:

| Pair | J5 | R | C5 |
|---|---|---|---|
| DICE24 / null | 25, 6, 0, 97 | 93, 3, 31, 1 | 102, 3, 22, 1 |
| K0 / null | 49, 22, 0, 57 | 108, 9, 11, 0 | 120, 3, 5, 0 |

For DICE24, paired S2-inside transitions are 26/12/85/5; early pass 16/20/1/91; late pass 65/0/32/31. The observed contrast is present in S2 and late return individually as well as their intersection, while early return favors the null in these pairs. This is an association within the selected saved blocks, not a causal decomposition. In all 22 original-only DICE C5 corners the null S2 was too low; in the three null-only corners the original S2 was too high. Those patterns are descriptive and selected on the corner. Whole-block, language-stratified bootstrap intervals in TABLES.json use 2,000 resamples, retaining all four carriers; DICE C5 original-minus-null is 19/128 = 0.1484, percentile interval [0.0781, 0.2188]. No binomial independence assumption is made for individual return hits.

## Controls, pilot and validation

Before the final pilot, boundary, repeated-label triangle, reversed-order arcs, touching endpoint, invalid-map, closure UNKNOWN and 68/69, S2 44/45/95/96, equality, missing-opportunity, all-pass/all-fail, empty stratum, missing null, identity and writer controls ran. Two four-block populations with identical J and R marginal counts but different intersections reproduced the expected conditional denominators and patterns. The actual checker rejected deliberately faulty sequential attribution, constant denominator, role swap, lag offset, ignored conflict, ignored UNKNOWN and offset-in-J implementations; budget and control failure predicates also reject. The conflict decision is tested by injecting a nonzero graph conflict into the predicate; inconsistent physical passage arrows are rejected before graph scoring, because legal overlapping passages define consistent maps. The two specified physical originals replay and decode exactly: trials 616100015 and 616100009 have C5 true, S2 45 and early/late hit counts 0/11 and 0/9; both nulls have C5 false. J5, R and C5 paired directions reverse under role exchange.

A first pilot attempt hit the frozen generator's input-path guard; one fix used an unchanged task-local generator dependency copy, preserving the failed log. A first full pass then revealed that the pre-pilot physical role-reversal check explicitly covered only C5 and that the budget predicate was tested separately from the driver. Both checks were wired into the actual pre-pilot control path and the sequence rerun once; this is a descriptive exposed-data recount, and the first pass and control correction are not hidden. The final pilot used the first two main blocks per language (16 carriers), retained in the census; its 16.75 seconds included physical replay, discovery, regeneration, recount and report build. Twice its extrapolation plus the 1,200-second reserve was 2,272 seconds, within both the 90-minute forecast and the remaining three-hour cap.

The independent raw-event counter reproduced all 64 hit and opportunity arrays for all 512 carriers. The independent explicit-position graph recount on eight balanced blocks reproduced every graph field for all 32 carriers. Canonical independent discovery matched every passage on that subset; supplied-key original encode/decode covered 16,432 characters, and null checks covered protected prefixes and forks, histograms, the common protected-block permutation and no doubles. The eight blocks were regenerated from original source/key/null seeds into empty owned storage and matched entire packets and own rows. A fresh rebuild from serialized own rows matched canonical JSON and Markdown. All archived graph/floor fields and J5/J6/C5/C6 counts agreed, with zero discrepancies. Full receipts, generated file hashes, code and regeneration commands are in `results/dice24_gate_anatomy_census_20261030/`.

These checks do not certify mixing of the finite feasibility-conditioned 2,048-proposal null. Repeated fixed books and shared discovery limit generalization, and the step-616 ordering qualification remains. The census gives no Eye-family probability, causal mediation claim, new cipher SIGNAL, or owner recovery-gate credit.
