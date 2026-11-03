# Reproduction and one-shot boundary

Python: `/Users/vycdev/eyeloop/venv/bin/python -B`; C++: clang++ -O3 -std=c++17.
Dependencies: standard library and installed NumPy; numerical threads fixed to1.
All generated writes and caches are results/marathon66_20261103/generated/.

The original synthetic cohort commands, in order, were scripts/m66_968_stage0.py,
m66_968_propose.py (public source preflight correction in SOURCE_PREFLIGHT.json),
proposal commit/push, m66_968_control.py, m66_968_pilot.py,
m66_968_independent.py, m66_968_depth.py, m66_968_depth_fastcheck.py,
m66_968_fastcheck.py, m66_968_verify_delivery.py, public source synchronization,
and m66_968_clearance.py. The same-book source reuse exclusions are pinned in
SOURCE_HISTORY_AUDIT.json and CORPUS_CLEARANCE.json before gate generation.
Reproduction must redirect owned roots to a NEW output directory before running;
do not overwrite frozen commitments, outputs or single-use markers.

The original aggregate gate commands were m66_968_gate_driver.py freeze, protocol
commit/push, then m66_968_gate_driver.py run. These are historical commands: use
a new owned root for any synthetic replay, never overwrite the original cohort.
These require a pinned CORPUS_CLEARANCE.json proving the forbidden967source
history from a published permanent note, and passing PILOT.json/engine pins.
All gate protocol files precede generation. Run cheapest forecast first.
After independent gate grading only: eye_freeze, commit/push both protocols,
then exactly one eye_run. NEVER rerun eye_run or any historical Eye runner.
Null seeds and all caps are fixed in PROPOSALS.json and EYE_FREEZE.json.
Final independent recount: m66_968_audit.py --numerical; saved-only recheck omits
--numerical after those receipts exist. Close: m66_968_close.py.
Gates/Eye that remain deferred have no generated cases to reproduce.

The preflight also fetchedPG20006and20011(raw only, wrong-language assertion),
andPG20009and20012(unused English normalized caches). Recreate those cache
bytes, if required, with m66_968_source.fetch(ID) in the new owned root, retaining
the documented language assertions. They are not additional planted cases.
Native binary hashes describe this run; rebuilds may carry different Mach-O UUIDs.
All source/input pins and semantic census checks remain mandatory.
