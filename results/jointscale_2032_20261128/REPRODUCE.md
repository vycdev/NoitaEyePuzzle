# Reproduce step 2032

Run in a clean macOS arm64 checkout with Python 3.12 and python-sat 1.9.dev17.
The step 2026 archive copies are read only. The four public Gutenberg sources
and their original protocol come from lane 3 at the paths pinned in
`FREEZE.json`. No lane 2 sheet or puzzle input is opened.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
export PYTHONPATH="$PWD/scripts"
export PYTHONDONTWRITEBYTECODE=1
python -B scripts/jx2032_run.py stage0
python -B scripts/jx2032_run.py freeze
python -B scripts/jx2032_run.py run
python -B scripts/jx2032_run.py retention
```

Use a checkout with no previous step 2032 receipts when regenerating them.
The original run published its freeze before the new pilot draw. Seeds and
corpus bands are fixed by case label. The oracle visits every canonical reset
and move and accounts for every legal reader bank and reader naming.
Learned clauses use no bank or name variables. The oracle checks each clause
against all projected legal keys. Caps, scheduling and native build differences
can change which proposals finish. Clause counts exclude the SAT backend's
internal clauses. First-fix fields record the first sampled root implication
proved by unit propagation of the opposite assignment. An empty field means
that no such implication was observed in the sampled checks.

Worker packets hold the nine glyph sequences and public model settings.
The workers receive no evaluator path. The controller hashes outputs before
reopening the separate synthetic evaluator files. Rung success additionally
requires the planted full text to agree under a single bijective naming of
the reader sites, with space fixed. The solver itself selects its first
physically legal nine-body replay.
