# Reproduction

Run from the repository root with Python 3.12 and the installed NumPy/SciPy environment. Set `PYTHONDONTWRITEBYTECODE=1`, `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1` and `MKL_NUM_THREADS=1`; put temporary/cache paths under this task's ignored `generated/` directory. `auth719.py` reads the original 661 archive in lane 1 and writes only its own task receipt. Its elapsed time and UTC field vary between runs.

```
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_s2_association_v2_20261030/auth719.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_s2_association_v2_20261030/fixture719.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_s2_association_v2_20261030/control_bootstrap719.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_s2_association_v2_20261030/control_rebuild719.py
/Users/vycdev/eyeloop/venv/bin/python results/repeat_map_s2_association_v2_20261030/audit_fixture719.py
```

The last command intentionally exits 1: 100 composition rows violate corner coherence after the recorded repair. The first full-size bootstrap was interrupted after discovery of the first fixture-coherence bug and left no result; the complete corrected rehearsal took 247.65 seconds and the separate interval rebuild 362.59 seconds. A preliminary independent rebuild attempt was interrupted solely to replace a slow Python array sum with an equivalent NumPy reduction, before producing a result. These artifacts are control work only; no pilot or natural recount is authorized by their partial passes.
