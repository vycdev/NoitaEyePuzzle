# Reproduce the Separator size profile

Use the pinned Apple Silicon Python, Python-SAT, SciPy and Clang versions in
`STAGE0.json`. The replay reads the step 1993 development packets, the step 1995
freeze and Finnish size-11 witness, and the first archived English size-16
packet from step 1999. `PROFILE_PLAN.json` records the exact packet pins. The
step 1993 and step 1995 generated inputs are under the sibling lane 1 clone.
The rebuilt guard uses the original Mach-O install name so its hash can match.

The following runs a new intake and full two-worker profile in a fresh ignored
folder of this clone. Run from the repository root. It leaves the historical
receipts and sibling clone alone.

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
import sr2010_run as run
from ft1578_runtime import awake, environment, free_disk, interruptible, utc, write

run.OUT = run.WORK / 'reproduction'
run.OUT.mkdir()
run.WORK = run.OUT / 'generated'
run.BUILD = run.WORK / 'build'
environment(run.WORK / 'tmp')
interruptible()
write(run.OUT / 'START.json', dict(start_utc=utc(), start_awake=awake(),
                                  hard_awake_seconds=12600, free_bytes=free_disk()))
run.intake()
run.profile()
PY
```

Each proof or first-key time is recorded in the worker at the decision. The
controller accepts decisions within 20 CPU seconds and separately records all
CPU charged at process reap, including limit delivery and shutdown. Startup,
search and cleanup timing can vary between runs. Each witness is checked by
independent physical re-encryption of the nine messages.
