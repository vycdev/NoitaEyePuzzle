# Replay step 1982

Use Python 3.12 with the repository's practice dependencies and Clang on
macOS. The experiment uses only the pinned step 1950 synthetic practice
packets. [PILOT_FREEZE.json](PILOT_FREEZE.json) records the full protocol,
the expected solver binary and the hash of every native input.
[Step 1981 replay instructions](../movesupport_1981_20261128/REPRODUCE.md)
describe how to restore the synthetic inputs.

Use a disposable checkout for timing and validation runs. The native
status receipts contain awake-clock and CPU timings, so hashes of
timing-dependent files can differ in an independent replay. To repeat the
intake and toy checks, clear the copied clock and validation receipts first.

```sh
py=~/eyeloop/venv/bin/python
rm results/supportbranch_1982_20261128/{START,STAGE0_START,STAGE0,STAGE1_START,TOYS}.json
"$py" -B scripts/sb1982_run.py intake --start "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
"$py" -B scripts/sb1982_run.py toys
```

For the published pilot, restore the tracked `STAGE0.json` and
`TOYS.json` to match the freeze. Launch the pilot with a fresh `START.json`
and no `STAGE1_START.json`. Regenerate the native packets as follows.

```sh
PYTHONPATH=scripts "$py" -B - <<'PY'
from sb1982_pilot import case_definition, ladder_cases
from sb1982_run import WORK
for case in ladder_cases():
    case_definition(WORK / "pilot", case)
PY
"$py" -B scripts/sb1982_pilot.py run
```

Use freshly generated directories for a timing replay. The controller
checks the committed protocol and packet digests before launching native
workers. If Clang produces a different binary, its timings belong to a
separate replay with a separately recorded binary pin. The key streams
and counters are sealed before the controller grades a bijective
renaming and independently re-encrypts each selected witness.
