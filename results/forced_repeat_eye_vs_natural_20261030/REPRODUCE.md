# Reproduction and scope

This run stopped FAILED_CONTROL in stage 1. Do not execute `reference` or `power` on this stopped run, and do not read the Eye cache. A new owner-directed study must complete preparation on a new frozen fixture construction before generating any reference cases.

Python: `/Users/vycdev/eyeloop/venv/bin/python` (3.12); Node uses `--single-threaded --v8-pool-size=1`. Numerical environment variables are one. No packages or network downloads were needed. `python` is absent as a shell alias in this environment, so all Python commands use the explicit interpreter. All writes are repository-local, with bulk and caches below this result's ignored `generated/` directory.

`prepare.py` records exact source origins, byte counts and SHA-256 values in INPUT_PINS.json. It restores the source/book closure from the exact lane 7 mirror paths, falling back to the named local paths, verifying each historical pin before copying into this clone. It never writes to lane 7. The unchanged detector is detector.cjs; correction498b.py is a byte-identical copy of study498b.py. CORRECTION_CALIBRATION.json is the pinned fresh 498b correction table, q=0/48; DOSE_CURVE.json is the pinned fresh main dose table, unused after the stop. LF4-TC6 uses the unchanged step381 encoder at legal N83/A27 or A30. No Eye-containing file is required for preparation or reconstruction.

Original commands, from repository root, using the explicit interpreter in place of `python`:

```
PYTHONDONTWRITEBYTECODE=1 python results/forced_repeat_eye_vs_natural_20261030/prepare.py
PYTHONDONTWRITEBYTECODE=1 python results/forced_repeat_eye_vs_natural_20261030/freeze.py
PYTHONDONTWRITEBYTECODE=1 python results/forced_repeat_eye_vs_natural_20261030/pipeline.py rehearse
```

The third command intentionally reproduces the recorded assertion failure on a fresh empty task-owned copy. The serial physical generator exports eight whole packets from two balanced fresh trial IDs starting at 524910000, doses 0 and 52, both laws. `pipeline.ids` picks the first qualifying English then Finnish ID; the actual selected positive fixture is K0-524910006-5. The failure is that its only detector window scores 27*3=81, below 97, so no accepted window is returned. Do not overwrite preserved evidence: use a separate repository-local ignored destination for a rerun, with the same source layout or adjusted root plumbing only, and compare to the retained pins.

The scientific empty-detector-route rebuild was not reached. The closeout only renders serialized failed-control rows and metadata:

```
PYTHONDONTWRITEBYTECODE=1 python results/forced_repeat_eye_vs_natural_20261030/closeout.py seal
PYTHONDONTWRITEBYTECODE=1 python results/forced_repeat_eye_vs_natural_20261030/closeout.py rebuild
```

`seal` preserves the already generated fixture outputs. `rebuild` requires its task-owned empty destination not to exist. The two prose copies match byte-for-byte; this limited delivery check earns no preparation PASS and cannot reopen the stopped study. BULK_MANIFEST.json pins all task-owned ignored files, including the restored source closure, jobs, physical packets and serialized fixture outputs. The note and shared ledger explain which quantities remain unmeasured.
