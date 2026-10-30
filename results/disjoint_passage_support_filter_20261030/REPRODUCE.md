# Reproduction

Use the pinned local public source files and Python 3.12/Node; `INPUTS.json` records the 546 closure, and `FREEZE.json` pins pre-packet task files. All generated paths are task-local. In an empty copy of this task's `generated/` directory, create `tmp` and `cache`, then from the repository root run serially:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_passage_support_filter_20261030/run585.py controls
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_passage_support_filter_20261030/run585.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_passage_support_filter_20261030/run585.py main
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_passage_support_filter_20261030/audit585.py
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_passage_support_filter_20261030/run585.py replay main
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_passage_support_filter_20261030/summary585.py
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_passage_support_filter_20261030/fixture_audit585.py
```

The hardcoded historical start/deadline guard intentionally prevents later rerunning packet stages unchanged; for a fresh verification copy, substitute a new start and deadline in the copied runner and worker invocation without changing seeds or scientific settings. Runtime and clock receipts naturally differ; compare canonical packets, scores, rows and provenance rather than clock-dependent metadata or absolute IO paths. `summary585.py` rebuilds tables from rows and audits raw incidences. The physical and support audit programs are separate from the producer measurement code. No original 523/546 artifact is modified.
