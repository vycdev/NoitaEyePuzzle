# Reproduction and provenance

The predecessor's 607 pilot remains unmodified and is never imported. The
source625.cjs factory is copied from step 607 with textual step-number changes;
it calls the committed 582-pinned source/key factory. All 65 entries of
`results/queued_reader_tape_grid_20261030/INPUTS.json` authenticated before
pilot. Nine public books must be available at those pinned paths. Canonical
passage discovery is shared. engine625.cjs, inverse625.py and reducers625.py
are local implementations; the independently written prior slow625 recount
is disclosed as adapted from 607's validation code, not as new discovery.
The 597 freeze and controls were reviewed as background; its data were not
pooled. No 621 artifacts were accessed.

From repository root, with an empty task generated directory (the commands
below reconstruct the historical sequence, including its documented defect):

```sh
D=results/immediate_tape_strength_forward_20261030
mkdir -p "$D/generated/pilot" "$D/generated/main" "$D/generated/validation" "$D/generated/tmp" "$D/generated/cache"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 EDIT_NAMESPACE=625000000 NOITA_DATA_ROOT="$PWD" TMPDIR="$PWD/$D/generated/tmp"
P=/Users/vycdev/eyeloop/venv/bin/python
node --single-threaded --v8-pool-size=1 "$D/controls625.cjs" "$D/generated/toys.jsonl"
$P "$D/controls625.py"
$P "$D/jobs625.py"
printf '%s\n' '{"trials":[625999999],"stage":"control"}' > "$D/generated/control_jobs.json"
node --single-threaded --v8-pool-size=1 "$D/generate625.cjs" "$D/generated/control_jobs.json" "$D/generated/control_packets.jsonl"
node --single-threaded --v8-pool-size=1 "$D/mutations625.cjs" "$D/generated/control_packets.jsonl"
$P "$D/fixtures625.py"
/usr/bin/time -p -o "$D/generated/pilot_generate.time" node --single-threaded --v8-pool-size=1 "$D/generate625.cjs" "$D/generated/pilot/jobs.json" "$D/generated/pilot/packets.jsonl"
/usr/bin/time -p -o "$D/generated/pilot_score.time" $P "$D/analysis625.py" pilot
$P "$D/pilot_gate625.py"
node --single-threaded --v8-pool-size=1 "$D/generate625.cjs" "$D/generated/main/jobs.json" "$D/generated/main/packets.jsonl"
$P "$D/analysis625.py" main
node --single-threaded --v8-pool-size=1 "$D/generate625.cjs" "$D/generated/validation/jobs.json" "$D/generated/validation/packets.jsonl"
node --single-threaded --v8-pool-size=1 "$D/discover625.cjs" "$D/generated/validation/packets.jsonl" "$D/generated/validation/discovery.jsonl"
$P "$D/validate625.py"
$P "$D/report625.py"
```

Timing and UTC fields vary. Packet hashes, scores and report numbers are
deterministic; report625.py emits both the report and the late-only physical
contrast receipt. Validation script requires an empty `validation/rebuild`.
The executed protocol omitted the required pre-pilot keyed physical sign and
gate-failure rehearsals, and therefore its main is descriptive; do not use
these commands as a valid forward protocol or retrofit permission to step 607.

After the original run, the staged whitespace check found a trailing blank on
one line of analysis625.py. It was removed without changing executable logic;
the pre-pilot hash intentionally preserves the original version. Toy, mutation,
fixture, pilot calibration, all-main scoring, slow recount, rebuilt tables and
report were rerun after that edit. The recorded gate is this deterministic
rerun; its timing fields differ from the original.
