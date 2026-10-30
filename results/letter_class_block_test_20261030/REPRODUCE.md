# Step 698 reproduction

The actual run began2026-10-30T12:08:37Z and stopped at the frozen32-block
pilot gate(a). No main or power simulation ran. Do not silently resume the
historical frozen clock/namespace or add an Eye read. A future scientific
campaign requires a new owner/orchestrator task, budget and namespace.

All Python invocations use `/Users/vycdev/eyeloop/venv/bin/python` by absolute
path. Set `PYTHONDONTWRITEBYTECODE=1` **before Python startup**, plus all
OMP/OPENBLAS/MKL/VECLIB/NUMEXPR/UV worker variables to1. Use task-local
generated storage for TMPDIR/XDG_CACHE_HOME/PIP_CACHE_DIR; common698 also sets
these for child processes. Compile the helper with task-local TMPDIR:

```sh
TMPDIR="$PWD/results/letter_class_block_test_20261030/generated" clang++ -std=c++17 -O3 results/letter_class_block_test_20261030/q698.cpp -o results/letter_class_block_test_20261030/generated/q698
```

Run sequence, in a new owned clone/output tree after updating only authorized
run-specific clock/namespace fields:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/letter_class_block_test_20261030/prepare698.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/letter_class_block_test_20261030/lemma698.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/letter_class_block_test_20261030/controls698.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/letter_class_block_test_20261030/freeze698.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/letter_class_block_test_20261030/run698.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/letter_class_block_test_20261030/validate698.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/letter_class_block_test_20261030/deliver698.py
```

The original preparation verifies committed662 copies and exact public book
hashes. It falls back read-only to lane1 only for absent public corpus files,
then copies the authenticated books below own generated/public_data. All
historical source files remain unchanged. Native code records actual file
reads; validation authenticates its exact external closure and forbids raw
Eye/private paths. Book/source/prototype seeds are fixed by the job generators.
The actual pilot jobs/prototypes/packets and full score rows are retained in
generated with sizes/hashes in GENERATED_MANIFEST. Compact per-arm rows and
all verdict/certificate/validation receipts are committed.

Controls are semantic, not just deterministic replay: full tiny partition
enumeration, a known bridge optimum, separately tallied MI, explicit adjacency
and capacity/bridge fault injections, known-partition iid controls, and every
real finalizer/renderer verdict branch. CONTROL_FAILURE_1/CONTROL_REPAIR
preserve the one consumed import correction. No second logic fault occurred.

CP-SAT wall caps can return different incumbents on a different machine.
Intervals/certificates, rather than false exact-value replay claims, are the
scientific result. Exact optima must agree; capped intervals can overlap while
incumbents differ. The fixed integer Q proposal budget is deterministic for a
given output and supplied selected-set partition; the independent literal MI
checker verifies its score. The canonical empty-directory final table rebuild
uses the sealed stored rows and reproduces JSON/Markdown/HTML byte for byte.
validate698 refuses to overwrite its regeneration/rebuild directories.

All phases run one computing worker at a time, including native subprocesses.
No helper daemon or worker remains running. The original pilot search itself
took15.41seconds; research controls, preparation, inspection and delivery are
included in the conservative UTC elapsed clock.
