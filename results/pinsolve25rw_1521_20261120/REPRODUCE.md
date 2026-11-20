# Step 1521 reproduction

Run from the repository root with the archived 1512 sibling clone available
at `../NoitaEyePuzzle-lane2`. The exact dependencies, layouts and archived
pool commitments are in the 1512 seals and the step 1521 correctness receipt.
The toy generator seed is 152107. The historical synthetic answer generator
verifies the committed 1512 seed and answer digests from its read-only vault.

Use a clean reproduction checkout without previous step 1521 bulk data.
Set a fresh measured clock for the same 13,500-second run. The grading
commands publish their compact seals before opening the references.

```sh
mkdir -p generated/pr1521
printf '*\n' > generated/pr1521/.gitignore
export RO25B_HANDOFF_CLOCK="$PWD/generated/pr1521/replay_clock.json"
~/eyeloop/venv/bin/python -B -c 'import json, os, time; start=time.clock_gettime(time.CLOCK_UPTIME_RAW); open(os.environ["RO25B_HANDOFF_CLOCK"], "w").write(json.dumps(dict(deadline_awake=start+13500)))'
~/eyeloop/venv/bin/python -B scripts/pr1521_run.py correctness
~/eyeloop/venv/bin/python -B scripts/pr1521_run.py pilot
```

Each retained layout uses only its own legal candidates for unanimity. Empty
pools skip the pinned child. The frozen search uses 900 awake seconds, up to
2,000 distinct texts and a 4 GiB watchdog per child. Original entries remain
eligible for C1, and the 1502 shared-text fallback sees only the original arms.

On the recorded EN1 pass, the development command reuses its sealed solve.
The two English filtering controls had identical inputs, so they reuse those
pinned solves. The Finnish filtered inputs have their own timed children.

```sh
~/eyeloop/venv/bin/python -B scripts/pr1521_run.py dev
~/eyeloop/venv/bin/python -B scripts/pr1521_run.py fresh-seal
```

The fresh command is gated by a development pass. It pins the source works,
reader family, solver dependencies, budgets and evaluator seed hash before
generating the practice packets. For replay of the same sealed draw, retain the private
seed commitment and the local evaluator file. The run opens it only after
the solver's compact decisions and pool commitments reach origin.

Run the already sealed panel in this clone with the one-command handoff.

```sh
~/eyeloop/venv/bin/python -B scripts/pr1521_run.py fresh-handoff
```
