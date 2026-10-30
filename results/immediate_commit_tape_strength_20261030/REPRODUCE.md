# Reproduction

From a disposable checkout with an empty `generated/`, use the pinned step582
INPUTS manifest and the nine public books. No Eye inputs are used. One worker
and numerical thread; no null packets or queued routines are involved.

```sh
D=results/immediate_commit_tape_strength_20261030
mkdir -p "$D/generated/pilot" "$D/generated/main" "$D/generated/validation" "$D/generated/tmp" "$D/generated/cache"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 EDIT_NAMESPACE=607000000 NOITA_DATA_ROOT="$PWD" TMPDIR="$PWD/$D/generated/tmp"
P=/Users/vycdev/eyeloop/venv/bin/python
node --single-threaded --v8-pool-size=1 "$D/controls607.cjs" "$D/generated/toys.jsonl"
$P "$D/controls607.py"
$P "$D/jobs607.py"
printf '%s\n' '{"trials":[606999999],"stage":"control"}' > "$D/generated/control_jobs.json"
node --single-threaded --v8-pool-size=1 "$D/generate607.cjs" "$D/generated/control_jobs.json" "$D/generated/control_packets.jsonl"
node --single-threaded --v8-pool-size=1 "$D/mutations607.cjs" "$D/generated/control_packets.jsonl"
$P "$D/fixtures607.py"
/usr/bin/time -p -o "$D/generated/pilot_generate.time" node --single-threaded --v8-pool-size=1 "$D/generate607.cjs" "$D/generated/pilot/jobs.json" "$D/generated/pilot/packets.jsonl"
/usr/bin/time -p -o "$D/generated/pilot_score.time" $P "$D/analysis607.py" pilot
$P "$D/pilot_gate607.py"
```

The last command deliberately exits nonzero on the frozen UNPOWERED gate; do
not generate main blocks. Timing-dependent forecast fields will vary. The
full pilot packet and score files preserve all attempts and outcomes; generated
SHA-256 manifest authenticates this run. The first writer rehearsal failed on
one-block t intervals; the committed code incorporates the single fix and
reproduces the passing rerun. A shell without `python` required the explicit
interpreter above.
