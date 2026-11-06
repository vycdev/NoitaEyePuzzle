# DIAGNOSIS1129 — written before runner repairs

The isolated call is pilot_r18_wrong2_c6_u253. Historical 1122 completed EMPTY at 2,439 nodes / 6.602019291 search seconds / 6.680135208 wall seconds. 1127 capped at 1,024 nodes / 12.531572625 seconds. A cap is UNKNOWN and does not contradict a completed empty set. Checking only every 256 nodes allowed 2.531573 seconds overshoot. Historical cost per visited node is 2.706855 ms versus 12.237864 ms in 1127, but the two search orders differ.

1122 sets its steady-clock search start after input parsing, model/circuit construction and application of supplied naming/map/crib constraints. Its elapsed search includes DFS, propagation, physical deck walks, learning and backtrack undo; it excludes construction, output serialization, and the unused probe object constructed after search. Its subprocess wall time includes these. The repaired search cap uses this same placement; end-to-end pricing includes everything.

Before altering search, rerun the old call alone with the original 10 s / 10 million-node caps, then an instrumented copy. Profiling records source, map, gate and matching task time, undo and total elapsed. Generated instrumentation does not change logical decisions; it adds timing overhead and cannot serve as a speed claim. Source pins and results follow in DIAGNOSTIC_PROFILE1129.json. No Eye input is involved.
