# Step 369 regeneration manifest

All paths below are relative to the repository root. Python 3.12; serial execution, set `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1`. Directory arguments must be empty. The frozen source and protocol hashes are in FREEZE.json. Main was sealed before comparison with the 198 claims. Raw `getrandbits` traces include internal rejection draws; action site repeat rejections are recorded separately.

| Generated file | Bytes | SHA-256 |
|---|---:|---|
| pilot1/pilot.json and pilot2/pilot.json | 29,526 each | 6944f586f1f9993d3758fb1557e8fe813dc9bd0fa6de1f28c818ae59224d406f |
| main/main.json and regeneration/main.json | 1,123,431 each | 7cb976d795402ec0607cfbeaef64f0b1a30eafd718637217d5b0a9002f4160b5 |
| report/controls.json | 604 | a54c0a00519ae7fb6b0a743396dfe8df7cf020e4ea8e3236250f29840872b1b4 |
| report/draws.json | 9,248 | 8ee30f8eeb62402af876cf3ede4a1f075e15f3941c3217462dfdf1f910607de8 |
| report/prefix_curves.csv | 154,001 | 6042f9d5eeb74c1b562cad2a826fd52d31abcec106b9d41dea4dedc8c695600a |
| report/report.md | 5,252 | 7cc5388aa937b55e820b7228503d08110f585a27daa572a12fd25bac920be657 |
| report/summary.json | 717 | 547943ebf24f8081ef5200ce15ebfb8b54414536cdd0205718ccc80b2e4fed7f |

All generated paths above are under `results/isomorph_survival_lf3_tb3_finite_redteam_20261030/generated/`. The generated report products and their regeneration counterparts match byte-for-byte. Compact copies are committed, except the report is the named note.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python results/isomorph_survival_lf3_tb3_finite_redteam_20261030/oracle.py pilot results/isomorph_survival_lf3_tb3_finite_redteam_20261030/generated/new_pilot
/Users/vycdev/eyeloop/venv/bin/python results/isomorph_survival_lf3_tb3_finite_redteam_20261030/oracle.py main results/isomorph_survival_lf3_tb3_finite_redteam_20261030/generated/new_main
/Users/vycdev/eyeloop/venv/bin/python results/isomorph_survival_lf3_tb3_finite_redteam_20261030/report.py results/isomorph_survival_lf3_tb3_finite_redteam_20261030/generated/new_main/main.json results/isomorph_survival_lf3_tb3_finite_redteam_20261030/generated/new_report
```

Report controls are rebuilt from their seed. Report outputs are deterministic and contain no runtime-dependent timestamps.
