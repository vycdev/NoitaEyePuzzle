# Reproduce step 2064

Use the local Python 3.12 venv and Apple Clang. Run in a reproduction checkout from the repository root to preserve the original receipts. Bring over the step 2062 files at the exact paths in [Stage 0](STAGE0.json), including the pinned practice framing, corpus texts, language models, and the archived e=16 input and evaluator key. The three step 2059 stall packets and decks are read from the pinned paths in the sibling lane 2 clone. The task writes to this clone only.

Create a new measured-awake start for the reproduction and run the stages in order.

```sh
~/eyeloop/venv/bin/python -B - <<'PY'
import datetime, json, pathlib, time
p = pathlib.Path("results/exactmove_2064_20261129/START.json")
p.write_text(json.dumps(dict(
    utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    uptime_s=time.clock_gettime(time.CLOCK_UPTIME_RAW),
    hard_awake_s=10800,
    workers=1,
), indent=2) + "\n")
PY
~/eyeloop/venv/bin/python -B scripts/em2064_run.py stage0
~/eyeloop/venv/bin/python -B scripts/em2064_run.py stage1
~/eyeloop/venv/bin/python -B scripts/em2064_run.py retain
```

The case seed namespace is `step-2064/2026-11-29/em2064-v1`. [Stage 1 settings](STAGE1_PLAN.json), [pilot input commitments](PILOT_INPUTS.json) and the [output seal](PILOT_SEAL.json) record the development experiment. Awakened clock values, run times and hashes of files containing timing fields can change on replay. The exact scorer uses one fixed-cardinality dynamic-programming row per path prefix with the two previous rows retained. Reproduction uses no Eye glyph files.

[Retained files](RETAINED.json) pins the ignored binaries, synthetic sheets, score sweeps and final move records. The old and corrected scorers were timed through the same wrapper. Both compositions generate the same set because a right transposition conjugates to a left transposition by the current move.
