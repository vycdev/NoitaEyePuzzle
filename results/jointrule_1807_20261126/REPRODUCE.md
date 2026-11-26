# Reproducing the practice checks

Use macOS, clang++, Python 3.12, NumPy and python-sat. The frozen versions,
ordered rules, per-case CPU limits and input pins are in [FREEZE.json](FREEZE.json).
Use a separate replay checkout. Copy the stage's existing output and start
receipts to ignored storage before regenerating them. Leave pinned prerequisites
at their tracked paths and initialize a fresh `CLOCK_UPTIME_RAW` baseline in
`START.json` using the tracked file as the schema.

```sh
mkdir -p generated/jointrule_1807
printf '*\n' > generated/jointrule_1807/.gitignore
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B scripts/jr1807_run.py build
```

- `jr1807_data.py` replays the archived forbidden patterns on 20 random practice
  decks per rule with the `JOINTRULE1807/replay` seeds. The archived four book
  pins include their original public Gutenberg URLs. Missing books can be
  restored under the task's generated directory and are verified before use.
- `jr1807_run.py tiny` checks the independent fixed-bank oracle. The `sound` stage
  uses 30 full-size packets per book language and per rule. In a replay checkout,
  supply a fresh `STAGE1_START.json` deadline. The shapes are pinned by the
  base and extra tables from step 1804.
- The pushed `QUICK_FREEZE.json` and `FREEZE.json` authorize the `quick` and
  `power` stages, respectively. Their public practice packets regenerate from
  the source-block numbers, seed namespaces and indices in those receipts.
  The control digests in the stage receipts identify each emitted packet.
- The one-read guard protects the actual-input check. Reproduce the practice
  stages with synthetic decks only. The Eye receipt contains verdicts and
  position-only rejection certificates.
