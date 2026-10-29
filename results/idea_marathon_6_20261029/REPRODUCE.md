# Reproduction

Run from the repository root with the existing Python3.12 venv (NumPy, SciPy, OR-Tools), Node and clang++. Keep caches and TMPDIR under this task’s ignored generated directory. All numerical and Node pools are1; never exceed6workers/threads.

The pinned historical books/code are listed in PROTOCOL.json and SOURCE_AUDIT.json. Do not modify historical inputs. A clean replay needs a new task output directory and UTC baseline; preserve frozen originals. The original exact sequence was:

```text
/Users/vycdev/eyeloop/venv/bin/python scripts/idea_marathon_6_20261029.py freeze
/Users/vycdev/eyeloop/venv/bin/python scripts/idea_marathon_6_20261029.py build
env UV_THREADPOOL_SIZE=1 NODE_OPTIONS=--v8-pool-size=1 node scripts/idea_marathon_6_20261029.cjs pilot
/Users/vycdev/eyeloop/venv/bin/python scripts/idea_marathon_6_20261029.py counter_pilot
/Users/vycdev/eyeloop/venv/bin/python scripts/idea_marathon_6_20261029.py pilot
# Continue only if PILOT.pass_gate.
env UV_THREADPOOL_SIZE=1 NODE_OPTIONS=--v8-pool-size=1 node scripts/idea_marathon_6_20261029.cjs mechanisms
/Users/vycdev/eyeloop/venv/bin/python scripts/idea_marathon_6_20261029.py flat_null
/Users/vycdev/eyeloop/venv/bin/python scripts/idea_marathon_6_20261029.py counter_mechanisms
/Users/vycdev/eyeloop/venv/bin/python scripts/idea_marathon_6_20261029.py summarize_m
# STAGE3_START.json is the clock checkpoint before Eye preparation.
# Eye access ONLY if candidates exist; no fitting.
/Users/vycdev/eyeloop/venv/bin/python scripts/idea_marathon_6_eye_20261029.py
/Users/vycdev/eyeloop/venv/bin/python scripts/idea_marathon_6_solvers_20261029.py
/Users/vycdev/eyeloop/venv/bin/python scripts/idea_marathon_6_closeout_20261029.py
```

Implementation corrections and the semantic novelty addendum are preserved separately; frozen catalog/protocol bytes stay unchanged. The early flatness list and CP parameter errors produced no null/CP solver result. Controller scripts also record scale/novelty receipts before closeout; see their derivations in the committed JSONs. Do not rerun closeout over an existing ledger entry. Native fingerprint validation covers288synthetic cases before one raw Eye read. No owner recovery gate is run. Compiled binaries, full packets, synthetic answers, chains, logs and caches remain ignored, with byte/hash commitments in GENERATED_MANIFEST.json.
