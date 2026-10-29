# Step213 reproduction

Python3.12 standard library and Node are sufficient. No package installation,
network request, source-corpus download, Eye input or producer import is needed.
Use `/Users/vycdev/eyeloop/venv/bin/python` explicitly: this shell has no `python`
alias. Disable bytecode, set numerical pools and `UV_THREADPOOL_SIZE` to1. Node
is invoked with `--single-threaded --v8-pool-size=1`. Sandbox nice+10 was denied;
there was one active serial research worker at inherited priority.

The exact original saved packet paths, source clones, selectors and counts are
in ACCESS.json and study.py:sources. Their sizes/hashes are in INPUTS.json and
were authenticated against step164's original pins and step166's original
manifest. No source file is modified. Restoring these ignored inputs is a
prerequisite on another machine; all compact receipts remain reviewable without
them. The study does not regenerate the original source populations by silently
substituting another source law.

The scientific command sequence, from repository root, is:

```
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/thirteen_run_theory_20261029/study.py theory
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/thirteen_run_theory_20261029/study.py rehearse
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/thirteen_run_theory_20261029/study.py census
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/thirteen_run_theory_20261029/pilot.py rehearse
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/thirteen_run_theory_20261029/validate.py rehearse
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/thirteen_run_theory_20261029/deliver.py rehearse
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/thirteen_run_theory_20261029/pilot.py freeze
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/thirteen_run_theory_20261029/pilot.py run
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/thirteen_run_theory_20261029/validate.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/thirteen_run_theory_20261029/deliver.py final
```

Do not run this sequence over the retained original receipts. Use a disposable
repository reconstruction with the recorded absolute source paths available;
restore the local O3 generated input at its repository-relative location and
update the input-location metadata to that reconstruction before making a new
seal. Absolute code-path pins and START's monotonic anchor are session-specific;
make a new START with the same cap and a new anchor. Keep the original protocol,
code and generated manifests beside the reconstruction for comparison. A fresh
generated directory is required: pilot packets/scores use exclusive creation.
Changing output/input locations is not permission to pool cohorts or retune
the frozen laws, RNG streams, tests or floors.

The RNG namespace is213000000. Source selection uses Random(213000001),16 plans
per language without replacement, alternating languages. Fresh key stream tags
are explicit in pilot.py; independent first/last/middle replay checks cover32
pilot packets. Fixtures use213900000 and are not pilot data. The initial output
directory contains only scripts/receipts; large keys, numeric supplied texts,
ciphertext, detector products and rehearsal exports stay ignored in generated/.
Their exact SHA256/size pins are in GENERATED_MANIFEST.json.

card213.py is a task-local copy of the step172 canonical definitions, with
unused scalar Eye targets/flags removed. detector213.cjs copies the same
canonical detector and changes only its task-local path guard. Fresh production
does not import historical producers or public-book loaders. Shared-source
span witnesses, independent scatter decoding, separate regex runs, original
detector replays and exact paired-test reaggregation are in VALIDATION.json.

The final note adds one editorial paragraph explaining the already sealed
max-offset floor failure. The frozen renderer output and before/after hashes
are retained in EDITORIAL_ADDENDUM.json/generated. No scientific code changed
after the protocol seal; SEAL_AUDIT.json verifies every pin. There was no formula
failure, external blocker, recovery attempt or proposed follow-on run executed.
