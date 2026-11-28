# Replay step 1995

Use the repository's macOS Python 3.12 environment and the compiler and
Python-SAT build pinned in the two inherited freezes. The new protocol
pins the worker wrapper, the 1993 packets, the step-1966 book editions
and the rebuilt binaries. The guard library's Mach-O install name embeds
the original clone path. The intake recreates that install name while
writing both builds under this step's own ignored directory.

For an individual replay on this clone, give the worker a copy of the
solver's `input.json` in a new subdirectory of this step's
`generated/`. The recorded solver packet hashes are in the stage
receipts. Set the build, case and CPU ceiling to the values for the
desired result. For a Stage 1 packet use `solver=ws1993`, `cap=900`
and the recorded singleton `width` range. The archived 1993 packet
has the same ciphertext and pattern with the wider range. Use
`solver=jl1966` and integer `width=16` for the fixed-size reader.

```sh
work="$PWD/results/widefix_1995_20261128/generated"
solver=ws1993
cap=900
mkdir -p "$work/manual-replay" "$work/tmp"
source="$work/size-supplied/EN1-m11/input.json"
cp "$source" "$work/manual-replay/input.json"
export TMPDIR="$work/tmp" PYTHONHASHSEED=0
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
"$work/$solver/${solver}_limit" 5368709120 "$cap" ~/eyeloop/venv/bin/python -B \
  scripts/wf1995_worker.py "$solver" "$work/manual-replay/input.json" "$work/$solver"
```

The worker stores its first witness, when found, and CPU timestamp beside
the copied packet. Use `jc1962_cases.replay` with the gauge-converted
packet from `jl1966_cases.at_zero` to verify it. The replay function
expects integer `width`, so convert a range to the witness's counted
support size after checking membership. The stage controller performs
these checks before sealing results, then applies a single shared
crib-anchored renaming for the character score. CPU time and cutoff
outcomes may vary on replay.

The twelve finite cases use seeds 1995000–1995011 and the generator in
`scripts/wf1995_oracle.py`. To replay the complete comparison and
restart check, use a fresh ignored replay location and the saved
protocol and receipts. The helper takes the awake deadline as an
absolute reading from `ft1578_runtime.awake()`.

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
from wf1995_run import WORK, awake, environment
import wf1995_oracle as oracle

environment(WORK / "tmp")
# The oracle's local folder must be empty before a complete comparison.
# Use the saved same-clone build in the step's generated directory.
replay_work = WORK / "manual-oracle"
replay_work.mkdir(exist_ok=True)
(replay_work / "ws1993").symlink_to(WORK / "ws1993", target_is_directory=True)
oracle.run.WORK = replay_work
oracle.audit(replay_work / "oracle.json", awake() + 180)
PY
```

The projected 2,710.81 CPU seconds per case exceeded the frozen
2,400-second ceiling. No fresh portfolio packets were generated.
