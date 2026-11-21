# TIEREAD360 reproduction

Run from lane 1 with the opened practice answers under `generated/ct1544/answers/` and the step 1521 binaries and tables under `generated/pr1521/`. Their exact paths, sizes and SHA-256 digests are in [PINS.json](PINS.json) and [PACKETS.json](PACKETS.json). The copy geometry is the committed step 1549 core map. Solver children receive a single guessed reader layout, the public practice packet and root domains. They receive no planted answer file. The FI1 pilot is explicitly supplied its planted reader layout.

The seeds in [DRAW.json](DRAW.json) were recorded before drawing layouts. Step 1544 supplies the 360-letter framing, and the same allocation function sets the 400-letter framing. The refuter uses the nominal cribs. Only the tied E+P arm adds the 1544 equality clauses. The 1413-style EN0 shuffle preserves the full copy windows and the known positions after full-map closure, and preserves the multiset of the shuffled cards separately in each message.

For a new run, use a checkout with an empty ignored `generated/tr1552/` containing a local `.gitignore` with `*`, and an output directory containing only the committed draw and reproduction instructions. Initialize `START.json` there with a UTC timestamp, `awake_start = time.clock_gettime(time.CLOCK_UPTIME_RAW)`, and `deadline_awake = awake_start + 12600`. Then run:

```sh
~/eyeloop/venv/bin/python -B scripts/tr1552_run.py
~/eyeloop/venv/bin/python -B scripts/tr1552_close.py
```

The watchdog supervises at most two single-threaded puzzle children, enforces 4 GiB per child and checks for at least 6 GiB of free disk at launch. The 600-second pilot, 1,200-second plant cells and 900-second shuffle use the same CaDiCaL seed 1409 and at most 400 texts per layout. A time cap can change the set of retained certificates with host load. The run's compact file inventory is in [RETENTION.json](RETENTION.json).
