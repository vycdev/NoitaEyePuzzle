# Step 2044 replay

Use arm64 macOS, Apple clang 21 and the repository's Python 3.12 environment. Run from the repository root. Set `PYTHONDONTWRITEBYTECODE=1` and point `TMPDIR` to the step's ignored `generated/tmp` directory. Use the Python interpreter from `~/eyeloop/venv/bin` where needed.

Set up a new replay with a current UTC and `CLOCK_UPTIME_RAW` start in `START.json` and the same 10,800-second cap. Preserve the original receipts when replaying. Run these stages in order.

```bash
python -B scripts/fr2044_run.py stage0
python -B scripts/fr2044_run.py stage1a
python -B scripts/fr2044_run.py stage1b
```

The runtime reads the four named synthetic B9 truth job inputs and outputs from step 2039's retained artifacts. Their hashes are in `FREEZE.json`. The exact repaired copy coordinates come from the step 2013 freeze. The 2039 rung plan supplies the body order and cuts. No Eye ciphertext is an input. The 12 toy seeds and four sampling seeds are recorded. Diagnostic clauses waived for archived word-rule violations are recorded by signed decision index. Tied cells can create holes in a body's prefix. The generated derivative uses the contiguous known flags for the original propagation and enforces the later assigned flags during exact deck checks.

The native executable reads an awake deadline, packet, normalized move, tied decision groups, word clauses and then a list of queries. A check tests one pinned prefix. A subtree starts at a pinned prefix and extends it chronologically to the stated added depth. Search time affects the precise number of nodes observed at the CPU cap. `STAGE1A.json` and `STAGE1B.json` are the complete measured profiles. The native files recorded under `FREEZE.json` and `STAGE0.json` remain in ignored `generated/build`.
