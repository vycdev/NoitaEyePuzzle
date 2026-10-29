# Reproduction commands

Run from the lane-8 repository root with Python at `/Users/vycdev/eyeloop/venv/bin/python`, Node, the three authenticated lane-11 main streams and frozen manifests, and the nine pinned lane-1 public books and source dependencies. Only the explicitly named task paths are read. The saved 236 driver is not invoked; the guarded `source_provider.cjs` below is the pure shared 121 constructor, used only for the post-seal two-group check.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python results/joint_corner_saved_independent_census_20261029/authenticate.py
/Users/vycdev/eyeloop/venv/bin/python -m unittest discover -s results/joint_corner_saved_independent_census_20261029 -p 'test_*.py'
node results/joint_corner_saved_independent_census_20261029/test_detector.cjs
/Users/vycdev/eyeloop/venv/bin/python results/joint_corner_saved_independent_census_20261029/physical_detector_fixture.py
/Users/vycdev/eyeloop/venv/bin/python results/joint_corner_saved_independent_census_20261029/mutation_controls.py
/Users/vycdev/eyeloop/venv/bin/python results/joint_corner_saved_independent_census_20261029/source_replay.py
/Users/vycdev/eyeloop/venv/bin/python results/joint_corner_saved_independent_census_20261029/pipeline.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/joint_corner_saved_independent_census_20261029/pipeline.py main
/Users/vycdev/eyeloop/venv/bin/python results/joint_corner_saved_independent_census_20261029/graph_audit.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/joint_corner_saved_independent_census_20261029/graph_audit.py main
/Users/vycdev/eyeloop/venv/bin/python results/joint_corner_saved_independent_census_20261029/rebuild_check.py
/Users/vycdev/eyeloop/venv/bin/python results/joint_corner_saved_independent_census_20261029/compare_historical.py
/Users/vycdev/eyeloop/venv/bin/python results/joint_corner_saved_independent_census_20261029/postseal_audit.py
/Users/vycdev/eyeloop/venv/bin/python results/joint_corner_saved_independent_census_20261029/report_tables.py
```

The fixed pilot IDs are `[236100006,236100000]`; the full graph/detector audit IDs are `[236100006,236100007,236100008,236100015,236100000,236100001,236100002,236100003]`, in `generated/pilot_ids.json` and `generated/main_ids.json`. If these generated ID files are missing, recreate them by selecting the lowest one or four IDs per language from `generated/SELECTION.json`. The detector writer requires a nonexistent output path; remove only its own generated receipt before rerunning each command:

```sh
rm -f results/joint_corner_saved_independent_census_20261029/generated/pilot_detector.json results/joint_corner_saved_independent_census_20261029/generated/main_detector.json
node results/joint_corner_saved_independent_census_20261029/detector_audit.cjs /Users/vycdev/code/NoitaEyePuzzle-lane11/results/joint_corner_fresh_redteam_20261029/generated/main_packets.jsonl /Users/vycdev/code/NoitaEyePuzzle-lane11/results/joint_corner_fresh_redteam_20261029/generated/main_detect.jsonl results/joint_corner_saved_independent_census_20261029/generated/pilot_ids.json results/joint_corner_saved_independent_census_20261029/generated/pilot_detector.json
node results/joint_corner_saved_independent_census_20261029/detector_audit.cjs /Users/vycdev/code/NoitaEyePuzzle-lane11/results/joint_corner_fresh_redteam_20261029/generated/main_packets.jsonl /Users/vycdev/code/NoitaEyePuzzle-lane11/results/joint_corner_fresh_redteam_20261029/generated/main_detect.jsonl results/joint_corner_saved_independent_census_20261029/generated/main_ids.json results/joint_corner_saved_independent_census_20261029/generated/main_detector.json
```

For the post-seal shared 121 replay, authenticate and enforce the pinned lazy closure before invoking the provider:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/joint_corner_saved_independent_census_20261029/auth_source_dependencies.py
NODE_OPTIONS="--require $(pwd)/results/joint_corner_saved_independent_census_20261029/source_guard.cjs" node /Users/vycdev/code/NoitaEyePuzzle-lane11/results/joint_corner_fresh_redteam_20261029/source_provider.cjs 236100006 236100000 > results/joint_corner_saved_independent_census_20261029/generated/provider_replay.jsonl
/Users/vycdev/eyeloop/venv/bin/python results/joint_corner_saved_independent_census_20261029/provider_check.py
```

Compare the two resulting complete records with their matching IDs from the named `main_base.jsonl`. The recorded `provider_replay_check.json` contains that comparison. The scripts use the original absolute deadline as a safety stop; for a later replay, use a clean checkout and explicitly adapt the deadline while preserving this historical freeze and seal. Timing-bearing audit receipts will vary; their recorded hashes pin this execution. Do not overwrite the committed freeze or seal to represent a replay as the original run.
