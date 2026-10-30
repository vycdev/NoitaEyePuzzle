# Reproduction

The saved step 616 `main.jobs.json` and `main.jsonl` must be present at the lane 10 paths hard-coded in `census643.py`, and the step 616 pinned public source/dependency closure must be present in this repository. The tracked step 616 manifest authenticates these files; the metadata audit separately compares the lane 10 metadata to the tracked lane 12 copies. No Eye input is used. The copied generator files are byte-identical to step 616; the shared canonical detector is pinned. Graph construction and both reducers are local to this task.

The original run used the command below with start 1793354695. To replay, first move the task-owned `generated/` directory aside within the repository, create the empty temporary directories, and set a fresh start timestamp. This replays controls before pilot, then real seed generation, census, reference placement and independent rebuild; generated timestamps and timings will differ. Preserve the original receipts before replay if needed.

```sh
mkdir -p results/dice24_repeat_map_size_census_20261030/generated/tmp results/dice24_repeat_map_size_census_20261030/generated/cache
CENSUS643_START=$(date -u +%s) /Users/vycdev/eyeloop/venv/bin/python -B results/dice24_repeat_map_size_census_20261030/census643.py
```

The script itself fixes all numerical thread environment variables to one, uses single-threaded Node subprocesses, and stores temporary files and bulk artifacts under its owned `generated/` directory. Bootstrap seed 6432026 uses 2,000 whole-block draws stratified by language and book. The graph definition and the published reference are fixed in the script; inputs and outputs are recorded in the corresponding receipts.
