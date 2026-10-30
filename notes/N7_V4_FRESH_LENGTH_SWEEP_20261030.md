# N7 v4 fresh length sweep — step 435

**FAILED_CONTROL; pilot interrupted and all nine main cases unrun.** No readable text appeared; the limited inputs were anonymous synthetic symbols. No Eye input was read, hashed or fitted, and this produces no recovery-gate credit or cipher conclusion.

The controller incorrectly marked a partial set of controls as complete and started the excluded double-size pilot before the full pre-pilot controls were finished. It was stopped during the first native seed, before a pilot output was selected or sealed. The explicit task rule makes this a control failure, so the null pilot and all scientific cases remain unrun. The `PASS` in [CONTROLS.json](../results/n7_v4_fresh_length_sweep_20261030/CONTROLS.json) describes only checks actually executed and is **invalid as an overall control verdict**. [Failure receipt](../results/n7_v4_fresh_length_sweep_20261030/FAILURE.json) lists the omissions, including a real 98% boundary pair with independently certified residuals, changed-and-rehashed output, missing/duplicate cases, and an empty-storage replay. The controller is disabled after the abort; its post-abort hash intentionally differs from its pre-pilot freeze. Do not resume the frozen run.

The pinned `source_bounds.parameters(7, scale)` yields nine equal bodies of 26, 52, and 104 characters at scales 2, 4, and 8, or **234, 468, and 936 total**. All other parameters match across lengths: A=3, N=7, five fork times 1–5, opening maxima 5/5/5/2/3/2/4/4/4, motif lengths 2–3 with offsets 3/3, and one-symbol BE overwrites. Every required fork and BE coordinate is in bounds and every motif length has valid start positions at all three scales. The half-size law is therefore geometrically defined; this check does not substitute a source or prove a scientific outcome. [Pins and ranges](../results/n7_v4_fresh_length_sweep_20261030/PINS_AND_GEOMETRY.json).

| Scale | Plant 0 | Plant 1 | Matched null 0 |
|---|---|---|---|
| 0.5 | UNRUN | UNRUN | UNRUN |
| 1 | UNRUN | UNRUN | UNRUN |
| 2 | UNRUN | UNRUN | UNRUN |

No accuracy, endpoint work, completed native cost, class count, null decision or population inference is available. The partial checks exercised an exported legal synthetic witness, global namings, an absent-label text, strict inverse-location re-encryption, incomplete key rejection, null construction, and empty catalogue handling. Their limited success cannot replace the missing controls. The test runs did not independently validate changed-and-rehashed output or reconstruct a sealed decision. Answer withholding was procedural: solver and evaluator files were separated but shared the same operating-system permissions. The pilot seed was 435010000; no cross-length seed coupling was exercised.

Scientific source pins match the upstream v4 freeze, with the upstream `common.py` checked separately; the local adapter changes its import paths to the copied scientific kernels. The native binary was rebuilt locally, and its hash is recorded rather than claimed identical to the upstream executable. The freeze and compiled binary do not validate this incomplete run. [Freeze](../results/n7_v4_fresh_length_sweep_20261030/FREEZE.json), [clock](../results/n7_v4_fresh_length_sweep_20261030/CLOCK.jsonl), [ignored bulk manifest](../results/n7_v4_fresh_length_sweep_20261030/GENERATED_MANIFEST.json). Conservative start 2026-10-30 02:34:40 UTC; the failure closeout checkpoint is in the clock receipt. One worker was requested; the abort interrupted the controller and no further solver work was authorized. Process listing was sandbox-denied, so independent process-list confirmation was unavailable.

To reproduce the read-only geometry and pin checks, run `/Users/vycdev/eyeloop/venv/bin/python -B results/n7_v4_fresh_length_sweep_20261030/recheck435.py`. This is not an empty-storage reconstruction of sealed scientific outputs; there are no such outputs. It does not run a solver or access the pilot truth.

NEXT: Repair the pre-pilot control harness and complete all required controls before a newly frozen N7 v4 length sweep.
