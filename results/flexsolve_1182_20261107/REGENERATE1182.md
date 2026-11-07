# FLEXSOLVE reproduction

Use the committed `scripts/fs1182_*` files in a fresh checkout. Existing log names deliberately fail rather than overwrite earlier receipts. All temporary, cache and bulk files go under ignored `generated/fs1182/`.

1. `fs1182_stage0.py` pins metadata, checks explicit reservation basenames, reserves public sources and runs resource preflights. If the prior ignored literal tables are missing, `fs1182_regenerate.py` reconstructs their exact pinned bytes from the public 1181 formula definitions into owned storage.
2. Compile with the timed-child call in `fs1182_build.py`. The native library is generic over the binary table packets; no planted names or Eye data are compiled in.
3. `fs1182_controls.py`, `fs1182_hybrid_controls.py` and `fs1182_final_controls.py` reproduce the independent reduced/full-size controls. `fs1182_engine_pilot.py` is the complete final pilot; the earlier two pilot records retain development caps and explicitly withdrawn later calls.
4. `fs1182_continue.py` prepares the pinned public readability inputs, freezes/generates the census, performs conditional decode admission and owner gates, then pushes FREEZE1182 before any authorized Eye access. It ends with independent replay and resource audit. The committed start/deadline fields are historical commitments; a fresh campaign needs its own declared time origin, reservations and output namespace, not a regrade of this run.
5. `fs1182_finalize.py` creates the report and the twelve side-lane pending rows, checks historical and frozen pins, runs the staged artifact budget and whitespace checks, commits only owned files and pushes with rebase retry.

The solver interface uses JSON containing either `name`, `ct`, optional `crib`/complete `key`, `seconds`, `tag`, and optional `first_death`; or a generic `native_spec`. Native specs contain coordinate count M, source count A, emission/next-state tables, charts, reset-separated observations `[glyph, chart_index, crib_or_minus_one]`, optional bitset naming domains and injection switch. SAT includes a complete legal inverse naming and a physically checked source path. UNSAT is exact for the supplied model; CAPPED is never a rejection.

Production settings are two solver workers total, one library thread per worker, 6 GiB per child and own-PID libproc/wait4 supervision. Only `fs1182_*`, this results folder, owned generated storage, `notes/FLEXSOLVE_20261107.md` and `notes/pending/step1182_IDEAS_ROWS.md` are task outputs. Shared ledgers/maps and protected lane paths are not modified.
