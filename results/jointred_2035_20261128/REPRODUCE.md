# Reproduce the step 2035 Separator practice ladder

Use macOS arm64, Python 3.12 and python-sat 1.9.dev17 with the native module
pinned in the archive receipt. The step 2032 frozen copy, stage receipts and
synthetic 27-card diagnostic packet, the step 2026 synthetic archive replay,
the abstract step 1850 frame, and the four lane 3 public books are inputs.
Their commitments are in the archive, degeneracy and generator receipts.
The books' raw and normalized hashes must match step 2000. Work in a checkout
with the previous steps' required ignored files available on their pinned paths.
The copied step 2032 build can also be restored from commit `c09967e91`.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
python -B scripts/jr2035_run.py preflight
python -B scripts/jr2035_run.py stage0
python -B scripts/jr2035_run.py freeze
python -B scripts/jr2035_run.py run
```

Use a fresh step 2035 results directory to regenerate the run. The commands
retain the first monotonic start across stages. Source and shuffle seeds are
fixed by case label. Regenerated solver packets and evaluator keys should
match their hashes. Native run times and the last checkpoint before a cap
depend on process scheduling. Workers receive only the synthetic packet and
public settings. The controller seals their saved outputs before grading.

The benchmark reuses the frozen solver for first-key searches. The gated
multiplicity routine would load the saved puzzle-level lazy clauses and block
the physical space schedule, then accept only replay-consistent charts with an
unseen schedule. The SAT backend rebuilds its internal clauses. An exhausted
schedule search would leave possible different letter readings with the same
spaces outside its test.
