# Control repair and release conditions

An injected A=false mutation initially left closed=true and was rejected by the real consumer before the intended summary comparison. This was a fault-fixture bug, preserved in generated/control_before_fix.cjs; the fix also changes the dependent closure flag. The entire control script was rerun successfully. The initial source-extraction seed mismatch was caused by omitting 701's EDIT_NAMESPACE; replay with the authenticated namespace reproduces 32 source hashes.

The frozen G/A/closure definitions, source allocation and summaries are in FREEZE.md and instrument718.cjs. The controls include 6,561 four-letter fork pairs, 52,488 trace comparisons, shared closing triggers, overlaps and broken shared intervals, two independent summary consumers, a 256-group balanced allocation rehearsal and the fault cases recorded in CONTROL_PARTIAL.json. The synthetic boundary search is not a source witness. The complete instrument remains subject to pilot timing, reproducibility and the independent source-trace validation specified in the task.

The explicit plaintext-as-address, premature-closure, modulus-substitution and wrong-denominator fault probes appended at the end of control718.cjs ran after the main draw. Earlier record-mutation checks ran before main. The retrospective probes pass, but cannot be represented as the required pre-main controls; COMPLETE_SOURCE_CENSUS is not claimed.

After the retrospective probes, the complete control script was rerun before the disjoint replacement pilot and main frozen in RERUN_FREEZE.md. The first cohort remains descriptive; the replacement cohort supplies the control-complete census.
