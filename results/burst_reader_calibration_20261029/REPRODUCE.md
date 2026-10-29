# Reproduce step338

Python3.12/numpy/scipy in `/Users/vycdev/eyeloop/venv`; Node built-ins. No
installation or download was needed. Set `PYTHONDONTWRITEBYTECODE=1` and numerical
thread pools to1; use `node --single-threaded --v8-pool-size=1`.

Historical order: `prepare.py` froze all scientific code/settings and exact input
hashes before the first draw; `run.py` ran the2-group rehearsal, closed its raw
stream, ran the complete finalizer twice, checked exact327 score reproduction,
then ran/closed/finalized the32-group pilot. Both AUCs failed the binding.75
threshold. No main draw followed. An8-group replay matched the first64 pilot
records byte-for-byte. `audit.py` independently recounts all272 rehearsal/pilot
packets and validates the failed gate without extending the scientific run.

Do not rerun `prepare.py` or `run.py` into their historical destinations. To
regenerate the pilot safely with a new output tag (exclusive creation), from the
repository root:

```sh
UV_THREADPOOL_SIZE=1 node --single-threaded --v8-pool-size=1 results/burst_reader_calibration_20261029/worker.cjs replay338_pilot 32 338100000
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/burst_reader_calibration_20261029/finalize.py close replay338_pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/burst_reader_calibration_20261029/finalize.py replay338_pilot
```

The raw stream must be byte-identical to `generated/pilot.jsonl`, whose hash and
size are in GENERATED_MANIFEST.json; stage names do not enter any scientific RNG
or raw row. Compare the score streams likewise. New receipts are task-local and
bulk remains ignored. The worker retains its original task deadline; for a later
reproduction, copy the task code into a fresh task location with the same root
resolution and explicitly replace only the start/deadline controller. Record
that controller change, retaining every scientific code/input pin and namespace.

The2-group throwaway uses namespace338000000; pilot338100000; main338200000 was
reserved and **never drawn**. Public pg1400/pg11940 corpus pins and the exact
transitive encoder/key-factory paths are in PROTOCOL.json. The only Eye-derived
inputs are the committed327 EYE.json burst lists and MAIN.json spectra; no raw
Eye file, private fixture or historical answer is needed. The result is
TOO_WEAK, not a main calibration, readable decryption, cipher-family exclusion,
or recovery-gate result. Report prose was formatted after generation without
changing frozen code, numbers or decisions.
