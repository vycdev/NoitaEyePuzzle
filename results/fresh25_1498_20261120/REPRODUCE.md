# Reproduce FRESH25

Run from this checkout on macOS with the same Python environment as the [step 1493 freeze](../known25_1493_20261120/FREEZE.json). Use the published [packet seal](../known25_1493_20261120/FRESH_PACKETS.json), [source plan](../known25_1493_20261120/FRESH_PLAN.json) and [handoff](../known25_1493_20261120/FRESH_HANDOFF.md). The old run supplies the pinned score tables, root exporter and opened development certificate. The four frozen public source bodies and the evaluator seeds remain in the evaluator area. The grader accesses them after the output seal is pushed.

Use a clean run location with fresh `generated/kn25_1498` and `results/fresh25_1498_20261120` directories. Create `START.json` using the [recorded fields](START.json), a fresh UTC timestamp, `time.clock_gettime(time.CLOCK_UPTIME_RAW)` and `shutil.disk_usage(".").free`. Keep the 12,600-second overall limit, the 1,500-second preflight limit and the 1,800-second grading limit. Ignore the new bulk directory with a local `.gitignore` containing `*`.

```sh
~/eyeloop/venv/bin/python -B scripts/kn25_1498_fresh.py preflight
~/eyeloop/venv/bin/python -B scripts/kn25_1498_fresh.py solve
~/eyeloop/venv/bin/python -B scripts/kn25_1498_fresh.py grade
```

The solve command commits and pushes its receipts to `origin/main`. Reproduce against a separate branch named `main` on a reproduction remote. Run grade only after that push and only with a full panel. The grader fetches and checks the published output files before calling the frozen evaluator. The frozen seed commitment is in the source plan. Pool sizes and first-certificate measurements can vary with machine load. Raw solver snapshots, timings, logs and selected legal keys are indexed by SHA-256 and size in the bulk manifest.
