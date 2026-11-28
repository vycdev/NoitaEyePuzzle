# Reproduce step 1994

Use a separate replay checkout with Python 3.12 and Apple Clang. Provide the
step 1992 binary and the pinned K18, K12 and toy wires from its local archive.
The step 1950 EN1 and FI1 practice key records are used to supply the space
site and grade the synthetic output. See the pinned inputs in the
[step 1992 replay instructions](../spaces12_1992_20261128/REPRODUCE.md).
All writes go to the step 1994 checkout. The old archives are read-only.

In the replay checkout, move the existing step 1994 clock and experiment
receipts aside before starting a new run. Set the UTC start to the actual
start of that run.

```sh
py=~/eyeloop/venv/bin/python
"$py" -B scripts/sr1994_run.py intake --started-utc "$(date -u '+%Y-%m-%dT%H:%M:%S+00:00')"
"$py" -B scripts/sr1994_run.py prepare-pilot
"$py" -B scripts/sr1994_run.py pilot
"$py" -B scripts/sr1994_diagnose.py
```

Intake runs the archived executable with the original K18 wire. The pilot
applies [the diagnostic patch](../../scripts/sr1994_frontier.patch) to a
disposable copy of the pinned source and builds it under this step's
generated directory. The compiler, flags, binary hashes and oracle checks
are in [TRACE_ORACLE.json](TRACE_ORACLE.json).

The pilot changes only the space entry of the wire's reader sites. All
other reader sites and the full reset deck stay hidden. The search visits
reset values in the original order. True-site runs stop at the first legal
witness or the CPU cap. Wrong-site runs exhaust or reach the CPU cap.
[PILOT_PLAN.json](PILOT_PLAN.json) gives the seeds, the candidate pools,
the exact sites and the packet hashes.

At a cap, the trace records the interrupted search phase, reset domain
sizes at that point and the stack of branch choices. On each frame,
`active: -1`function raw() { [native code] } means the search reached the stop check between siblings.
`unvisited_siblings`function raw() { [native code] } lists the choices still to try directly under that
frame. Each has its own subtree. The trace also keeps the smallest reset
domains seen at a fully propagated node. CPU caps may cut the two replay
runs at different nodes. The exact toy checks have no such clock dependence.
