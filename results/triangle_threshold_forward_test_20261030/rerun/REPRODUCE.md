# Reproduction

In an isolated checkout, use the 65 pinned public inputs, Python 3.12 with scipy and Node, and an empty `rerun/generated` directory. The required synthetic control uses the authenticated lane-12 598 packet named in oracle623.py. Original start is deliberately retained in instrument623.py; override `START` in memory for later isolated reproduction. Run serially with one numerical thread. Never overwrite the recorded run. The previous 623 cohort is separate and is not an input.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 PYTHONDONTWRITEBYTECODE=1 EDIT_NAMESPACE=582000000 NOITA_DATA_ROOT="$PWD"
D=results/triangle_threshold_forward_test_20261030/rerun
mkdir -p "$D/generated/tmp"
printf '%s\n' '[{"id":"K0","trial":598100004,"stage":"main"}]' > "$D/generated/control_jobs.json"
node --single-threaded --v8-pool-size=1 -e 'require(process.argv[1]).run(process.argv[2],process.argv[3],process.argv[4],false)' "$PWD/$D/worker623.cjs" "$PWD/$D/generated/control_jobs.json" "$PWD/$D/generated/control_packet.jsonl" 1999999999
python "$D/oracle623.py"
python -c "import sys,datetime;sys.path.insert(0,'$D');import instrument623 as i,run623 as r;i.START=datetime.datetime.now(datetime.timezone.utc);i.controls();i.power();r.freeze();sec,val=r.stage('pilot',623010000,16);left=i.CAP-(datetime.datetime.now(datetime.timezone.utc)-i.START).total_seconds();forecast=2*(sec*8+val['seconds'])+1200;assert forecast<5400 and forecast<left;r.stage('main',623110000,128)"
python -c "import sys,datetime;sys.path.insert(0,'$D');import instrument623 as i;i.START=datetime.datetime.now(datetime.timezone.utc);import deliver623"
```

Compare parsed JSON and exact Markdown; timings, timestamp fields and absolute IO paths differ. The original command separately recorded PILOT_GATE before main; see CLOCK and gate. The 10,000 simulated cohorts are serialized under generated and use a fixed seed. Physical packet discovery uses two shared canonical implementations; the separately written literal oracle certifies graph maxima. Bulk hashes are in GENERATED_MANIFEST.json.
