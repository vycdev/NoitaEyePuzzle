# Re-timed serial planning queue — R2

**SPEEDUP_READY**. Remaining A30 gate forecasts fall 9.980x: 101.906623h → 10.210736h.
Full original queue, including all six conditional Eye proxies and unchanged other-job allowances: 217.958020h (9.081584days) → 67.334514h (2.805605days).

|Job|Old hours|R2 hours|Engine|
|---|---:|---:|---|
|small_key_gate (finishing; remaining UNKNOWN)|7.559682|7.559682|UNCHANGED|
|b2_eye_a27|4.993878|4.993878|UNCHANGED|
|h3_key_gate (A27)|36.832616|36.832616|UNCHANGED|
|A30 H3 legality gate (936)|13.272396|0.842466|R2_READY|
|A30 B2 legality gate (936)|21.872082|2.992336|R2_READY|
|A30 L1 legality gate (939)|12.469633|0.886189|R2_READY|
|A30 H2 legality gate (939)|14.485553|1.133646|R2_READY|
|A30 T1 legality gate (939)|14.689945|2.272362|R2_READY|
|A30 B3 legality gate (939)|25.117013|2.083738|R2_READY|
|A30 H3 null-first Eye run|8.482748|0.714041|R2_READY|
|A30 B2 null-first Eye run|13.857552|2.057710|R2_READY|
|A30 L1 null-first Eye run|7.981021|0.741368|R2_READY|
|A30 H2 null-first Eye run|9.240971|0.896028|R2_READY|
|A30 T1 null-first Eye run|11.217298|1.838619|R2_READY|
|A30 B3 null-first Eye run|15.885633|1.489836|R2_READY|

Lane3 recommendation: finish the active job, then run eligible A30 gates cheapest first: H3, L1, H2, B3, T1, B2. Existing held A27 prerequisites remain held; each conditional Eye run requires that exact rule’s completed independent passing gate. No request is submitted here.

All hours are extrapolations using the unchanged workload maxima and frozen formula, ideal two-worker scaling, not bounds. Actual remaining time of the active job is unknown. The full serial total preserves939’s whole-job allowance and held A27 Eye proxy for an apples-to-apples comparison; it is not a live ETA.

## Final sync overlay (no benchmark arithmetic change)

Folded941now holds the separate H3 A27draft as UNSOUND and prepares a new B2 A27R2gate (29.368928h, ungenerated/unrequested). These are not new A30timings and are not added to the original939apples-to-apples total above. Consequently67.334514h is a historical planning comparison, not a live runnable ETA. The earlier941recommendation to run old939L1first is superseded by this new cheaper H3 A30R2handoff after lane3 adoption. The active old gate remains uncollected; its reported8/9state is not a pass.
