# Step 1670 reproduction

Use the step 1652 Python 3.12.15 environment, NumPy 2.5.4 and PySAT 1.9.dev17
with the native libraries and model hashes in PROTOCOL.json. The historical
inputs are the opened step 1652 trial packets and answers, the named step 1669
packet receipts and the pinned solver assets. The controller reads only those
named inputs and writes all new work under step 1670 paths. The protocol
captures the packet, shuffle and matched-null seeds and the 840 crop.

The following commands were run in separate invocations from the repository
root. Start with the working directories and monotonic anchor described in
START.json for a new run, and commit PROTOCOL.json before running measure. The
measuring command stops when fewer than two plants can have a defined
qualifying margin. The final command records the separate singleton
calculation after the pre-existing clarification has been committed.

```sh
python -B scripts/ca1670_calibrate.py prepare
python -B scripts/ca1670_calibrate.py measure
python -B scripts/ca1670_calibrate.py calibrate
python -B scripts/ca1670_floor.py
```

RUN receipts give the exact prefix and pool requests and the stream hashes.
RETENTION.json lists SHA-256 and byte counts for every retained ignored file.
The six completed controls use the two archived null seeds of each new
opened calibration plant and that plant's recovered prefix key. They each
either have an empty pool or miss the unchanged absolute shuffle-lift guard.
There is no FREEZE840 or fresh panel to consume from step 1670.
