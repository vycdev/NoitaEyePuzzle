# Re-timed serial planning queue — R2

**NO_SPEEDUP**. Remaining A30 gate forecasts fall 1.284x: 101.906623h → 79.355527h.
Full original queue, including all six conditional Eye proxies and unchanged other-job allowances: 217.958020h (9.081584days) → 181.312489h (7.554687days).

|Job|Old hours|R2 hours|Engine|
|---|---:|---:|---|
|small_key_gate (finishing; remaining UNKNOWN)|7.559682|7.559682|UNCHANGED|
|b2_eye_a27|4.993878|4.993878|UNCHANGED|
|h3_key_gate (A27)|36.832616|36.832616|UNCHANGED|
|A30 H3 legality gate (936)|13.272396|0.919158|R2_READY|
|A30 B2 legality gate (936)|21.872082|21.872082|OLD_PACKAGE_KEPT|
|A30 L1 legality gate (939)|12.469633|7.703478|R2_READY|
|A30 H2 legality gate (939)|14.485553|9.053850|R2_READY|
|A30 T1 legality gate (939)|14.689945|14.689945|OLD_PACKAGE_KEPT|
|A30 B3 legality gate (939)|25.117013|25.117013|OLD_PACKAGE_KEPT|
|A30 H3 null-first Eye run|8.482748|0.761974|R2_READY|
|A30 B2 null-first Eye run|13.857552|13.857552|OLD_PACKAGE_KEPT|
|A30 L1 null-first Eye run|7.981021|5.002174|R2_READY|
|A30 H2 null-first Eye run|9.240971|5.846156|R2_READY|
|A30 T1 null-first Eye run|11.217298|11.217298|OLD_PACKAGE_KEPT|
|A30 B3 null-first Eye run|15.885633|15.885633|OLD_PACKAGE_KEPT|

Lane3 recommendation: finish the active job, then run eligible A30 gates cheapest first: H3, L1, H2, T1, B2, B3. Existing held A27 prerequisites remain held; each conditional Eye run requires that exact rule’s completed independent passing gate. No request is submitted here.

All hours are extrapolations using the unchanged workload maxima and frozen formula, ideal two-worker scaling, not bounds. Actual remaining time of the active job is unknown. The full serial total preserves939’s whole-job allowance and held A27 Eye proxy for an apples-to-apples comparison; it is not a live ETA.
