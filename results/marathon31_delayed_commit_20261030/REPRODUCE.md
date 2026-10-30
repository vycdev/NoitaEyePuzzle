# Step548 reproduction

Run from the repository root. Python is `/Users/vycdev/eyeloop/venv/bin/python`;
NumPy and the system Node/clang toolchains suffice. One serial numerical worker,
all numerical pools1, inherited nice10. No package install or network fetch was
needed. `PIPELINE_INPUT_CLOSURE.json` pins all public books and transitive source
dependencies; `COPIED_PIPELINE.json` pins the locally copied modules. The research
checkout started at `dd9c7a54`; delivery pulled `0e96106d` without changing those
dependencies. Do not read any Eye input or private fixture.

The original frozen research commands, in chronological order, were:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon31_delayed_commit_20261030/design548.py
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon31_delayed_commit_20261030/predict548.py
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon31_delayed_commit_20261030/controls548.py encoders
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon31_delayed_commit_20261030/controls548.py moments
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon31_delayed_commit_20261030/fixtures548.py
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon31_delayed_commit_20261030/study548.py pilot
```

The complete Stage1 seal was written after the report/finalizer implementation,
before the first control. The preliminary prediction-preparation seal is retained.
Do not rerun these historical stage commands after their original deadline or
regenerate MENU citations against a later ledger and claim the original freeze.
**Main was not run:** the binding global power result is UNPOWERED. Namespaces:
forecasts548001000+, fixtures548008000/548009000+, balanced pilot548010000+;
planned main548100000+ was never generated. Source EDIT_NAMESPACE548000000.

For a deterministic reconstruction in an empty output folder, independent of all
old ignored packets, use:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/marathon31_delayed_commit_20261030/reconstruct548.py reconstruct_from_commit
```

Choose a fresh folder name below this task's ignored `generated/` on later runs;
the program refuses to overwrite an existing folder. It uses committed keys,
the exact known pilot IDs and pinned public books, reconstructs96 original/null
carriers, checks the original packet and score SHA receipts, physically replays
49,296 characters, independently checks all first events/runs/masks, and rebuilds
70 serialized finalizer fixtures. It generates **no new scientific group** and
does not amend the power rule or release a main experiment. Its execution deadline
is current time, while the original START and historical clock remain immutable.

`EMPTY_RECONSTRUCTION.json` records the completed same-input empty rebuild.
`audit548.py` additionally checks the saved original packets/rows, all source pins
and original serialized fixture rows; it was run during the original time limit.
Its existing replay filenames are deliberately write-once.

WB moment curves are deterministic finite sums. PIPE forecast samples are8,192
per book with MT19937 and the pinned seed schedule in `predict548.py`; exact
Monte Carlo bytes additionally depend on the C++ standard library's discrete
distribution implementation. They are predictive surrogates, not the TB3 cohort.
The integer/Fraction toy checks and independent fixed-K calculation are in
MOMENT_CROSSCHECK. Forecast seed support is not mechanical key entropy.

Bulk output, compiler binary and caches stay ignored; GENERATED_MANIFEST provides
byte/SHA receipts. `deliver548.py report` rebuilds the report from committed
receipts, and `deliver548.py fold` performs the authorized lane1 pending-ledger
integration (a repository mutation, not required for scientific reconstruction).
