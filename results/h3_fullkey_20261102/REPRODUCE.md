# Reproduce step926 / resume the future job

Python interpreter: /Users/vycdev/eyeloop/venv/bin/python (3.12; NumPy).
Native build: Apple clang++, C++17, -O3, -dynamiclib. No package was installed.
Set LONGJOB_WORKERS=1 for step-sized tests; the future job may use1or2.
All task temporary/cache directories are under this result's ignored generated/.

The lane1 snapshot is self-contained, including the48operative source/model/book
files in GATE_FREEZE.json. The future runner copies ignored inputs. Keep these
files and their hashes; do not substitute a fresh checkout lacking the ignored
T models/public books. INPUT_COPY.json records the seven exact read-only lane3
source/model inputs, checked against918's historical freeze. No old plant
answers or running long-job copy were accessed. Tracked917 scorer/source code
executes unchanged with only basic/path bindings redirected by common926.

One-time regeneration order, from repository root, before any replacement study:

```
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/h3_fullkey926_prepare.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/h3_fullkey926_check.py controls
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/h3_fullkey926_check.py enumeration
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/h3_fullkey926_books.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/h3_fullkey926_freeze.py
LONGJOB_WORKERS=1 /Users/vycdev/eyeloop/venv/bin/python -B scripts/h3_key_gate_longjob.py --mode pilot --output results/h3_fullkey_20261102/generated/pilot --resume
/Users/vycdev/eyeloop/venv/bin/python -B scripts/h3_fullkey926_pilot.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/h3_fullkey926_cost.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/h3_fullkey926_resume_test.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/h3_fullkey926_recheck.py
```

The scripts' step926 checkpoint helper uses the original3.5-hour awake cap.
Do not rerun a freeze to alter this earned package. For later independent
reproduction use a separately authorized study/clock, preserving these receipts.
Provisioning books calls public Gutenberg only; the resume program never does.
Stage4 additionally called books.provision([46,145,55,280,829]) and then froze
GATE_H3_A27.md before timing. Raw/normalized/sequence hashes are in BOOKS.json.
All sources, fixed book exclusions and seeds are in the two protocols. The
first resume experiment used generated/resume_test; the stronger final test
uses generated/resume_positive and explicitly includes a positive candidate
chunk before coordinator startup. Their bulk logs/manifests/checkpoints remain.

Future job command, ONLY under lane3's later direction after the active job:

```
LONGJOB_WORKERS=2 /Users/vycdev/eyeloop/venv/bin/python -B scripts/h3_key_gate_longjob.py --resume
```

It generates the frozen nine fresh cases then, and resumes under
results/h3_key_gate/generated/. Gate inputs and answers do not exist in step926.
Completed output is RESULT.json, progress is PROGRESS.json, and atomic finished
chunks are under chunks/. SIGTERM drains only current own chunks before exit;
an unfinished chunk may repeat, a finished one is reused. Checkpoint candidates
are bound to inputs/partitions/counts; answer opening follows output sealing.
Formal pass requires every frozen plant/null condition in GATE_H3_A27.md.
The program never reads Eye data or writes a live request. REQUEST_DRAFT.json
is the handoff, not a request submitted to the long-job runner.
