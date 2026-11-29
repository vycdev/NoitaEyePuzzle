# Reproduce step 2056

Run from the lane 3 repository on Apple Silicon with the Python 3.12 puzzle environment and the Apple clang version in the step 2012 freeze. The tracked receipts record the original UTC start and all measured awake checkpoints. A repeat needs a fresh ignored task directory and a fresh clock anchor in the new checkout. The step 2056 scripts take no Eye glyph input.

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH"
python -B scripts/rr2056_run.py stage0
python -B scripts/rr2056_run.py pilot
```

The intake reconstructs the archived English practice input from the local pinned Gutenberg 1260 copy and the step 2012 seed. It checks the input and selected key and text against the archived hashes. CPU timings in the native transcript change on replay. The English and Finnish language tables rebuild from the step 2000 public training pins. The fresh source books are Gutenberg 5186 and 13691. The step 2052 generator uses those books with the archived opening and copy-window geometry. The script gives the solver only the glyphs, deck, advance, search seed, deadlines and two language models.

If the pilot produces a qualifying read, run the following freeze command and commit the freeze and the new scripts before running the gate.

```sh
python -B scripts/rr2056_run.py freeze
python -B scripts/rr2056_run.py gate
```

When the pilot is unpowered or Gate R has a verdict, run the following commands. The diagnostic checks the required 45-minute allowance. Process CPU drives the search budgets, so fixed-width and flexible epoch timings may vary across runs.

```sh
python -B scripts/rr2056_diagnostic.py
python -B scripts/rr2056_run.py closeout
```

Packet and seal receipts identify solver inputs, stdout and progress logs. The graded receipts include source positions, replay and equivalence results, coverage by size, fixed-width CPU and flexible epoch CPU grouped by ending width. The native logs do not time individual moves inside flexible epochs. The small-move prelude reports its combined time for sizes two and three. The ignored `generated/` directory retains replay inputs, pinned executables and tables, solver outputs, and sealed evaluator sheets.
