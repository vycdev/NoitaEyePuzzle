# Step288 reproduction

Use Python 3.12 from `/Users/vycdev/eyeloop/venv/bin/python`, PySAT 1.9.dev17,
CaDiCaL195 and Apple clang++ with C++17. Numerical thread pools are set to one.
Run from the repository root; all temporary/cache/bulk files are under this
new task's ignored `generated/` tree. Never overwrite this historical run.
For reproduction, copy these sources into a new task directory and set a new
start/deadline and new note/pending output names in finalize.py before running them. No Eye input is needed or permitted.

`setup.py` authenticates step187's four exact packets and all four frozen code
pins, copies only solver observations, and creates the ablation input wrapper.
The copy `solver_v2.cpp` is byte-identical to step187's frozen source. The
wrapper's search body is copied verbatim; its sole added operation is restricting
reader/S domains immediately after build. `run_ablation.py` projects only the
supplied S/readers into identity-deck coordinates. A streaming gate materializes
D solely for that coordinate conversion, materializes r and S, lexically skips
U, and stops before the remainder of the evaluator container. No original D,
action, pair, region or heldout field is exposed to either research solver.
This is controlled component projection, not OS-enforced answer isolation.

```
mkdir -p results/known_text_cdcl_ablation_20261029/generated/tmp
mkdir -p results/known_text_cdcl_ablation_20261029/generated/cache
/Users/vycdev/eyeloop/venv/bin/python -B results/known_text_cdcl_ablation_20261029/setup.py
TMPDIR="$PWD/results/known_text_cdcl_ablation_20261029/generated/tmp" clang++ -std=c++17 -O3 -DNDEBUG -Wno-unqualified-std-cast-call results/known_text_cdcl_ablation_20261029/ablation.cpp -o results/known_text_cdcl_ablation_20261029/generated/ablation
/Users/vycdev/eyeloop/venv/bin/python -B results/known_text_cdcl_ablation_20261029/run_ablation.py
/Users/vycdev/eyeloop/venv/bin/python -B results/known_text_cdcl_ablation_20261029/validate.py
/Users/vycdev/eyeloop/venv/bin/python -B results/known_text_cdcl_ablation_20261029/run_development.py
/Users/vycdev/eyeloop/venv/bin/python -B results/known_text_cdcl_ablation_20261029/finalize.py
```

The exact original packet names are given in STAGE0.json. The tiny gate reads
only the ten exact named numeric fixtures and corresponding independent
complete-key enumeration files in step187's generated manifest. If those are
missing, regenerate in a new directory with the pinned step187 tiny generator
and oracle; do not write historical artifacts. Full-size controls use fresh
seeds 288100000..288100002, N83/m8, 317 known characters, EN27/FI30/uniform and
EN27/arbitrary-S laws. The two invalid relative actions have distance1 (wrong
parity) and distance10 (an 11-cycle, correct parity but over m8); both pass the
support<=16 relaxation and must be rejected by CEGAR.

The binding batch has four 1200-second caps including CNF construction. It
receives no supplied component or planted hint and uses no previous solver
state. All four outputs are sealed before independent evaluation. Counter
snapshots and native CaDiCaL statistics are ignored bulk artifacts; compact
receipts report their values. Native learned-clause accounting uses exported
CaDiCaL195 const/public methods from the already loaded PySAT library, with no
private memory offsets or access to another process. See DESIGN.md for its
precise interpretation. Optional binary DRAT logging is implemented but is not
required for the timed batch.

A capped result is UNKNOWN, not UNSAT or a model exclusion. Even a complete
known-text training fit is zero owner unknown-plaintext recovery-gate credit.
No fresh plants or actual Eye run are launched by this task. On a development
pass only a fresh protocol is preregistered for a later owner/orchestrator task.
