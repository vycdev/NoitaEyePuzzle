# Step 692 reproduction

From the repository root on the authorized Mac, use the exact 661/644/632
manifest-named inputs in the unsuffixed lane-1 clone, read only. Do not use raw
Eye data. The code uses a single worker and numerical thread. For a fresh replay,
use an empty owned `generated/` directory; never remove or modify the saved source
clone. The frozen random seed is 69220261030. The original hard-cap start is
embedded in the two drivers: on a later run, copy them into a new task directory
and update only their `START` timestamp to the new UTC start, retaining the same
cap, reserve, statistical settings and inputs. The archived commands below are
exactly the production interpreter and thread settings used in this run:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
/Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_start_placement_20261030/stage1.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_start_placement_20261030/target_audit.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_start_placement_20261030/auth_dependencies692.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_start_placement_20261030/setup692.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_start_placement_20261030/endpoint_controls692.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_start_placement_20261030/pipeline_controls692.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_start_placement_20261030/fault_controls692.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_start_placement_20261030/full_fixture692.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_start_placement_20261030/consumer_controls692.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_start_placement_20261030/branches692.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_start_placement_20261030/serialized_faults692.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_start_placement_20261030/pilot692.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_passage_start_placement_20261030/main692.py
```

The final pilot creates `generated/closure/seed_replay_final` with exclusive
creation, and replays 40 full objects through the authenticated shared factory.
The preceding exposed pilots and their repairs are retained in the named receipts;
the final pilot and main followed the completed controls. The separate timing
repeat and presentation checks are `setup_timing692.py` and
`presentation_check692.py`. `deliver692.py` renders the report after the
pre-rerun hashes and timing receipt exist. Exact compact-row and summary pins,
as well as all copied/bulk file sizes and SHA-256 hashes, are in
`GENERATED_MANIFEST.json`. The legacy worker's source-data root is redirected to
the owned authenticated closure; no game, Eye input, or private fixture is used.
