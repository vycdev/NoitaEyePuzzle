# Step 2020 reproduction

The [protocol](FREEZE.json) pins the two unmodified readers, public source files,
source and search seeds, control rules and verdict. The macOS intake rebuilt
both reader toolchains from committed source. The native launcher needs the
archived executable basename and dynamic-library install name to reproduce the
Mach-O hashes. [Exact build commands and hashes](STAGE0_EXACT_BUILDS.json)

The first historical replays used the lane 1 step 2005 Finnish 2 packet and
the lane 2 step 2012 English 1 packet. Those are synthetic archives. The
rebuilt readers returned the same selected witness in both replays, with all
nine bodies verified. Two known-key toys cover move sizes 22 and 35.
[Intake](STAGE0.json)

From the lane 2 checkout with the archived assets and the pinned Python
environment, the original sequence was:

```sh
~/eyeloop/venv/bin/python -B scripts/pn2020_runtime.py 2026-11-28T16:04:15+00:00
~/eyeloop/venv/bin/python -B scripts/pn2020_run.py freeze
```

Commit and push the freeze before any fresh draw. The runner checks the
protocol bytes in both local HEAD and origin/main. It runs B first, then A,
and conditionally runs the 27-cell information rung. Each solver receives
only its packet in an opaque case directory. The evaluator keeps the answers
in memory until it has hashed and sealed the entire panel's outputs.

```sh
~/eyeloop/venv/bin/python -B scripts/pn2020_run.py run
~/eyeloop/venv/bin/python -B scripts/pn2020_grade_a.py finish
~/eyeloop/venv/bin/python -B scripts/pn2020_audit.py
```

The run uses an awake deadline anchored in START.json. For a new measured
replay, use a new local clock and task output area. Keep the same frozen seeds,
source pins, search programs and caps, and preserve the original receipts.
CPU-timed search can follow a different path at warm-start boundaries.
LOCAL_MANIFEST.json records the retained inputs, builds, outputs and witnesses.
[Panel A physical replay check](A_GRADING_CLARIFICATION.md)
