# Reproduction

Use the pinned public files in INPUTS.json, the task-local worker and instrument, Python 3.12 with scipy, and Node. All writes are to an empty owned generated directory; the physical control additionally requires the 598 main packet file at the absolute lane-12 path in oracle623.py, authenticated by its recorded SHA-256. The control is a previously exposed synthetic packet, never a fresh-main selection. Preserve the historical certificate before running the production controls. Set numerical threads to one and execute sequentially. The original clock deadline is bound in instrument623.py; for a later isolated reconstruction override START in memory before invoking stages. Do not use the original output directory for a replay.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 PYTHONDONTWRITEBYTECODE=1 EDIT_NAMESPACE=582000000 NOITA_DATA_ROOT="$PWD"
D=results/triangle_threshold_forward_test_20261030
mkdir -p "$D/generated/tmp"
printf '%s\n' '[{"id":"K0","trial":598100004,"stage":"main"}]' > "$D/generated/control_jobs.json"
node --single-threaded --v8-pool-size=1 -e 'require(process.argv[1]).run(process.argv[2],process.argv[3],process.argv[4],false)' "$PWD/$D/worker623.cjs" "$PWD/$D/generated/control_jobs.json" "$PWD/$D/generated/control_packet.jsonl" 1999999999
python "$D/oracle623.py"
python -c "import sys,datetime; sys.path.insert(0,'$D'); import instrument623 as i; i.START=datetime.datetime.now(datetime.timezone.utc); i.controls(); i.power()"
python -c "import sys,datetime; sys.path.insert(0,'$D'); import instrument623 as i,run623 as r; i.START=datetime.datetime.now(datetime.timezone.utc); r.freeze(); sec,val=r.stage('pilot',623000000,16); print(sec,val); r.stage('main',623100000,128)"
python -c "import sys,datetime; sys.path.insert(0,'$D'); import instrument623 as i; i.START=datetime.datetime.now(datetime.timezone.utc); import deliver623"
```

The main run is permitted only after checking the pilot forecast, as in run623.py. Compare parsed JSON and byte-identical Markdown, not elapsed times, timestamps or absolute IO receipt paths. The power simulation is finite and the physical control, source and canonical detectors are shared historical dependencies. GENERATED_MANIFEST.json authenticates ignored bulk outputs of this execution.
