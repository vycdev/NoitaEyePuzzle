# Reproduce step 2097

Use macOS Python 3.12 with the frozen Python-SAT extension named in
[the replay receipt](STAGE0_REPLAY.json). The replay copies the archived
2093 launcher and guard from that step's ignored build directory and verifies
their bytes. The two archived size-16 solver packets, the 2089 practice answers,
and the 2089 packet and bank manifests must be available at their recorded
paths. They are synthetic. The fresh practice books have public download URLs
and byte commitments in [the profile plan](PROFILE_PLAN.json).

A fresh replay begins with a fresh output area and an awake clock. Preserve
the original receipts. For the same development sheets, put the saved profile
plan and its pinned books in the replay area before the profile command.
Fixed-input decisions can vary near CPU limits because the reader's warm
horizons are CPU-timed.

```sh
sf2097_python=~/eyeloop/venv/bin/python
"$sf2097_python" -B scripts/sf2097_run.py start
"$sf2097_python" -B scripts/sf2097_run.py replay
"$sf2097_python" -B scripts/sf2097_run.py correctness
"$sf2097_python" -B scripts/sf2097_run.py baseline
"$sf2097_python" -B scripts/sf2097_run.py profile
"$sf2097_python" -B scripts/sf2097_run.py portfolio
```

Run each conditional stage only after its predecessor admits it. The fixed
reader takes the hypothesized move size in `width`. The range worker takes
`[8, 16]` in that field. Both use the same native CPU and memory guard.
The durable portfolio records a reservation before launch, reuses completed
receipts and charges an unresolved reservation at its scheduled ceiling.
Capped SAT arms restart with a larger ceiling. Build time, repeated work and
screening all count against the case budget.

A passing portfolio with at least 75 minutes left permits the `freeze` command.
Commit the resulting `P31_FREEZE.json` and the pinned scripts before using
`p31`. That command seals only synthetic inputs and checks the worst-case
budget before launching any gate reader. Completed gate outputs are committed
to a receipt before evaluator grading.

[Retained file hashes](RETAINED.json) · [Toy comparisons](ORACLE.json)
