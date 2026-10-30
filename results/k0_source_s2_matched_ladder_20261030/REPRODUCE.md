# Reproduce step462

Use the owner's `/Users/vycdev/eyeloop/venv/bin/python` (3.12.15), NumPy, SciPy
and Node. No installation is required. Corpora are the nine hash-pinned public
books under `/Users/vycdev/code/NoitaEyePuzzle`; they are read-only. All original
factory salts and source398 RNG rules are preserved. INPUTS.json authenticates
the exact source/scorer closure; FREEZE.json authenticates the task code and
protocol before calibration and fresh pilot draws.

From the repository root, choose a new, nonexistent owned output name:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/k0_source_s2_matched_ladder_20261030/reproduce462.py another_rebuild
```

This uses only the **historical frozen462 seeds**, reconstructing all eight
completed stages into `generated/another_rebuild/`. It independently validates
every supplied-key decode/re-encryption, body multiset, tree, no-double law,
null invariant, lag count/opportunity and first-return hazard. Raw streams,
serialized carriers, scores, numerical aggregates, report and validation
hashes must match SEALS.json. Power and final pilot report must match exactly.
It cannot run a main or draw a new cohort. INDEPENDENT_REBUILD.json records a
successful full empty-directory run of this command.

Historical execution order (these commands require absent stage destinations,
so use the rebuild command above on the current checkout):

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/k0_source_s2_matched_ladder_20261030/ladder.py rehearse
UV_THREADPOOL_SIZE=1 NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle EDIT_NAMESPACE=271000000 node --single-threaded --v8-pool-size=1 results/k0_source_s2_matched_ladder_20261030/dose_controls.cjs
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/k0_source_s2_matched_ladder_20261030/ladder.py calibrate
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/k0_source_s2_matched_ladder_20261030/ladder.py pilot
```

Before freeze, `ladder.run` also generated the two balanced development physics
check groups beginning at462000200, all8 arms at dose.5. `protocol462.py` wrote
the freeze only after full branch rehearsal and these source/physics checks.
Development calibration is the same4EN+4FI groups from462001000 across all six
levels, pilot is fresh4+4 from462010000, and the unused main list starts at
462100000. PROTOCOL.json contains every exact ID. Seeds are never replaced.

`replay462.py` preserves an initial post-freeze wrapper assertion after all
physical products matched: integer dictionary trial keys were compared with
string JSON keys. `finalize_replay462.py` normalizes through the persisted JSON
contract and records the full result, without altering frozen code or the
binding FAILED_CONTROL verdict. See REPLAY_WRAPPER_CORRECTION.json. A separate
post-stop report inclusion assertion/fix is in CLOSEOUT_CORRECTIONS.json.
The completed independent rebuild uses the corrected persisted comparison.

The numeric renderer/finalizer in ladder.py is frozen and rehearsed. The
explanatory wrapper `closeout462.py` was written after the pilot stop. It exports
the final note, two-sentence pending handoff, full dose and pilot CSVs, stage3
NOT_RUN receipt and verification summary from sealed measurements. Its only
historical frontier content read is the exact419 PILOT.json, pinned in
FRONTIER419_REFERENCE.json. This is a cross-cohort descriptive comparison,
not new scientific evidence.

PILOT.json is the initial physical aggregate, before the power/control check;
POWER.json, PILOT_FINALIZED.json, PILOT_REPORT.md and VERDICT.json apply the
mandatory stop. Three matched settings have pilot S2=96.5>85. **Main is forbidden**;
the `main` command checks authorization and cannot pass. The independent
rebuild does not attempt it.

Bulk outputs, logs, repeated rebuilds and SHA-256 hashes stay under ignored
generated/. GENERATED_MANIFEST.json records all generated files, sizes and
hashes. FINISH.json records the final charged time; CLOCK.jsonl records all
stage checkpoints. No new Eye inputs, fit, recovery gate or readable unknown
text are involved.
