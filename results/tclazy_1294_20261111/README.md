# TCLAZY1294 compact receipts

Synthetic puzzle research only. Primary settings and code hashes are in
PROTOCOL.json; Stage0 checks and the mandatory Finnish control determine entry
to every later stage. START/CLOCK record the conservative awake-time charge on
this never-sleeping Mac. CHILDREN records every timed launch and reap.

Build/check commands use `/Users/vycdev/eyeloop/venv/bin/python -B` as `python`:

- Initial finite checks: `python scripts/tz1294_run.py checks`.
- Required control: `python scripts/tz1294_run.py positive`.
- Conditional ladder: `python scripts/tz1294_ladder.py` (asserts Stage0 PASS).
- Independent physical replay: `python scripts/tz1294_replay.py --record`.
- Restore missing input/answer/LM bulk without changing prior receipts:
  `python scripts/tz1294_restore.py`.

These controllers use Python3.12, NumPy, SciPy and clang++; no new installation.
To repeat a timed experiment, use a fresh task storage namespace/clone and keep
these receipts unchanged. Code, flags, seeds and input hashes are frozen in the
controllers and receipts. Runtime-dependent solver outputs are not guaranteed
bitwise across machines. The committed BULK_MANIFEST records the original files.

Development true-path curves are diagnostic: the observer can only write
membership/rank logs and returns no information to search selection. No fresh
blindness claim is made for development calls. Selected outputs and complete
curves are sealed before grading. Partial prefix completions are independently
replayed, but never count as all-nine recovery certificates.
