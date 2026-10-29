# Reproduction

Use a fresh clone with the pinned step109 lane2 files and lane1 public corpora at the paths in PROTOCOL.json; authenticate all dependencies and the step109 generated packet/score manifests first. Python 3.12 with scipy and Node are required. Run from the clone root with Python bytecode disabled and all numerical pools at one. The generated directory must be fresh; the worker intentionally refuses to overwrite packets. The scripts embed this task's historical start/cap, so for later reproduction preserve them as historical evidence and use a separately reviewed reproduction-only clock override; do not modify or regrade the saved receipts.

1. `PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/tc_leak_m_screen_20261029/step134_precheck.py`
2. `PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/tc_leak_m_screen_20261029/step134_run.py`
3. `PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/tc_leak_m_screen_20261029/step134_audit.py`

No Eye input is required. GENERATED_MANIFEST.json contains byte sizes and hashes of the ignored synthetic bulk, and SEAL.json records the two main files before aggregate inspection.
