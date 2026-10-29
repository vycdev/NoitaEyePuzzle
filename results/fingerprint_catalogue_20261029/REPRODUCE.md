# Reproduction

Use Python3.12 from `/Users/vycdev/eyeloop/venv/bin/python` and Node. No new package is required. All commands run inside the isolated checkout. The nine exact source paths and hashes are in PROTOCOL.json; set `NOITA_DATA_ROOT` to their repository root if it differs. Keep temporary/cache files under this result's ignored generated directory.

The committed protocol and freeze are immutable. For a genuinely new run, use a new isolated checkout/output location and start/seed commitments, before any plants; do not overwrite these receipts or call a replay fresh evidence. The scripts preserve historical source bytes. The initial freeze was:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fingerprint_catalogue_20261029.py freeze
```

An initial detector-only capacity projection rejected8192/cell. The prospective 1024/cell freeze and a static F8 correction both preceded all catalogue plants; PRE_PLANT_CORRECTION.json records the retained earlier task-only files. The final frozen pilot command is:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fingerprint_catalogue_20261029.py pilot
```

It creates96 plants per cell:32reference,32calibration,32held-out. At most two Node workers run concurrently; a single asynchronous Python controller waits without executor threads. Every child's stage timeout is bounded by the common2400-second pilot deadline. V8 concurrent tasks/GC are disabled; numerical thread limits and UVpool are1. `nice` is attempted only for our children; the sandbox may reject the request, and the already-authorized background environment is then inherited. No system settings are changed.

Independent physical replay of completed public synthetic audit packets:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/verify_fingerprint_catalogue_20261029.py
```

Only if the pilot stops, the following regenerates the **identical two already-attempted trial0 packets**, extracts fast frozen endpoints, and omits the expensive groupoid. This is a runtime diagnosis, not new power data:

```sh
node --single-threaded --v8-pool-size=1 scripts/fingerprint_catalogue_diagnostic_20261029.cjs
```

Full catalogue, null, validation and Eye lookup require a passing pilot. Missing values remain JSON null, with no survivor count, ranking or bits claim. Task-only generated file hashes/sizes are committed by GENERATED_MANIFEST.json. Research-map and staged-artifact checks are in CHECKS.json.

Encoder-only and independent numerical/conjugacy controls after the pilot stops:

```sh
node --single-threaded --v8-pool-size=1 scripts/fingerprint_catalogue_encoder_controls_20261029.cjs
/Users/vycdev/eyeloop/venv/bin/python -B scripts/verify_fingerprint_catalogue_20261029.py --final
/Users/vycdev/eyeloop/venv/bin/python -B scripts/verify_fingerprint_catalogue_20261029.py --contexts
/Users/vycdev/eyeloop/venv/bin/python -B scripts/verify_fingerprint_catalogue_scores_20261029.py
node --single-threaded --v8-pool-size=1 scripts/verify_fingerprint_catalogue_labels_20261029.cjs
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fingerprint_catalogue_closeout_20261029.py closeout
/Users/vycdev/eyeloop/venv/bin/python -B scripts/fingerprint_catalogue_closeout_20261029.py manifest
```

For exact packet replay in a fresh clone with an empty ignored generated directory, keep the committed protocol/code pins unchanged and run `node --single-threaded --v8-pool-size=1 scripts/fingerprint_catalogue_20261029.cjs CELL_ID pilot 96`, with CELL_ID from the protocol. Apply the original common2400-second watchdog to the whole eight-cell batch. This replays the same seed/window/key draws; it is not fresh evidence. The dated Python clock deliberately refuses an out-of-budget continuation. Never overwrite the original compact receipts.
