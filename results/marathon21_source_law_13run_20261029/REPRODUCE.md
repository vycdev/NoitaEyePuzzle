# Reproduce step337

Python3.12 standard library and Node are sufficient; no new packages or network
access is needed. Use `/Users/vycdev/eyeloop/venv/bin/python` on the owner Mac
(the bare `python` command was absent from this executor shell). All nine
public books must match BOOK_PINS.json. INPUT_CLOSURE.json gives every exact
historical helper/book pin; source helper paths resolve within this checkout.
Do not fetch or read any private fixture or Eye input.

Preserve the sealed task directory. To regenerate scientific streams without
rewriting historical receipts, create a new sibling directory named
`results/marathon21_source_law_13run_20261029_replay/`, copy only the compact
files from this task there, and create its `generated/tmp` and `generated/cache`
subdirectories. Do not copy or overwrite the historical generated streams.
Own-directory pin paths in STUDY_SEAL.json are historical attestations; the
replay stage functions below do not modify that seal. The unchanged historical
source helper relative imports continue to resolve from the sibling directory.
The command below uses one serial worker with numerical pools1. It intentionally
does not rerun `setup.py`, which initializes the historical start anchor and
copies the original helper bytes.

From the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 node --single-threaded --v8-pool-size=1 results/marathon21_source_law_13run_20261029_replay/toy.cjs
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python - <<'PY'
import sys, json, datetime, time
from pathlib import Path
p=Path('results/marathon21_source_law_13run_20261029_replay').resolve()
sys.path.insert(0,str(p))
from study import *
now=dt.datetime.now(dt.timezone.utc)
save('START.json',dict(start_utc=now.isoformat(),anchor_utc=now.isoformat(),monotonic=time.monotonic(),cap_seconds=12600,workers=1))
z,ss=stage('rehearsal',337190000,2,ARMS)
assert z==finalizer(rows(GEN/'rehearsal_scores.jsonl'),ARMS)
(GEN/'rehearsal_report.md').write_text(report_text(z,'Two-group throwaway serialized report'))
z,ss=stage('screen',337100000,16,ARMS)
assert not z['selected'] and z['verdict']=='NONE'
PY
```

The original `study.py` deliberately remains pinned unchanged. Its runtime
rehearsal round trip succeeded before the scientific draw; it later reused
REHEARSAL.json for metadata. The audit restores the full aggregate as
REHEARSAL_FINALIZED.json and compares the previously pinned report exactly.
A replay can retain the stage aggregate directly rather than reusing that name.
Compare the replay TOY.json, SCREEN.json and generated packet/score streams to
GENERATED_MANIFEST.json. Worker stream records carry no clock-dependent values;
absolute paths affect IO receipts only. The original note/handoff are rendered
by report.py from compact receipts; report.py/audit.py clock calls always use
the historical anchor and should only be invoked during its measured run.

Scientific namespaces:337000000 tiny tape banks;337100000 screen trial IDs;
337150000 unused power pilot;337190000 two-group throwaway;337200000 unused main.
All book/source/key factory namespaces inside copied helpers stay unchanged.
The production planner does not condition on actions, ciphertext or the gate.
The initial donor-expansion bug is preserved in generated/TOY_INITIAL.json and
laws_initial.cjs; corrected finite outcomes are TOY.json, with its amendment.
No pilot/main streams exist because no screen arm passed.
