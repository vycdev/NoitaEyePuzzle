| Seed | Unseen | Baseline status / s | Variant status / s | Capped B/V |
| --- | ---: | --- | --- | ---: |
| 452100000 | 0 | SAT / 0.999 | SAT / 1.001 | 0.9974 |
| 452100001 | 0 | SAT / 2.966 | SAT / 2.967 | 0.9997 |
| 452100002 | 0 | SAT / 2.629 | SAT / 2.635 | 0.9977 |
| 452100003 | 0 | SAT / 6.995 | SAT / 6.972 | 1.0032 |
| 452100004 | 0 | SAT / 32.228 | SAT / 32.453 | 0.9931 |
| 452100005 | 0 | SAT / 7.383 | SAT / 7.370 | 1.0018 |
| 452100006 | 0 | SAT / 22.884 | SAT / 23.010 | 0.9945 |
| 452100007 | 0 | SAT / 7.842 | SAT / 7.901 | 0.9925 |

Baseline physically solved 8/8; variant 8/8. Both solved 8/8. Active reduction 0/8. All-case capped baseline/variant ratio 0.995441.

The baseline total end-to-end time was 83.924973 s; the variant total was 84.309308 s. The all-case capped baseline/variant ratio was 0.995441; the geometric mean solved-pair ratio was 0.997477 over 8/8 pairs.

Independent main audits checked 2304 emissions and decoded tokens and 576 universal legality inequalities with zero residuals. Exact original-key matches were 8/8 baseline and 8/8 variant; this is not a uniqueness claim.

The added symmetry clauses were active on 0/8 main cases. The two DIMACS files were byte-identical on 8/8 pairs. Observed timing differences cannot demonstrate a reduction benefit on identical CNFs.

| Seed | Arm | Build s | Write s | Load s | Solve s | Audit s | Variables | Clauses | Conflicts | Decisions |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 452100000 | baseline | 0.304975 | 0.239977 | 0.148428 | 0.274493 | 0.000422 | 103436 | 1147258 | 3170 | 13923 |
| 452100000 | variant | 0.307086 | 0.241117 | 0.148648 | 0.275576 | 0.000444 | 103436 | 1147258 | 3170 | 13923 |
| 452100001 | baseline | 0.303739 | 0.235263 | 0.145779 | 2.253778 | 0.000413 | 101018 | 1118924 | 16277 | 110368 |
| 452100001 | variant | 0.303189 | 0.234398 | 0.146027 | 2.255554 | 0.000467 | 101018 | 1118924 | 16277 | 110368 |
| 452100002 | baseline | 0.304811 | 0.237065 | 0.146752 | 1.913141 | 0.000418 | 101213 | 1121209 | 15876 | 58026 |
| 452100002 | variant | 0.305947 | 0.237093 | 0.145863 | 1.918708 | 0.000493 | 101213 | 1121209 | 15876 | 58026 |
| 452100003 | baseline | 0.305104 | 0.234571 | 0.146505 | 6.273980 | 0.000426 | 100043 | 1107499 | 36264 | 288235 |
| 452100003 | variant | 0.304056 | 0.233136 | 0.143672 | 6.257031 | 0.000475 | 100043 | 1107499 | 36264 | 288235 |
| 452100004 | baseline | 0.307690 | 0.237417 | 0.146596 | 31.505123 | 0.000427 | 100979 | 1118467 | 311396 | 2760861 |
| 452100004 | variant | 0.307552 | 0.235180 | 0.147143 | 31.730924 | 0.000467 | 100979 | 1118467 | 311396 | 2760861 |
| 452100005 | baseline | 0.304560 | 0.230473 | 0.148507 | 6.670534 | 0.000439 | 98639 | 1091047 | 80044 | 610010 |
| 452100005 | variant | 0.304395 | 0.229587 | 0.145166 | 6.661379 | 0.000462 | 98639 | 1091047 | 80044 | 610010 |
| 452100006 | baseline | 0.350112 | 0.255620 | 0.161117 | 22.083951 | 0.000436 | 107921 | 1199813 | 236120 | 1845364 |
| 452100006 | variant | 0.349615 | 0.255626 | 0.163242 | 22.208205 | 0.000494 | 107921 | 1199813 | 236120 | 1845364 |
| 452100007 | baseline | 0.345652 | 0.247291 | 0.154611 | 7.063366 | 0.000428 | 105308 | 1169194 | 52438 | 390233 |
| 452100007 | variant | 0.371677 | 0.246961 | 0.155241 | 7.096196 | 0.000463 | 105308 | 1169194 | 52438 | 390233 |

Times include a separate DIMACS write column. End-to-end caps cover packet read, build, DIMACS serialization, solver load, search, witness extraction and physical audit. Parent supervision and JSON delivery add small observed overhead; every unsuccessful status is charged the full 300 seconds in the capped comparison.
