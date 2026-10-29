Run in a disposable copy of this task's owned directory, because these commands overwrite receipts and ignored outputs. The frozen code hash is in PROTOCOL.json; solver times may vary. The installed Python 3.12 environment must contain the same OR-Tools version stated there. Run one command at a time from the repository root:

```sh
export TMPDIR="$PWD/results/cycle3_small_r1_cpsat_screen_20261029/generated"
export TMP="$TMPDIR" TEMP="$TMPDIR" PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python scripts/cycle3_small_r1_cpsat_20261029.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cycle3_small_r1_cpsat_20261029.py main
/Users/vycdev/eyeloop/venv/bin/python scripts/cycle3_small_r1_audit_20261029.py
```

The first command exhaustively reruns the barrier and pilot; the second freezes settings, generates the four seeded packets, solves sequentially, seals output hashes, then audits; the third performs the independent structural and gather audit. Output and timing hashes are naturally run-specific. The concrete N=4 alternative is in ALTERNATIVE.json and can be replayed directly under the stated physical law.
