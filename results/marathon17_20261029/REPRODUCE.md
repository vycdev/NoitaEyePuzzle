# Step238 reproduction

Python3.12 venv: `/Users/vycdev/eyeloop/venv/bin/python`. Libraries: numpy, scipy. Node's built-in crypto/fs/assert only. No package installation. Start with `PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1`. The executor and all helpers inherit macOS nice10; requesting a further +5 is sandbox-denied and unnecessary for below-normal priority. There is only one active worker; the controller waits while it runs. No busy waits or retained helper processes.

The exact mathematical model and planning alternative are in theory.md, literal code in encoders.cjs/capability.py, and hashes in CATALOG.sha256/CAPABILITY_PLAN.json/protocol.sha256. Source books and scientific dependency pins are in ACCESS.json/SAVED_PINS.json/MODULE_PINS.json. Copies source121.cjs and tc109.cjs preserve the original121/109 algorithms; their imports were relocated to task-owned files and this clone's identical b counter. The two historical TB3 ciphertext replays verify the relocation. Historical source, scores, packets, manifests and answers are never overwritten.

Generation IDs: pilot starts238000000, main238100000; trialmod9<3 is English. `balanced` selects alternating16/16,32/32 or64/64 EN/FI by skipping excess-language IDs. Core/selector/null keys use hash prefix238000000. The unchanged121 source and109 baseline salts are retained. Power seed238900001+n for n32/64,4096 replications; continuous planning preview seed238900000 (disclosed, not binding).

Original sequence: catalog.py; tiny.cjs; capability.py; prepare.py; freeze.py; run.py. `prepare` uses only two fixed saved229 sources/keys and their candidate implementations; saved fixture output is exclusive on first generation and authenticated reuse is allowed for verifier repairs. These16 development fixtures and768 tiny roundtrips earn no pilot credit. No238 scientific pilot/main packet is generated if capability fails.

For a deterministic non-destructive replay of the only statistical result, run:

```
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/marathon17_20261029/reproduce.py
```

This writes under a new task-local ignored replay directory and asserts every power number, tied-score floor and capability decision exactly. It neither draws a new cipher group nor overwrites a receipt. `run.py` also verifies all frozen source/code/input pins and refuses new jobs after a failed capability gate. Do not rerun catalog/capability/freeze over historical receipts. Rebuild an entire independent campaign only in a new task-owned path with a new protocol, never by editing these pins. Bulk SHA256/size records are in GENERATED_MANIFEST.json; no plaintext bulk is committed.
