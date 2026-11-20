# Reproduce step 1514

Use an Apple Silicon Mac, the Python 3.12 environment at
`~/eyeloop/venv`, and the package versions in the step 1497 freeze.
The exact 1503 freeze, 1511 seals, 1501 pools and synthetic packet
paths are pinned in [STAGE0.json](STAGE0.json). The 1501 pools live in
the read-only lane 2 clone. The 1511 input receipt points to the
exact synthetic evaluator records for the two-fifths plants. The
code opens those records after fixing and hashing the original pin
sets, except for the two separate supplied-key control records from
the earlier pilot.

Use a separate checkout and publication target containing the pinned
history. Initialize this step's `START.json` and ignored work folder
with the recorded schema, a new UTC timestamp, a matching
`time.clock_gettime(time.CLOCK_UPTIME_RAW)` sample, a fresh disk
measurement, and a 12,600-second limit. The parent reserves time for
publication and reaps every solver child. Its timed RSS and disk
receipts are sealed alongside the output hashes.

```sh
~/eyeloop/venv/bin/python -B scripts/ps3025_run.py correctness
~/eyeloop/venv/bin/python -B scripts/ps3025_run.py pilot
```

Run `~/eyeloop/venv/bin/python -B scripts/ps3025_run.py dev` only when
the pilot passes. The C1 union uses the 1511 arm order, the admitted
1501 lazy and eager streams in that order, then the pinned stream.
The frozen fallback compares the original H59 and H14 top 20.
Whole-pool unanimity covers both archives and keeps each message's
last six letters free. No-pin views follow the frozen skip rule.
The truth-removed evaluator drops all texts within 20 letters before
pinning. Search workers receive the packet, root and pins. Grades
are computed after publishing the pools and picks. Timing and machine
load can change which certificates arrive within budget.

The development pass opened the fresh seal stage. Step 1514 committed the
source and seed commitments first, then sealed five packets under opaque
labels. The four published packet hashes and the shuffle hash can be
checked without the evaluator seed file. To run that existing seal in a
new authorized session, use this command from the lane 1 checkout. It
uses a fresh 3.5-hour clock and leaves the evaluator vault closed until
the hybrid pools, pinned pools, and picks have reached origin.

```sh
~/eyeloop/venv/bin/python -B scripts/ps3025_fresh.py handoff
```

The source names, edition and normalized body hashes, and audit inputs
are in [SOURCE_RESERVATION.json](SOURCE_RESERVATION.json). The raw and
normalized public text files and the mode-000 evaluator seed vault are
held locally under `generated/ps3025_1514/`. The handoff needs this
checkout's vault. The resource audit is reproducible with
`~/eyeloop/venv/bin/python -B scripts/ps3025_audit.py`.
