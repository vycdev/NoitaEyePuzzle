# W4PHASE reproduction

Use the repository checkout and the Python, CaDiCaL, table and input pins in
[FREEZE.json](FREEZE.json). Work in a fresh task directory when replaying a run.
The solver logs and certificates live under ignored `generated/w4g1486`.
The per-stage captures pin those streams. Each graded case pins a
`*.scores.jsonl` sidecar giving the S5 and known-answer grade of every
certificate, in order. Runtime and capped search results can vary with load.

1. Run `/Users/vycdev/eyeloop/venv/bin/python -B scripts/w4g1486_replay.py`.
   This replays C1 and the proposed lineage rule without solving anything.
   The lineage freeze was pushed before any Stage 1 solver work.
2. Push the settings in [FREEZE.json](FREEZE.json). Use
   `/Users/vycdev/eyeloop/venv/bin/python -B scripts/w4g1486_run.py` with
   `stage1` for the toy and full-size controls, then `stage2` for the pilot.
   The controller checks the pushed freeze, elapsed awake time and disk.
3. Use the same controller with `stage3` to apply the pilot rule and record the
   panel outcome. All solver children are timed individually and reaped.
   Both pilot children receive only a synthetic packet, its root domains and
   settings. Grading uses the opened synthetic answers after output capture.

[STAGE0.json](STAGE0.json) lists the named archive pools, allowed packet and
answer paths, file hashes, and C1 guard diagnostics. Stage 2 uses rung A for
A_en and rung C for new_en_C1. Stage 3 uses rung C throughout. C1 sees each
distinct legal text at its first encounter, and every complete key certificate
appears in the recorded stream. The 1,200 seconds are awake time measured from
child launch and include initialization.
