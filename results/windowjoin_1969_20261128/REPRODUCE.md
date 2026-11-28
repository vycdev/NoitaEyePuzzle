# Reproduce step 1969

Use the repository root, the frozen Python environment at
`~/eyeloop/venv/bin/python` and Apple Clang. The [freeze](FREEZE.json) pins
the code, build hashes, calibration rule, public source editions, caps and
ladder. The [start receipt](START.json) applies to the original run. Use a
separate ignored task directory and a new awake budget for a new replay.

- Rebuild the launcher from `scripts/jl1966_limit.c` and its address-space
  helper from `scripts/sh1723_limit.c`. The original commands are in
  `scripts/wj1969_run.py`. The launcher sets a 5 GiB private-VM ceiling and
  the case CPU limit before exec. The controller also samples resident memory
  and reaps only its own workers.
- Recreate the archived 36-character baseline packet with
  `jl1966_run.frozen_packet`. Check the baseline input and witness against
  [the replay receipt](ARCHIVE_REPLAY.json). Warm-up cutoffs depend on process
  speed, so matching witness hashes do not imply matching search times.
- Recreate copied pilots with `changed_pilots`. This applies
  `wj1969_windows.project` to each authenticated step 1956 practice answer,
  retaining the original key. The copied solver inputs can also be constructed
  from [pilot glyphs](PILOT_CIPHERTEXT.json), [patterns](PILOT_PATTERNS.json) and
  [the detector](DETECTOR_RULE.json), without the evaluator files.
- Recreate the eight detector draws with `copied_draw` and the seeds under
  `CALIBRATION` in `scripts/wj1969_cases.py`. Their glyphs are in
  [the detector panel](DETECTOR_PACKETS.json). Each draw applies the step 1942
  projection and uses its key sampler, with the four pinned public books.
- Run `wj1969_run.py toys` for exhaustive toy checks and
  `wj1969_run.py no_windows` for the archived windows-off comparison.
  The original run pushed the freeze and seed draw in separate commits.
  Reuse the committed seeds for reproduction. The experiment controller only
  materializes fresh cases if the pilot opens the ladder and a rung reads
  both pilots. Solver subprocesses receive the packet path only. Evaluator
  files are held separately by convention, with no operating-system access
  isolation claimed. First-witness hashes are sealed before fresh grading.
