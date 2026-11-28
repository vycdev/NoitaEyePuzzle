# Step 1999 replay

The pushed [protocol](FREEZE.json) pins the source, eight public editions,
plant seeds, CaDiCaL options and budgets. The exact source is step 1966's
Python join with the byte-matched compiled launcher and resource library.
Seed 0 enters the archived worker with its default options. Seeds 1–3
set CaDiCaL's random seed and alter its initial phase preferences through
the same solver interface. [CaDiCaL 1.9.5 options](https://github.com/arminbiere/cadical/blob/rel-1.9.5/src/options.hpp)

From the lane 1 repository on macOS with the pinned venv:

```sh
~/eyeloop/venv/bin/python -B scripts/sj1999_replay.py check
~/eyeloop/venv/bin/python -B scripts/sj1999_replay.py regenerate
~/eyeloop/venv/bin/python -B scripts/sj1999_replay.py timed EN1 0
~/eyeloop/venv/bin/python -B scripts/sj1999_replay.py timed 1993-EN1-m16 1
```

- `check` validates the saved input and witness hashes and independently
  re-encrypts every witness. Keep the task's ignored `generated/` directory
  for this check.
- `regenerate` uses the frozen book URLs and hashes to reconstruct all
  fresh solver packets and evaluator answers in a new ignored directory.
  It checks every packet and answer against the pre-scoring draw receipts.
- `timed` copies a single tracked solver packet into a new ignored
  directory, applies the frozen CPU ceiling and records the first
  re-encrypting key if it finds one. A rebuild uses the same compiler,
  venv and local paths as the archived launcher's hash. Native CPU cutoff
  can move the warm-horizon boundary slightly between runs.

The original run executed `sj1999_run.py intake <start-UTC>`, ran the
full-key toy oracle, executed `sj1999_run.py freeze`, pushed that commit,
and then executed `sj1999_run.py fresh,portfolio,grade`. The stage 2 and 3
receipts seal the results and witness hashes before grading. The
[offline packets](FRESH_PACKETS.json) expose only synthetic ciphertext and
36-cell equality patterns with spaces. Answers and witnesses stay in
ignored task storage.
