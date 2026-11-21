# Reproducing FASTEP29

Use the pinned step 1543 inputs and the same Apple Silicon PySAT 1.9.dev17
runtime. The public build source is the original PySAT archive recorded by
step 1519, read from the earlier lane's ignored directory and verified by hash.
All trace data, formulas, compiler intermediates and puzzle witnesses are
generated under `generated/fp1545`.

```sh
export PYTHONDONTWRITEBYTECODE=1
python="$HOME/eyeloop/venv/bin/python"
"$python" -B scripts/fp1545_run.py stage0
"$python" -B scripts/fp1545_run.py stage1
"$python" -B scripts/fp1545_run.py matched_raw
"$python" -B scripts/fp1545_run.py stage2
```

The script uses the awake-time origin in START.json. For a new measured
attempt, record a new UTC timestamp, `time.clock_gettime(time.CLOCK_UPTIME_RAW)`
and observed disk space before starting the stages. Stage 0 checks the supplied
keys and the historical prefix of the trace. Stage 2 uses ten seven-card puzzles
with seeds and inputs fixed in the checker. Stage 1's raw
formula is a signed little-endian int32 clause stream with zero terminators.
The trace hashes that same ordered stream during both 64-call probes, hashes
each signed phase hint individually and hashes every clause added after setup.
It records cumulative conflicts, decisions, propagations and restarts with each
result and the ordered additions before the next call.

The accepted binary, if any, is pinned before benchmark. Stage 3 verifies the
source and plan commit is present in `origin/main`. Stage 4 runs only when the
full cap fits. Profile-guided build reproduction can use the retained
`p3.profdata` pin to reuse the recorded training counts. A fresh timed training
run can collect a different number of calls and produce a different binary.
