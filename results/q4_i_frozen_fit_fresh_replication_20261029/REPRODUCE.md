# Reproduction

The inputs are the pinned step 241 artifacts in lane 4 and its listed dependencies in lanes 1 and 2, read-only. `INPUTS.json` identifies the eight step 241 receipts and two saved streams. `ACCESS.json` lists provider dependencies including lazy modules; the original 41 pins include the nine books and 121 plan library. Exact knots in `PROTOCOL.json` were independently reconstructed using training rows only. Knots canonical compact JSON SHA-256: `ae304ae3451613d08a2cb9a36a97e20a4d58aa0f317918c7c333665cae57c4`.

The commands rebuild deterministic scientific data in a new, empty task-owned directory. They require the pinned source paths, Python 3.12 and Node. Timestamped receipts and elapsed-time forecasts differ; compare packet and source hashes in `GENERATED_MANIFEST.json`. Evaluate the frozen positive-response and conservative runtime gate before main. In the original run the five-times multiplier was specified only at the pilot checkpoint, as the report discloses.

```sh
TASK=results/q4_i_frozen_fit_fresh_replication_20261029
RUN="$TASK/generated/reproduction"
mkdir -p "$RUN/generated/cache"
cp "$TASK"/{preflight.py,selection266.py,provider241.cjs,detector241.cjs,worker266.cjs,common241.py,validate241.py,gate266.py,final266.py,close266.py,independent266.py,supplemental_rehearsal266.py} "$RUN/"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1
export TMPDIR="$PWD/$RUN/generated" XDG_CACHE_HOME="$PWD/$RUN/generated/cache"
PY=/Users/vycdev/eyeloop/venv/bin/python
$PY -c 'import datetime,json,sys; from pathlib import Path; p=Path(sys.argv[1]); now=datetime.datetime.now(datetime.timezone.utc); (p/"START.json").write_text(json.dumps({"utc":now.isoformat()})+"\n")' "$RUN"
$PY "$RUN/preflight.py"
node --single-threaded --v8-pool-size=1 "$RUN/worker266.cjs" prepare
$PY "$RUN/selection266.py"
node --single-threaded --v8-pool-size=1 "$RUN/worker266.cjs" instrument
$PY "$RUN/gate266.py" instrument
$PY "$RUN/gate266.py" rehearse
$PY "$RUN/close266.py" freeze
$PY "$RUN/close266.py" verify
node --single-threaded --v8-pool-size=1 "$RUN/worker266.cjs" pilot
$PY "$RUN/gate266.py" pilot
# Check positive rank response and conservative forecast with 20-minute reserve.
node --single-threaded --v8-pool-size=1 "$RUN/worker266.cjs" main
$PY "$RUN/gate266.py" main
node --single-threaded --v8-pool-size=1 "$RUN/worker266.cjs" replay
$PY "$RUN/final266.py"
$PY "$RUN/close266.py" audit
$PY "$RUN/independent266.py"
$PY "$RUN/supplemental_rehearsal266.py"
```

`CLOSED_OUTPUTS.json` seals original outputs prior to historical comparison; supplemental receipts describe post-seal checks. Reproduction does not repeat the interrupted audit or the first selection-audit error; both are retained in the report. Original step 241 drivers are never invoked.
