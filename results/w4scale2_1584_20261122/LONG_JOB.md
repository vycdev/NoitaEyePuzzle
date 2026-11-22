# Frozen W4 whole-text job · ready for a later request

Start after FULLTEXTLONG finishes and the owner directs a new run. The inputs
under `generated/ws1584/job/inputs` are open practice fixtures. JOB.json pins the
18 files and the workers. Each search gets all 1,027 letters, floor readers,
and zero copy ties, reset names or move rows.

| Order | Cards | Language | Plant budget | Matched shuffle budget |
| ---: | ---: | --- | ---: | ---: |
| 1 | 33 | English | 3,600 s | 1,800 s |
| 2 | 33 | Finnish | 3,600 s | 1,800 s |
| 3 | 37 | English | 7,680 s | 1,800 s |
| 4 | 37 | Finnish | 8,520 s | 1,800 s |
| 5 | 43 | English | 32,400 s | 1,800 s |
| 6 | 43 | Finnish | 32,400 s | 1,800 s |

The complete schedule reserves 99,000 awake worker-seconds (27.5 hours) within
the 48-hour worker budget. The budgets use two times the larger of the open
29-card baseline or the 33-card English lower bound, scaled to the target size.
The step 1568 L1249 exponents supply the scaling assumption because step 1584
has no larger certificate time. Each plant gets at least one hour and at most
nine. Stage 2 loaded both languages through 43 cards and certified their
supplied keys. The next sizes remain outside the frozen launch estimate.
At 83 cards the eager formula reaches about 89.3 million clauses and a 15.05 GiB
load estimate. The 6 GiB ceiling requires a compact or substantially lazier
encoder before a 48-hour 83-card attempt. The timing extrapolation in JOB.json
is illustrative and too sparse to establish an 83-card runtime.

Run one solver child with one computational thread. Require 6 GiB free disk and
7 GiB free plus inactive memory at every launch, and reap the child at a 6 GiB
RSS or awake cap. Each plant must physically replay all nine messages and
agree on every emission-relevant planted move entry. Its shuffle must prove
UNSAT before the next plant. Caps stop the ladder and leave feasibility open.
A valid shuffle key is a soundness alarm.

In the step 1584 clone, the package verification command is
`~/eyeloop/venv/bin/python -B scripts/ws1584_job.py verify`. For a later
authorized launch, use the same command with `run` in place of `verify`.
The runner locks its job directory and commits progress atomically under
`generated/ws1584/job`. It verifies terminal snapshots on resume and skips
finished units. For interruption, it keeps the prior snapshot, charges the
interrupted attempt its full reservation, and restarts that unit from scratch
only if the remaining worker budget covers it. Solver state is recreated.
The interruption and terminal-skip paths passed a simulated-child check.
