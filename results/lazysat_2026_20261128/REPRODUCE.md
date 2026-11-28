# Reproduce step 2026

Run in a separate macOS arm64 checkout with the same layout for the read-only
lane 2 and lane 3 archives. Use Python 3.12, python-sat 1.9.dev17 and Apple
Clang. Remove old step 2026 checkpoint files from the reproduction checkout
before starting so the runner records a new clock. Use the archived packet and
answer hashes from the intake receipt.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
python -B scripts/ls2026_run.py intake
python -B scripts/ls2026_run.py micro
python -B scripts/ls2026_run.py toys
python -B scripts/ls2026_run.py chart
python -B scripts/ls2026_run.py freeze
python -B scripts/ls2026_run.py pilot
```

Intake verifies the archived packets, answer keys, supplied-move decks,
language models and four rebuilt executables. The two SAT trials share a
600-second awake window and each have a 570-second CPU target. The historical
micro-pilot preceded the final cap polling and proposal accounting changes.
The toy oracle and the formal pilot use the final solver. The freeze hashes
the build, packet set, native backend and fixed job list. The solver reads
synthetic glyphs and flags. Its worker opens no answer keys. An independent
physical replay in the controller verifies any key before the evaluator
compares its move and deck with the archive.

The launcher checks free disk before each child and sets both active and
inactive fatal footprint limits in the macOS spawn attributes. The memory
control confirms a 32 MiB test allocation completes and a 128 MiB allocation
is killed under a 64 MiB limit. [Apple XNU spawn implementation](https://github.com/apple-oss-distributions/xnu/blob/main/bsd/kern/kern_exec.c)

The seeds are derived from the solver name and case label. Toy enumeration
compares complete sets of replay-legal moves with a nested move and deck
enumeration. SAT conflict slicing, CPU timing and other lanes' load can
change which proposals are reached by a cap. The per-case histograms count
clauses added by replay and omit the backend's internal clauses.
