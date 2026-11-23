# Reproduce step 1652

Run from the original lane 3 clone path with Apple Clang and the pinned
Python 3.12 venv. The original dynamic-library install names affect the
native hashes. In a replay, use a clean task-local output directory and
a new `START.json` with the same shape as the receipt here. Set
`start_awake` from `time.clock_gettime(time.CLOCK_UPTIME_RAW)`, set both
timestamps in UTC, and record free disk with `shutil.disk_usage(".").free`.
Create `generated/singleton770_1652/{tmp,cache,sources,packets,keys}`
and a local `.gitignore` containing `*`. Set `TMPDIR`, `TMP`, `TEMP`
and `XDG_CACHE_HOME` to the task's ignored directories. Use one numerical
thread and the original version recorded in `CHECKS.json`.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
python -B scripts/sr1652_panel.py checks
python -B scripts/sr1652_develop.py
python -B scripts/sr1652_panel.py pool-parity
```

The checks use the two named step 1650 panels, their retained packets
and keys, and the frozen 1648 assets. The development program uses those
opened packets, the named opened English packet, and the four works and
seeds listed in `DEV_INPUTS.json` and `DEV_SOURCES.json`. Mirror failures
are recorded in `CHILDREN.jsonl`. The first two attempts to obtain
Gutenberg 22786 never reached a pool or score. The completed pilot uses
65928 and 71242 for the Finnish development plants. The multiple-body
replay implementation was accelerated during development. The parity
receipt compares the retained literal run on `dev-en0-new0` with the
byte-translation version, including the full sweep and both score
profiles. If replaying the original capped run, the `repair` argument
to `sr1652_develop.py` reruns its exact request and preserves the
first-pass receipt before evaluating the completed pilot.

Run the following sequence only after the development power check
passes. The trial editions and seeds are fixed in the committed freeze.
If recreating the original interruption, run `sr1652_trial.py inputs`
after the freeze commit. The headerless public editions require the
catalog header recovery recorded in `SOURCE_METADATA_RECOVERY.json`.
The recovery verifies the raw editions and adds metadata to temporary
parser copies ahead of the body delimiters. The solver uses packet-only
inputs and seals the decisions before the grader reads the answers.

```sh
python -B scripts/sr1652_trial.py freeze
python -B scripts/sr1652_close.py freeze
python -B scripts/sr1652_source_retry.py prepare
python -B scripts/sr1652_close.py source
python -B scripts/sr1652_source_retry.py retry
python -B scripts/sr1652_trial.py solve
python -B scripts/sr1652_trial.py grade
python -B scripts/sr1652_close.py receipts
```

Pool hit and count stream hashes identify the raw sweeps. Every completed
sweep independently checks its distinct legal readings. After the
decision seal, exact pool membership uses a pinned stream and replays
any exact witness. Search timings can vary with machine load.
