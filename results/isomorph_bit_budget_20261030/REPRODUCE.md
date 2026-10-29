# Step362 reproduction and the stopping boundary

Use Python3.12 standard library and clang++ with C++17. No installation,
corpora, historical packets, Eye inputs or geometry are needed.
From repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/isomorph_bit_budget_20261030/run.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/isomorph_bit_budget_20261030/audit.py
```

For archival reproduction copy this task directory to a fresh task-local
destination first, retaining its code and using a fresh generated/ directory;
run.py resolves paths relative to itself. This avoids overwriting the saved
clock, seal and receipts. It repeats the same deterministic stopped experiment,
not a restarted research campaign. Neither script has a pilot/main branch.

run.py sets numerical pools1, cache and TMPDIR under its ignored generated/
directory, compiles one single-thread C++ executable, waits for it, and writes
the compact stopped result. It makes no process scheduling or machine-setting
changes. All seeds are toy362000000; main362100000+ is unused.

The original DESIGN.md contains the explicitly preserved LF4 gauge error.
Read ERRATUM.md with DESIGN.md and STAGE1.json. The unqualified original N83
gauge field is withdrawn for LF4, not silently repaired. Audit verifies the
initial seal, saved physical fixtures/counts, and the correction without
restarting enumeration. Output timings and compiled-binary hashes can vary
between machines/builds; integer counts and fixture arrays must be identical.

The initial whole-task UTC start in run.py is historical. A much later replay
will trigger its hard-limit check; an archival reproduction may replace only
that historical timestamp in its separate copy, documenting the change. This
does not authorize any new estimator or scientific cases.
