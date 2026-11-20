# Reproduce the 7/18 practice run

Run from the repository root using the Python 3.12 environment recorded in the [1493 freeze](../known25_1493_20261120/FREEZE.json). Use a clean task-local work area and receipt directory in a reproduction checkout. Create a new `START.json` with a UTC start, `time.clock_gettime(time.CLOCK_UPTIME_RAW)` in `awake_clock`, the free disk bytes and `hard_seconds` set to 14,400. The original [start receipt](START.json) records the fields and conservative clock anchor.

Use the pinned step 1493 score tables, root exporter, published input seal and public source bodies. The opened 1498 evaluator receipt supplies the previous panel's public practice seeds. The wrapper regenerates the opened plants and checks their answer digests, then copies solver assets to the step's own ignored directory. Set the temporary and cache paths before importing the frozen modules.

```sh
mkdir -p generated/k718_1520/tmp generated/k718_1520/cache results/known718_1520_20261120
printf '*\n' > generated/k718_1520/.gitignore
export TMPDIR="$PWD/generated/k718_1520/tmp"
export TMP="$TMPDIR" TEMP="$TMPDIR"
export PYTHONPYCACHEPREFIX="$PWD/generated/k718_1520/cache"
~/eyeloop/venv/bin/python -B scripts/k718_1520_run.py preflight
~/eyeloop/venv/bin/python -B scripts/k718_1520_run.py pilot
```

The pilot command publishes both engine snapshots and the C1 decisions before grading. Use a reproduction remote with a branch named `main` when replaying publication. Run `scripts/k718_1520_run.py dev` with the same Python only when the pilot passes. Pool sizes, watchdog endpoints and first-certificate times can vary under different machine loads. [Wrapper](../../scripts/k718_1520_run.py) · [Frozen reference implementation](../../scripts/kn25_1498_fresh.py)

After a development pass, use `scripts/k718_1520_fresh.py prepare`, `seal` and `run` under the same Python and the same awake clock. Put the candidate work metadata under `generated/k718_1520/fresh_candidates.json` in the format of the `books` list in the source reservation. The preparation command commits the source and private seed digests, the seal command commits the packets, and the run command launches the packet-only workspace. Grading begins after the solver and C1 seals are checked on the remote branch. The source reservation records the exact works for this run. [Fresh wrapper](../../scripts/k718_1520_fresh.py) · [Source reservation](SOURCE_RESERVATION.json) · [Input seal](FRESH_PACKETS.json)
