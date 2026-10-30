# Step 693 reproduction

The 661 archive and exact named dependency closure are read only in `/Users/vycdev/code/NoitaEyePuzzle`. Use a fresh checkout of this task with an empty ignored `results/repeat_map_gate_relaxations_20261030/generated` directory. The source paths and hashes are pinned in INPUTS.json; do not read Eye inputs or private fixtures. The task's original absolute deadline was 2026-10-30 14:39:58 UTC for research and 14:59:58 UTC including delivery. A later reproduction can set the two deadline overrides below to its own authorized deadline; they change watchdog timing only.

From the repository root, with one worker/thread throughout:

```sh
set -e
export NOITA_693_START="$(date -u '+%Y-%m-%dT%H:%M:%S+00:00')"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1
export NOITA_693_DEADLINE=2100-01-01T00:00:00+00:00 NOITA_693_WORKER_DEADLINE=4102444800
export TMPDIR="$PWD/results/repeat_map_gate_relaxations_20261030/generated/tmp"
export XDG_CACHE_HOME="$PWD/results/repeat_map_gate_relaxations_20261030/generated/cache"
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME" results/repeat_map_gate_relaxations_20261030/generated/replay/generated
cp /Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/worker661.cjs results/repeat_map_gate_relaxations_20261030/generated/replay/
cp -R /Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/reused611 results/repeat_map_gate_relaxations_20261030/generated/replay/
cp -R /Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/public results/repeat_map_gate_relaxations_20261030/generated/replay/generated/
cp -R results/repeat_map_gate_relaxations_20261030/generated/replay results/repeat_map_gate_relaxations_20261030/generated/timed_setup
/Users/vycdev/eyeloop/venv/bin/python -c 'import json; a=json.load(open("/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/main/jobs.json")); t=a[0]["trial"]; json.dump([x for x in a if x["trial"]==t],open("results/repeat_map_gate_relaxations_20261030/generated/replay/jobs.json","w"))'
EDIT_NAMESPACE=661000000 NOITA_DATA_ROOT="$PWD/results/repeat_map_gate_relaxations_20261030/generated/replay/generated/public" node --single-threaded --v8-pool-size=1 results/repeat_map_gate_relaxations_20261030/generated/replay/worker661.cjs "$PWD/results/repeat_map_gate_relaxations_20261030/generated/replay/jobs.json" "$PWD/results/repeat_map_gate_relaxations_20261030/generated/replay/packets.jsonl" "$NOITA_693_WORKER_DEADLINE"
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_gate_relaxations_20261030/auth693.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_gate_relaxations_20261030/controls693.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_gate_relaxations_20261030/controls_full693.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_gate_relaxations_20261030/controls_q693.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_gate_relaxations_20261030/controls_boundary693.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_gate_relaxations_20261030/pilot693.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_gate_relaxations_20261030/pilot_verify693.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_gate_relaxations_20261030/paired_q693.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_gate_relaxations_20261030/pilot_sensitivity693.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_gate_relaxations_20261030/runtime693.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_gate_relaxations_20261030/run_census693.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_gate_relaxations_20261030/summarize693.py
NOITA_DATA_ROOT="$PWD/results/repeat_map_gate_relaxations_20261030/generated/replay/generated/public" node --single-threaded --v8-pool-size=1 -e 'const b=require("./results/repeat_map_gate_relaxations_20261030/generated/replay/reused611/vendor/scripts/repetition_structure_20261029.cjs").load();console.log(JSON.stringify(b.map(x=>({id:x.book,language:x.language,path:x.path,sha256:x.sha256,normalized_length:x.text.length,alphabet_length:x.alphabet.length})),null,2))' > results/repeat_map_gate_relaxations_20261030/generated/source_support.json
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_gate_relaxations_20261030/validate693.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_gate_relaxations_20261030/paired_q693.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_gate_relaxations_20261030/verify_sync693.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_gate_relaxations_20261030/offset693.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_gate_relaxations_20261030/publish693.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_gate_relaxations_20261030/delivery_verify693.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_gate_relaxations_20261030/manifest693.py
```

`runtime693.py` and `validate693.py` write new files in initially empty owned replay locations and deliberately refuse an existing target. The code reconstructs all numerical summaries and resamples from saved synthetic carriers; the source factory and canonical detector are shared only in genuine seed regeneration, and separate sample discovery/floor/physical implementations are checked against saved packets. Outputs with timestamps and timings will differ; numerical tables and Markdown are checked for canonical equality. The prior failed fixture, ordering and resampling attempts and their repairs remain in the committed receipts and ignored manifest.
