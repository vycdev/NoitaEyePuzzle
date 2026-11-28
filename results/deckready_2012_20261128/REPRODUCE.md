# Reproduce step 2012

Use macOS arm64, Apple clang, and the repository's Python 3.12 environment with NumPy and SciPy. Work from the repository root. `START.json` records the original UTC and measured-awake clock anchor. For a repeat in a separate clone, initialize a fresh run clock and use a fresh `generated/` directory under this result directory. The frozen commands stay the same.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
python -B scripts/dr2012_run.py assets
python -B scripts/dr2012_run.py intake
python -B scripts/dr2012_run.py freeze
```

Commit the generated `FREEZE.json` with the exact frozen sources before invoking the pilot. The runner checks that the byte-for-byte freeze is in `HEAD`. The panel requires a passing pilot receipt.

```sh
python -B scripts/dr2012_run.py pilot
python -B scripts/dr2012_run.py panel
```

The stage 2000 archive and public-book files are read from the explicit lane 3 paths in the runner. The original training corpus files are read from the paths in the step 2000 protocol. The A27 v3 assets come from step 1991's pinned copies in lane 3. The asset stage rebuilds the old executable and both n-gram tables and checks the archived hashes. It copies the public practice books and A27 assets into this step's ignored directory. It takes no Eye ciphertext as input.

The wire begins with the mode, advance, pseudorandom search seed, process CPU budget, and awake deadline. The next line is the physical starting deck. Nine lines each contain a body length and its glyph sequence. Both model paths are always supplied in the same order. The evaluator holds the answers in memory until the solver outputs are sealed. The answer and packet commitments, actual CPU timings, model and source hashes, and the predeclared seed derivations are in the compact receipts. A repeat of the CPU-timed annealing trajectory may differ with execution speed.
