# Reproduce READSAT

Run from the repository root with the venv at `/Users/vycdev/eyeloop/venv/bin/python` and the source lane clones at their original sibling paths. The [pin receipt](STAGE0.json) identifies the exact engine files, scoring assets, opened packets, opened answers, and regenerated random-layout packets. Use the same package versions listed in [the protocol](PROTOCOL.json). The prechecks compare the pinned assets and source hashes, rebuild the random layouts from the public synthetic generator, and replay the earlier legal English certificate.

Use a clean reproduction work area and set the start time in `rs1455_common.py` to the run's UTC start. For an archival rerun keep the original frozen scripts and result directory intact and use an isolated copy. With the historical input pins present, the commands are:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/rs1455_pins.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/rs1455_checks.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/rs1455_run.py freeze
```

Publish the exact protocol, scripts and checks before running the pilot. The [plan](PLAN.md) defines the pilot and panel limits. The runner verifies that the pilot freeze is present on origin.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/rs1455_run.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B scripts/rs1455_run.py panel
```

Raw solver results, trace snapshots, full certificates and child logs are stored in `generated/rs1455/runs`. The compact result receipts include their paths and hashes. Available execution time and host load can change the conflicts reached at a timed cutoff.
