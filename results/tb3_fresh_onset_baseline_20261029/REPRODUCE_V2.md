# Clean regeneration

The frozen jobs and exact pins are in PROTOCOL_V2.json, INPUT_CLOSURE.json and PIPELINE_SEAL_V2.json. This needs the original 121 lane-2 named runtime and nine main-checkout book paths; no other clone is written. The 121 saved replay files are required for pin verification. Source/key streams retain historical salts and use the frozen source_trial/key_trial fields.

The original full clean regeneration is documented in CLEAN_REGENERATION_V2.json. To repeat it later into the same ignored output names, first preserve or remove only these four task-local files: `generated/clean_replay_v2_jobs.json`, `generated/clean_replay_v2_packets.jsonl`, `generated/clean_replay_v2_packets.jsonl.IO.json`, `generated/clean_replay_v2_scores.jsonl`, plus `generated/clean_replay_v2.log`. Then, from the repository root, use Python 3.12, one worker and one-thread numerical pools:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -B -c 'import sys,runpy; sys.path.insert(0,"results/tb3_fresh_onset_baseline_20261029"); import pipeline_234_v2 as p; p.clock=lambda *args: 0; runpy.run_path("results/tb3_fresh_onset_baseline_20261029/regenerate_234_v2.py",run_name="__main__")'
```

The clock override only suppresses the original-run time guard and clock writes for a later reproduction; it does not alter jobs, input pins, code, scores or comparisons. This rewrites CLEAN_REGENERATION_V2.json with the same comparisons. The scientific run's frozen code should not be rerun over its original files. The interrupted first-attempt output and seals are retained separately and must not be regraded or included.
