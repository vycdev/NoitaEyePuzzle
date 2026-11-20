# SEEDTAIL reproduction

Use macOS and the pinned Python environment. Allocate one worker. Add the clone-local ignore entry `/generated/st1500/` and initialize a new START receipt with a UTC timestamp, `time.clock_gettime(time.CLOCK_UPTIME_RAW)` as `awake_start_seconds`, a 10,800-second cap and the free bytes. The existing receipt is tied to its recorded host clock. Restore the exact allowlisted files in INPUTS.json. The two 1496 truth files are regenerated from the released development seeds and checked against the published answer hashes. The formula builder re-emits archive streams because raw CNFs were not kept.

```sh
~/eyeloop/venv/bin/python -B scripts/st1500_run.py stage0
~/eyeloop/venv/bin/python -B scripts/st1500_run.py stage1
```

Stage 0 publishes the freeze before search. Stage 1 uses the exact listed order and records the SHA-256 and size of each child snapshot, certificate journal and log. Each child takes its own invocation time and one 300-second awake cap. The replay and correctness qualification also run under the one-child watchdog. Archive runtimes depend on lane contention. Bulk artifacts stay under `generated/st1500/`.
