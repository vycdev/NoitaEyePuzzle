From repository root, with the two exact lane2/lane4 source files and manifests and step164 compact fork table present, use one worker and numerical pools 1:

```
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
/Users/vycdev/eyeloop/venv/bin/python results/tc_support_path_census_20261029/step183.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/tc_support_path_census_20261029/step183.py full
/Users/vycdev/eyeloop/venv/bin/python results/tc_support_path_census_20261029/step183_verify.py
/Users/vycdev/eyeloop/venv/bin/python results/tc_support_path_census_20261029/step183_summary.py
```

Clock and pilot timing vary. The scientific output hash manifest excludes clock and pilot timing. The generated files hold only synthetic aggregate, packet and conditional-law results, not plaintext or decks. Authentication reads only the exact named files. Prior fork table is read for matching, not Eye data.
