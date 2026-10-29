# Reproduction

Run from `/Users/vycdev/code/NoitaEyePuzzle` with Python 3.12 and Node. The only Python dependencies here are the standard library. Use the existing pinned nine public books; their exact paths, sizes and SHA-256 values are in PROTOCOL.json. No package install or download is required. All temporary files, logs, packet arrays and caches are under this run's ignored `generated/` directory. No earlier result directory is written.

The original launch sequence (each command awaited before the next) is:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/s2_full_rejection_20261029.py freeze
/Users/vycdev/eyeloop/venv/bin/python -B scripts/s2_full_rejection_20261029.py oracles
/Users/vycdev/eyeloop/venv/bin/python -B scripts/s2_full_rejection_20261029.py gate
/Users/vycdev/eyeloop/venv/bin/python -B scripts/s2_full_rejection_20261029.py references
/Users/vycdev/eyeloop/venv/bin/python -B scripts/s2_full_rejection_20261029.py eye
/Users/vycdev/eyeloop/venv/bin/python -B scripts/s2_full_rejection_20261029.py validate
/Users/vycdev/eyeloop/venv/bin/python -B scripts/s2_full_rejection_20261029.py replay
/Users/vycdev/eyeloop/venv/bin/python -B scripts/s2_full_rejection_20261029.py manifest
```

`freeze` and Node outputs refuse to overwrite their sealed outputs. The dated controller charges the original start and is not a command to restart the campaign after expiry. Do not remove historical files to rerun it. The namespace, exact balanced trial allocator, job arrays and key trials are frozen in PROTOCOL.json. Full references use the first64 gate packets plus the remaining336; replays do not add reference cases. Tracker and descriptive packets share source trials with the corresponding full packets.

For a standalone synthetic byte replay, use an unused destination under this run's generated directory, with a future UTC deadline as the last argument. Example (the original replay used the same single-thread flags):

```sh
UV_THREADPOOL_SIZE=1 TMPDIR="$PWD/results/s2_full_rejection_20261029/generated/tmp" XDG_CACHE_HOME="$PWD/results/s2_full_rejection_20261029/generated/cache" node --single-threaded --no-concurrent-recompilation --no-concurrent-marking --no-concurrent-sweeping --v8-pool-size=1 scripts/s2_full_rejection_20261029.cjs batch results/s2_full_rejection_20261029/generated/reference_full_first64_A_jobs.json results/s2_full_rejection_20261029/generated/standalone_full_A.jsonl 9999999999
```

Replace the job path with `reference_full_rest336_A_jobs.json` or `reference_T_v2_E_jobs.json` for the other recorded byte replays. Compare file byte sizes and SHA-256 values with SEED_REPLAY.json and GENERATED_MANIFEST.json. These standalone commands are synthetic only. Eye validation reuses the already saved ignored bodies; it does not authorize another raw Eye access.

The original process budget is one Python controller plus one single-thread Node worker. No subprocess is detached. Numerical thread pools and the UV pool are limited to one by the controller, and each Node child is awaited. The independent counting expression is Python `independent`, imported unchanged from step88, separate from the JavaScript statistic implementation.
