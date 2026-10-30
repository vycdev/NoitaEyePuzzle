# Forced-repeat menu power screen — step 571

**UNCLASSIFIED: no candidate eligible for selection. No readable text appeared or was sought.** The eight-packet pilot passed the 0.30 gate, but no candidate reached development power 0.80 at any dose, so the frozen rule cannot select a statistic. The frozen verdict definitions do not cover this outcome: it is neither the pilot-gate stop nor a completed confirmation showing power below 0.80. Confirmation, its zero-dose false-exceedance rate, and winner’s-curse drop are therefore not measured.

Start 2026-10-30 07:23:46 UTC; stage 4 ended 07:32:04 UTC; research and validation used 498 seconds, conservatively measured as UTC elapsed on the never-sleeping machine. Closeout continues under the three-hour cap. Stage timestamps are in CLOCK.jsonl. One worker at a time; no Eye input was read, hashed, or fitted.

## Frozen menu and controls

The 11 entries and rules were frozen before packet generation. `long_count_z` counts the union of post-domain positions covered by accepted cross-body windows of length at least 32, normalized against 16 own protected-tail shuffles with sample standard deviation floored at 1. The old `long_fraction` remains in the menu; its fixture z-score cannot reach 2 because both fractions lie in [0,1] and the denominator is at least 1. The implementation calls frozen `legacy97` by the equivalent name `coverage97`.

All ten original statistics reproduced all 15 step-561 fixture tables exactly under canonical JSON comparison. The repaired statistic scored **66, 80, 98 and 132** for cross32, cross40, cross48 and the two-pair fixture respectively; within-only and both identities scored zero. A separate recurrence reproduced all 135 exact tail-shuffle counts and denominators, checked protected prefixes, histograms and no-doubles, and confirmed the six positive witness bounds. Maximum fixture proposal count was 252.

Fifty pinned synthetic source and K0 closure files copied from lane 1 matched their expected SHA-256 hashes. Fresh packets retain inherited sharing. Each group uses one TB3 A+BE3 source and K0 key across doses; 0/5/10/20% mean 0/52/104/206 occupied endpoints among 867 post positions. Spans are copied from earlier to later bodies, with 24–40 lengths and disjoint endpoints. There were 4 EN and 4 FI groups in the pilot, and 16 EN and 16 FI in development. All 160 packets passed independent inverse-location decoding, exact plaintext reconstruction, same-source/key comparison, protected openings, total length 1,027 and no adjacent ciphertext doubles. Maximum shuffle proposals were 120 pilot and 138 development, under the 10,000 cap.

## Power

For the pilot, each planted score y has k of eight baseline scores strictly below it. The chance of beating the rank-7 value of eight bootstrap baseline draws is `(k^8 + 8*k^7*(8-k))/8^8`, averaged across planted packets. Development uses the stated 32-draw rank-31 analogue. An exhaustive small-n oracle checked the formula.

| Statistic | Pilot power at 20% | Development 0% | Development 5% | Development 10% | Development 20% |
|---|---:|---:|---:|---:|---:|
| coverage97 | 0.730 | 0.042 | 0.165 | 0.264 | 0.578 |
| coverage300 | 0.393 | 0.045 | 0.052 | 0.038 | 0.114 |
| coverage32 | 0.451 | 0.038 | 0.046 | 0.038 | 0.314 |
| top1 | 0.376 | 0.045 | 0.045 | 0.044 | 0.253 |
| top8 | 0.331 | 0.045 | 0.052 | 0.037 | 0.107 |
| top8_z | 0.331 | 0.045 | 0.052 | 0.037 | 0.107 |
| cross_same | 0.388 | 0.045 | 0.082 | 0.199 | 0.239 |
| long_fraction | 0.217 | — | — | — | — |
| long_short | 0.125 | — | — | — | — |
| top8_z_contrast | 0.355 | 0.045 | 0.046 | 0.144 | 0.201 |
| long_count_z | 0.451 | 0.038 | 0.046 | 0.038 | 0.319 |

Nine statistics met the pilot gate. Their maximum development power was 0.578 for `coverage97` at 20%; no statistic met the selection threshold. The development leave-one-out zero-dose false-exceedance was 0.0625 for that highest-power statistic, but it is not a confirmation false-exceedance rate and does not create a selected winner.

## Replay and limits

An initial controller incorrectly selected an ineligible fallback when all candidates missed 0.80. It was stopped before confirmation scores were produced; the already-generated, unscored confirmation packets remain ignored and are not used. The fallback and its early selection are preserved in ignored generated storage. The selection bug was fixed, development rerun from the same deterministic seeds, and its canonical scores matched the first run exactly. An earlier controller pause fixed confirmation output scope and stage timestamps; a missing parenthesis in the independent verifier was fixed before its first execution. Each harness issue received one documented fix and rerun.

A clean empty-directory rebuild regenerated eight packets per dose, with canonical packet and score JSON identical. No actual-input run, recovery-gate credit, cipher signal, external contact, game, private fixture, or system setting change occurred. Full packets and copied closure are ignored. Compact receipts and task-specific reproduction code are in [results](../results/forced_repeat_menu_power_screen_20261030/); source copy hashes are in INPUT_PINS.json. Compile `scan571.cpp` with clang++ -O2 -std=c++17 into generated/scan571 and restore the listed closure from the pinned lane-1 mirror before rerunning.

NEXT: Freeze an explicit no-eligible-development verdict and test a stronger synthetic repeat statistic against inherited sharing on fresh K0 source groups.
