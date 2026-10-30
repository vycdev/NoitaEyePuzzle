# Reproduction

The exact 616 lane 10 main job and packet paths, their committed manifest and the original pinned public dependency closure must be available, as specified in `census655.py`. The task-owned worker and dependency files match the committed 616 task copies; the pipeline reads public inputs at their original repository paths and copies them under this task's ignored generated directory. No Eye input is used. The command below repeats authentication, fixture controls, pilot, synthetic census, placement, independent rebuild and eight-block seed regeneration. Preserve the existing generated directory and receipts first: a fresh empty task-owned generated directory is required, and timing and clock entries will differ. The original outputs, failed pilot attempts and exposed preliminary outputs are listed by SHA-256 and size in GENERATED_MANIFEST.json.

```sh
mkdir -p results/dice24_first_event_h_census_20261030/generated/tmp results/dice24_first_event_h_census_20261030/generated/cache
CENSUS655_START=$(date -u +%s) /Users/vycdev/eyeloop/venv/bin/python -B results/dice24_first_event_h_census_20261030/census655.py
```

The Python script sets numerical pools to one thread, runs Node with one worker, keeps temporary files local, and uses bootstrap seed 6552026. Bootstrap intervals are conditional on defined replicates and the repeated-book design. The original UTC start was 1793355646.
