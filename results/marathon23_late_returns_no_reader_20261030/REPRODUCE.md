# Step386 reproduction

From the repository root, with Python3.12/numpy in the owner venv and Node:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon23_late_returns_no_reader_20261030/replay_delivery.py results/marathon23_late_returns_no_reader_20261030/generated/replay_check
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon23_late_returns_no_reader_20261030/delivery_report.py --report-only
```

Use a fresh empty task-local replay directory. The original measured deadline is enforced; a later authorized reproduction must copy the runtime and explicitly reset its start/cap in the new task, preserving this frozen runtime. `replay_delivery.py` regenerates every completed physical stream using the committed job protocols and verifies packet bytes, independent physical decode/re-encryption, return counts, unchanged380 triangle support, null invariants, finalizer and tables. It writes only this task directory. `delivery_report.py --report-only` purely rebuilds the report from compact committed receipts; it does not need ignored packet files.

The original ordered run was `catalog.py`, `toy_run.py`, `run.py`, `replay.py` (receipt-lookup failure, original preserved), `repair_delivery.py`, `replay_delivery.py`, `delivery_report.py`. The separate delivery checker only corrects the rehearsal-receipt lookup; DELIVERY_CORRECTION.json discloses the failure and pins both checkers. No scientific code, finalizer, gate, draw or selection changed. `run.py` is a one-shot producer and refuses to overwrite packet streams. It authenticates all370 dependency pins and all nine pinned public books under `/Users/vycdev/code/NoitaEyePuzzle`, freezes before a complete two-group physical rehearsal, then runs the mandatory8-group pilot. Main is only run under the frozen pilot power and advancement gates. Numerical libraries have one thread; Node uses `--single-threaded --v8-pool-size=1` and one serial child at a time. No map build, network source download, installation, Eye input or unknown-key fitting is needed.

`INPUT_CLOSURE.json` lists exact read-only dependencies. `STUDY_SEAL.json` pins production code, gates, renderer and dependencies before the first full-size draw. `TOY_PROTOCOL.json` separately pins exactness before toy outcomes. Fresh group seeds are386090000+ rehearsal,386100000+ pilot,386200000+ main. Main uses2000 stratified whole-group bootstraps, seed386300000, preserving matched-arm dependence. Raw streams, artificial rehearsal/count fixtures and initial pre-toy versions are ignored with size/hash pins in GENERATED_MANIFEST.json.

Verdicts are delegated to the single production finalizer in study.py. No scientific branch has a second reporting taxonomy. The pending ledger handoff belongs solely to step386; lane1 owns all shared ledgers/maps.
