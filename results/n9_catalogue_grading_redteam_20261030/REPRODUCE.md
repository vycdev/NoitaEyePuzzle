Run from repository root with the archived lane 2 inputs present:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/n9_catalogue_grading_redteam_20261030/reconstruct.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/n9_catalogue_grading_redteam_20261030/archive_compare.py
```

This rebuilds only saved-score grading, witness replay and archival map comparisons, not an independent catalogue census.

For the independent pilot and controls, with the original lane 2 archive present, work in a disposable copy to preserve these sealed outputs:

```sh
clang++ -O3 -std=c++17 results/n9_catalogue_grading_redteam_20261030/enumerator721.cpp -o results/n9_catalogue_grading_redteam_20261030/generated/enumerator721
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/n9_catalogue_grading_redteam_20261030/controls721.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/n9_catalogue_grading_redteam_20261030/consumer721.py
```

Run the following sequentially; the last packet took 1,074 seconds in this run:

```sh
results/n9_catalogue_grading_redteam_20261030/generated/enumerator721 /Users/vycdev/code/NoitaEyePuzzle-lane2/results/language_prior_n9_calibration_20261030/generated/solver/oracle518900000_N9.native results/n9_catalogue_grading_redteam_20261030/generated/own_oracle518900000_N9.tsv 2> results/n9_catalogue_grading_redteam_20261030/generated/own_oracle518900000_N9.stats.json
results/n9_catalogue_grading_redteam_20261030/generated/enumerator721 /Users/vycdev/code/NoitaEyePuzzle-lane2/results/language_prior_n9_calibration_20261030/generated/solver/oracle518900001_N9.native results/n9_catalogue_grading_redteam_20261030/generated/own_oracle518900001_N9.tsv 2> results/n9_catalogue_grading_redteam_20261030/generated/own_oracle518900001_N9.stats.json
results/n9_catalogue_grading_redteam_20261030/generated/enumerator721 /Users/vycdev/code/NoitaEyePuzzle-lane2/results/language_prior_n9_calibration_20261030/generated/solver/547100005_L13.native results/n9_catalogue_grading_redteam_20261030/generated/own_547100005_L13.tsv 2> results/n9_catalogue_grading_redteam_20261030/generated/own_547100005_L13.stats.json
```

Once all three complete, run:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/n9_catalogue_grading_redteam_20261030/compare721.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/n9_catalogue_grading_redteam_20261030/serialized_consumer721.py
```

The release test forbade the 15 remaining main runs in this task. Do not treat this reproduction as a fresh blind test; the historical outputs were already exposed.
