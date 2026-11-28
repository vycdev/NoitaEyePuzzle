# Replay step 1983

Use macOS and the pinned Python, SciPy and python-sat versions in
[FREEZE.json](FREEZE.json). Use a disposable checkout with fresh ignored
output directories. The baseline packets are synthetic. The
[step 1966 archive](../joinlow_1966_20261128/PRACTICE_PACKETS.json) supplies the
solver-facing glyphs and patterns, and
[step 1956](../movefree_1956_20261127/REPRODUCE.md) describes how to restore the
separate synthetic answers. The intake also reads the original step 1981 binary
and archived witness stream from the sibling lane 2 checkout.

Run the 24-deck exhaustive check independently.

```sh
py=~/eyeloop/venv/bin/python
work=results/supportsat_1983_20261128/generated/replay
mkdir -p "$work"
"$py" -B scripts/sj1983_toys.py "$work/toys.json"
```

To replay a single ceiling case from the frozen input, use the command below.
Set the replay tag to `FI1` for the Finnish deck. The original
`generated/ceiling/EN1/support.json` is pinned in the freeze. If missing, derive
the support from the step 1956 answer by subtracting its space site modulo
83 from each non-fixed position, then sort the positions. Encode those
positions and their complement as `support_in` and `support_out` with
`relative_support` set to `true`, using `ft1578_runtime.write`.

```sh
PYTHONPATH=scripts "$py" -B - <<'PY'
from sj1983_pilot import FREEZE, LAUNCHER, ROOT, WORK, WORKER
from sj1983_run import batch, run_native
from ft1578_runtime import awake, environment, read, verify, write
from jl1966_run import frozen_packet

environment(WORK)
end = awake() + 900
if not LAUNCHER.exists():
    run_native(["clang", "-O2", "scripts/jl1966_limit.c", "-o", LAUNCHER], end)
tag = "EN1"
spec = read(FREEZE)["cases"]["ceiling"][tag]
path = frozen_packet(WORK / "replay" / tag, 24, tag)
verify(spec["packet"], path)
disclosure = ROOT / verify(spec["disclosure"])["path"]
write(path.with_name("support.json"), read(disclosure))
cap = spec["cap"]
job = (tag, (WORKER, path, cap), path.with_name("worker.log"), cap)
write(path.with_name("process.json"), batch([job], end)[tag])
PY
```

The worker accepts `--opening-tree` for the optional step 1978 clauses.
Leave it omitted to reproduce the pilot. Capped runs report the last
completed conflict and propagation sample. Replay timings can differ.
