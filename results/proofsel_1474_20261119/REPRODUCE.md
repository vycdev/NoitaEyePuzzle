# PROOFSEL reproduction

Run from the lane 1 repository root on the Apple Silicon Mac. Use Python 3.12 from
`~/eyeloop/venv/bin/python`. The environment needs NumPy and the frozen
python-sat CaDiCaL 3.0.0 extension. Set up a new ignored `generated/pf1474`
area if regenerating from a clean worktree. The drivers use the monotonic awake
clock, same two-worker limit and pinned parent assets.

- `~/eyeloop/venv/bin/python -B scripts/pf1474_replay.py` checks the published
  FRONTENTRY and CLAUSELEAN source pins and replays the two opened returns.
  FRONTENTRY's source and arm A binary are at the exact paths in its freeze.
  The compact native root exporter and original 1466 opened pool can be read
  from lane 2 using the committed pins. The opened 1470 files are read from
  lane 3 and their answers are regenerated from pinned books and seeds.
- `~/eyeloop/venv/bin/python -B scripts/pf1474_stage1.py` runs the finite toys
  from seed `147420261119` and both opened full-size controls. The wrong-reference
  checks fix the known far key for membership in the distance formula.
- `~/eyeloop/venv/bin/python -B scripts/pf1474_freeze.py` records the frozen code,
  proof settings, scoring tables and C1 guard. Commit that receipt before running
  `~/eyeloop/venv/bin/python -B scripts/pf1474_pilot.py`.
- If the opened admission passes, run `pf1474_panel.py plan` and commit and push
  its protocol before running `pf1474_panel.py inputs`. Commit and push the input
  and answer hash seal before `pf1474_panel.py admit` and `pf1474_panel.py run`. The
  runner reads the separate solver intake, which contains only puzzle and run
  inputs. Commit and push the output
  and decision seal before `pf1474_panel.py grade`. Use the same Python executable
  for each command. The case seeds, source editions, layout seed and null recipe
  are in the panel plan. Only the sealer and post-seal grader generate the fresh answer
  text. The sealer keeps no answer files.
- `~/eyeloop/venv/bin/python -B scripts/pf1474_close.py manifest` records file
  hashes and sizes for local bulk evidence. The retained witness pool from
  step 1465 has 1,000 keys out of 5,988 metadata rows and contains C1's top 20.
  The complete pools for the other opened cases use the published cutoffs.

The opened proof driver checks legal witness replay for any returned key or
counterexample. To replay one solver query with the same settings, use its
`launch.json` command and replace the last awake deadline argument before the
safety flags with the current `CLOCK_UPTIME_RAW` time plus 599.35. Run it through
the bounded driver so it has the disk and RSS checks. The searches use awake-time caps, so finish times and capped certificate streams can vary.
