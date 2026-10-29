# Reproduce step 97

Use the delivered commit, Python 3.12 with NumPy/SciPy (owner venv `/Users/vycdev/eyeloop/venv/bin/python`), and Node. No installation or network download is required. Do not invoke historical research CLIs, Eye adapters, raw/cached Eye inputs, C6 or action-shape experiments. Only the stored card scalars and owner-supplied counts are used.

The sealed `PROTOCOL.json` and `PROTOCOL.sha256` predate every new or regenerated packet. They pin production code, the card, nine public books, and historical synthetic packet/score files. Restore missing ignored files only at the exact named paths from the historical manifests; do not replace historical plants with fresh draws. Public books and step-90 synthetic packets are read-only in lane 1 at `/Users/vycdev/code/NoitaEyePuzzle`; step-92/94 packet/score files are local. Preserve historical paths and bytes, or explicitly document a path relocation before replay.

Original stage commands, from the repository root:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/b_s2_source_sweep_20261029/b_s2_sweep_run.py freeze
/Users/vycdev/eyeloop/venv/bin/python results/b_s2_source_sweep_20261029/b_s2_sweep_run.py oracles
/Users/vycdev/eyeloop/venv/bin/python results/b_s2_source_sweep_20261029/b_s2_sweep_run.py pilot
# Only after PILOT.json pass_gate=true:
/Users/vycdev/eyeloop/venv/bin/python results/b_s2_source_sweep_20261029/b_s2_sweep_run.py main
/Users/vycdev/eyeloop/venv/bin/python results/b_s2_source_sweep_20261029/b_s2_sweep_run.py validation
/Users/vycdev/eyeloop/venv/bin/python results/b_s2_source_sweep_20261029/b_s2_sweep_run.py manifest
/Users/vycdev/eyeloop/venv/bin/python results/b_s2_source_sweep_20261029/b_s2_sweep_deliver.py
```

Do not run `freeze` over delivered receipts: it rejects an existing protocol. The recorded clock start is historical and must not be reset to claim an original run. Full execution needs a separate reproduction checkout, fresh task output directory and explicitly recorded new clock anchor; preserve the original protocol and pins. Node output files and per-stage jobs/scores use exclusive-create guards.

For a packet-only byte replay, retain the sealed protocol, copy an exact job array from the ignored manifest into a new task-local generated filename, and run this wrapper (deadline is a Unix timestamp selected for the new bounded replay):

```sh
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle \
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 \
node --single-threaded --v8-pool-size=1 \
results/b_s2_source_sweep_20261029/b_s2_sweep_worker.cjs \
batch results/b_s2_source_sweep_20261029/generated/validation_replay_jobs.json \
results/b_s2_source_sweep_20261029/generated/new_replay_packets.jsonl DEADLINE
```

Replace `DEADLINE` with a future numeric Unix timestamp. Direct replay output and temporary/cache environment paths must remain under this task's ignored generated directory. Compare entire lines including trailing newline; `GENERATED_MANIFEST.json` supplies file byte counts and SHA-256 values.

The controller always uses one awaited single-thread Node child. Numeric/UV pools are set to one. `balanced(base,n)` iterates increasing trial ids, selects equal EN/FI by trial%9, and interleaves the two language lists; all nine books participate. Every law in one arm uses the identical source trials and key_trial=trial. Pilot bases B/C/D/E are 97000000/97010000/97020000/97030000; main bases are 97100000/97110000/97120000/97130000. Main m layers execute 12,16,8,20, all retained arms per layer. No packet is reused from the pilot. Validation RNG seeds are 97099999 (20 independent NumPy checks) and 97100000 (8 byte replays).

The intact isomorph detector is required to construct the bc/T_bc scalar masks on every packet. The six structure statistics and scope-8 closures are evaluated only in scalar/S2-qualified main cells. Full-card historical replay checks do not enter new reference denominators. All b/S2 arm-effect p values and within-cell Spearman correlations are descriptive.
