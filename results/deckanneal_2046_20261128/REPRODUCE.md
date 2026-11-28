# Reproduce step 2046

Use an Apple Silicon Mac, Apple Clang, and the repository's Python 3.12 environment. The eight synthetic `price-en1` through `price-fi4` packets come from step 2027 in the sibling `NoitaEyePuzzle-lane3` clone. The step 2033 intake supplies their original hashes and the exact 24 toy draws. All accesses to that clone are read-only.

Start in a clean reproduction checkout. Archive its copies of this run's receipts before making a new `START.json` in the directory below. The original clock and input, build, and source hashes are in the tracked receipts.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
mkdir -p results/deckanneal_2046_20261128/generated/tmp
PYTHONPATH=scripts python -B - <<'PY'
from ft1578_runtime import awake, utc, write
write('results/deckanneal_2046_20261128/START.json',
      dict(utc=utc(), uptime_start=awake(), hard_awake_s=12600, max_workers=2))
PY
python -B scripts/da2046_run.py intake
python -B scripts/da2046_run.py freeze
python -B scripts/da2046_archive_audit.py
python -B scripts/da2046_run.py landscape
```

Use the following only after Gate L2 passes. The workers receive the four packet fields plus a seed and timing configuration. Input hashes and answer commitments are written before launch. Every output is sealed before grading. Search trajectories can change with process CPU timings.

```sh
python -B scripts/da2046_search.py freeze P
python -B scripts/da2046_search.py panel P
```

A passing P receipt opens `python -B scripts/da2046_search.py freeze G` and then `python -B scripts/da2046_search.py panel G`. The G freeze takes public corpus pins from the declared local book paths, and the generator draws seeds and controls from the step 2046 namespace. Each of the timed panels uses at most two workers. Their files are kept under `generated/` and pinned by the receipts.
