# Passage discovery red-team v2 — step 573

**DETECTOR_AGREES; DEFINITION_ROBUST under the specified 23/25 rule; OFFSET_FLOOR_NONDISCRIMINATING.** This is a deterministic passage recount and synthetic-control study, not an Eye key fit or plaintext recovery. No readable text appeared or was sought.

The detector starts from step 565’s corrected diagonal-bound implementation. Its full coordinates and complete maps agree with a separately implemented all-window oracle on all 132,496 ordered ternary pairs across 16 threshold/definition combinations and 4,096 binary triples across four definitions. All 16 reconstructed step 377 carriers and three extra carriers agree across both cuts and both maximality rules. The new independent-background, distinct-repeat-kernel plants give 0, 3 and 10 passages; the shuffled null and 23-character boundary each give 0. Their separate all-window scans were checked before detector comparisons.

A harness-recording omission was corrected once: the initial full-size expected lists existed in memory before comparison but were not written first. The fresh-directory complete rerun writes each list before invoking the detector, and its control JSON agrees canonically with the first run. The detector was not changed. The empty-directory rebuild also matched the 32-group canonical JSON and all 32 canonical passage lists; 30 direct minimum-length scans verified the length-filter optimization.

All 384 groups agree with the canonical complete passage lists, with 0 discrepancies. In floor order passages, extras, maximum distinct signed offsets per pair, closures, noncommuting, and triangle agreements, the pass counts are **359 / 377 / 369 / 347 / 366 / 192**, joint **179 / 384**, exactly matching step 559. The lane 8 raw stream SHA-256 is `98da68d09bce05e98777d2be3065fdb3cea47e58018a9e711c7f95a10d320dc5`. The closure counter stops at 70; such margins are lower bounds and status is recorded in the receipts.

Frozen sensitivity: Eye margins and K0 passes below follow the same six-floor order. K0 denominators are 384. A 22-character scan is filtered by length because maximality is evaluated before quality, so changing the minimum does not change the maximal bijective intervals.

| Minimum | Cut | Eye passages / extras | Eye six margins | K0 six passes | K0 joint |
|---:|---|---:|---|---|---:|
| 22 | independent | 21 / 16 | 3 / 3 / 0 / ≥1 / 44 / 0 | 372 / 378 / 375 / 355 / 370 / 192 | 182 |
| 22 | pair | 21 / 16 | 3 / 3 / 0 / ≥1 / 44 / 0 | 373 / 378 / 375 / 355 / 371 / 191 | 181 |
| 23 | independent | 20 / 15 | 2 / 2 / 0 / ≥1 / 34 / 0 | 364 / 378 / 375 / 353 / 368 / 192 | 181 |
| 23 | pair | 20 / 15 | 2 / 2 / 0 / ≥1 / 34 / 0 | 367 / 378 / 375 / 353 / 370 / 191 | 180 |
| 24 | independent | 18 / 13 | 0 / 0 / 0 / 0 / 0 / 0 | 359 / 377 / 369 / 347 / 366 / 192 | 179 |
| 24 | pair | 18 / 13 | 0 / 0 / 0 / 0 / 0 / 0 | 360 / 377 / 369 / 347 / 368 / 191 | 178 |
| 25 | independent | 18 / 13 | 0 / 0 / 0 / 0 / 0 / 0 | 349 / 372 / 359 / 339 / 359 / 192 | 179 |
| 25 | pair | 18 / 13 | 0 / 0 / 0 / 0 / 0 / 0 | 350 / 372 / 359 / 339 / 361 / 191 | 178 |
| 26 | independent | 15 / 10 | -3 / -3 / -2 / 0 / -39 / 0 | 335 / 362 / 342 / 325 / 350 / 192 | 175 |
| 26 | pair | 15 / 10 | -3 / -3 / -2 / 0 / -39 / 0 | 336 / 362 / 342 / 325 / 351 / 191 | 174 |

At 23 and 25 the Eye loses no floor passed at 24 for either cut; joint changes from 179 to 181/179 for independent cuts and 178 to 180/178 for pair cuts. The robust verdict is confined to that prespecified test: at 26 the Eye fails the passage, extras, offset, and noncommuting floors.

At baseline, the K0 distribution of the maximum number of distinct signed offsets within a body pair is {1: 4, 2: 5, 3: 6, 4: 369}. Exactly four occurs in 369/384 (96.09%). Thresholds 3, 4 and 5 pass 375, 369 and 0 groups respectively; the Eye value is 4, passing 3 and 4 but not 5. The offset receipt includes the actual signed-offset sets per pair and group and their pooled multiset; the floor measures the maximum per pair, not the number of offsets across all pairs. This descriptive finding is conditional on the 384 K0 groups and the frozen floors, not a cipher-family exclusion.

Start 2026-10-30 07:22:25 UTC; stage clocks and measured monotonic durations are in CLOCK.jsonl. Stage 1 took 496.3 s, stage 2 340.6 s, stage 3 817.9 s, and the fresh-directory rebuild 515.4 s, excluding intervening preparation and closeout. One computational worker was used. Inputs and outputs remained local except the requested git push; no private fixture, game, login, external research post or recovery-gate attempt was involved.

Receipts: [specification](../results/passage_discovery_redteam_v2_20261030/SPEC.json), [controls](../results/passage_discovery_redteam_v2_20261030/CONTROLS.json), [recount](../results/passage_discovery_redteam_v2_20261030/RECOUNT.json), [sensitivity](../results/passage_discovery_redteam_v2_20261030/SENSITIVITY.json), [offsets](../results/passage_discovery_redteam_v2_20261030/OFFSET_FLOOR.json), [rebuild](../results/passage_discovery_redteam_v2_20261030/REBUILD.json), [clock](../results/passage_discovery_redteam_v2_20261030/CLOCK.jsonl).
