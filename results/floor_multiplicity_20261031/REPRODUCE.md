# Step770 reproduction

Work only in this clone. Lane1's 766 main bulk is streamed read-only at the exact paths in common770.py; do not copy it or write there. No files for767/769 or raw Eye inputs are needed. The three committed Eye receipts in INPUT_PINS.json are the only Eye values.

All commands below run in non-login shells through pipes. Compile locally with TMPDIR set to this task's generated/tmp. Use one serial numerical worker and thread caps1. Compile watch770.cpp and walk770.cpp to generated/watch770 and generated/walk770.dylib with clang++ -std=c++17 -O2 (and -dynamiclib for walk).

The launcher derives from watch768.cpp. It starts `/Users/vycdev/eyeloop/venv/bin/python -I -S -B` with an initial marker and faulthandler, then unchanged `results/key_selected_return_20261031/boot754.py`. A typical invocation is:

```sh
exec results/floor_multiplicity_20261031/generated/watch770 stage0 1100 results/floor_multiplicity_20261031/setup770.py
```

Run fresh reproduction in empty task-owned generated/ storage, preserving historical outputs. Start setup770.py, then make stage1 and pilot keys with keylaunch770.py under the watcher. Pass each generated/<stage>/key_jobs.json, keys.jsonl and key_pins.json to that wrapper. It execs single-thread Node in the existing Python PID, keeping one child plus its watcher. The first original key-preparation launch was direct Node; ENVIRONMENT_DEVIATIONS.json preserves that exception.

Run preflight770.py before any cohort. Its SCIENCE_FREEZE.json authenticates all frozen scientific code and controls. Then run stages770.py with these arguments, one child at a time:

```text
stage1
stage2 pilot 128
stage3 pilot
stage3 main
```

No Stage2 main is authorized on this run: both instrument gates failed. The optional main implementation is retained for exact protocol inspection, not as permission to run it.

Fresh case IDs are770100000+ for Stage1 and770200000+ for the Stage2 pilot. Source/edit seed hashes intentionally retain768's fixed algorithm prefix, with these new IDs; no old case is reused. The unedited759 constructor uses the same fresh IDs. The saved census consists of original766200000+ IDs and performs no new draw.

Validate with validate770.py `stage2 pilot`, then `census`. Run audit770.py `witnesses` for the complete actual native-conflict recount and to prepare first-eight constructor replay jobs. Run keylaunch770.py on each pilot_key_replay/jobs.json and stage1_key_replay/jobs.json. Run rebuild770.py, then audit770.py `supplement`. The latter exercises all exact paired count boundaries through4096, reconstructs the decision gate/labels, verifies constructor equality, and retains the report-only language/floor supplement. Canonical JSON comparisons assert row counts and trial identity first. The finalizer reads the sealed live control ledger, including repairs.

Run report770.py only after validation. It writes the task report and the sole owned pending ledger file, plus a size/SHA256 manifest of scientific generated objects and binaries. Runtime supervision logs and .watch.json files are explicitly excluded from that manifest because the current launcher is still writing them. They are audited separately in delivery receipts.

Run artifact770.py under the same launcher after staging only this task's files. It executes the required scripts/check_artifact_budget.py and supplies per-command Git configuration through GIT_CONFIG_COUNT: pack.threads=1, index.threads=1, maintenance.auto=false and gc.auto=0. Explicit Git commands also use those settings and a TTY. No research-map build is run in this side lane.

The report-only actual-witness logic recount preserves original STAGE1.json as historical and supplies corrected restart attribution in STAGE1_RESTART_WITNESS_RECOUNT.json. The forecast metadata normalization and pilot renderer key-order restoration are bookkeeping only; measured rows and frozen pipeline code remain unchanged.
