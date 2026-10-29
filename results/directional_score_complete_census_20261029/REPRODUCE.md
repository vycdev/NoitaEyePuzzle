# Regeneration

Requires the seven exact absolute source files and dependency paths in INPUT_CLOSURE.json, plus the lane-13 source receipts and PILOT.json. The identity-only extractor opens only the selected object before the seal; the comparison reads historical numerical artifacts only after seal. These are exposed synthetic saved data. Run from repository root with one numerical worker:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
rm -rf results/directional_score_complete_census_20261029/generated
mkdir -p results/directional_score_complete_census_20261029/generated
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_complete_census_20261029/pin.py
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_complete_census_20261029/identity_check.py
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_complete_census_20261029/authenticate.py
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_complete_census_20261029/recount.py
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_complete_census_20261029/physical.py
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_complete_census_20261029/redteam.py
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_complete_census_20261029/reader_rehearsal.py
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_complete_census_20261029/census_rehearsal.py
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_complete_census_20261029/pipeline.py pilot results/directional_score_complete_census_20261029/generated/pilot
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_complete_census_20261029/barrier.py
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_complete_census_20261029/pipeline.py census results/directional_score_complete_census_20261029/generated/run1
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_complete_census_20261029/seal.py
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_complete_census_20261029/pipeline.py census results/directional_score_complete_census_20261029/generated/run2
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_complete_census_20261029/compare.py
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_complete_census_20261029/supplement.py
```

Timestamp and elapsed-time receipts vary. Scientific census output is deterministic in this environment; see GENERATED_MANIFEST.json for bulk hashes and sizes. The original seal excluded the later calibration supplement, as disclosed in the note.
