# Reproduction

Requires the seven original files at the absolute pinned paths in AUTHENTICATION.json and the source INPUTS and SPLITS receipts. No Eye inputs are used. On a clean task-local generated directory, from the repository root:

```sh
mkdir -p results/directional_score_capability_redteam_20261029/generated
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_capability_redteam_20261029/redteam.py
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_capability_redteam_20261029/authenticate.py > results/directional_score_capability_redteam_20261029/generated/auth_stdout.json
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_capability_redteam_20261029/recount.py
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_capability_redteam_20261029/physical.py
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_capability_redteam_20261029/prepare_actual.py
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_capability_redteam_20261029/reader_rehearsal.py
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_capability_redteam_20261029/census_rehearsal.py
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_capability_redteam_20261029/selected_metadata.py
/Users/vycdev/eyeloop/venv/bin/python results/directional_score_capability_redteam_20261029/identity_ambiguity.py
```

Tracked timing and UTC fields vary on regeneration; generated fixtures are content-pinned in GENERATED_MANIFEST.json. The reader deliberately creates malformed fixtures to exercise failure paths. The writer rehearsal uses training rows only and its calibration fixture is not the original calibration split.
