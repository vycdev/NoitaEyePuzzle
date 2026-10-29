# Marathon15 reproduction

Use `/Users/vycdev/eyeloop/venv/bin/python`, Node24+, and the existing public corpus files named in the pinned runtime IO. No Eye inputs are needed. Set `PYTHONDONTWRITEBYTECODE=1` and numerical thread pools to1. One awaited worker is used; `nice -n10` is requested for the Node child. A denied setpriority request is not bypassed.

In a new checkout with this task's generated directory absent, create `results/marathon15_20261029/generated/{tmp,cache}`. Commands, sequentially:

```
python results/marathon15_20261029/catalog.py
python results/marathon15_20261029/prepare.py
python results/marathon15_20261029/rehearse_controllers.py
python results/marathon15_20261029/freeze.py
python results/marathon15_20261029/run.py pilot
python results/marathon15_20261029/run.py screen
python results/marathon15_20261029/run.py validate
python results/marathon15_20261029/finalize.py
```

These controllers intentionally create bulk files exclusively and enforce the original UTC deadline. For later reproduction, use the frozen worker directly with saved jobs and a new task-local destination instead of changing or overwriting the historical scripts/receipts:

```
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle node --single-threaded --v8-pool-size=1 results/marathon15_20261029/worker.cjs draw results/marathon15_20261029/generated/pilot_jobs.json results/marathon15_20261029/generated/reproduce_pilot_new.jsonl 9999999999
```

Compare the resulting packet bytes with the SHA256/size in GENERATED_MANIFEST.json. Analogously use `screen_jobs.json` only if that stage was authorized by the binding pilot. Full seeds, algorithms, sources, tests, definitions and code pins are in protocol.json and MODULE_PINS.json. Statistics can be independently recomputed by `stats.score(packet)`; `physical.physical` uses an independent scatter representation. `PRECHECK.json` and `REHEARSAL.json` separate saved validation from fresh inference.

Large source/key/ciphertext packets, hand states, jobs and runtime IO are ignored generated storage. Only compact scripts, protocols, scientific receipts, report and the lane1 pending handoff are committed. No256 confirmation is run.
