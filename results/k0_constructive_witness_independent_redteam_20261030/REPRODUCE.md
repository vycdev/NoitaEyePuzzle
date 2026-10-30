# Limited exposed-value witness regeneration

Run from the repository root with the two pinned completed measurement files present; no producer code or source factory is imported. The comparison accesses the committed producer JSON only via its pinned git object. This command regenerates only the exposed-value witness and comparison, not the absent nine-body pipeline.

```sh
mkdir -p results/k0_constructive_witness_independent_redteam_20261030/generated/tmp
export TMPDIR="$PWD/results/k0_constructive_witness_independent_redteam_20261030/generated/tmp" TEMP="$PWD/results/k0_constructive_witness_independent_redteam_20261030/generated/tmp" TMP="$PWD/results/k0_constructive_witness_independent_redteam_20261030/generated/tmp"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
/Users/vycdev/eyeloop/venv/bin/python results/k0_constructive_witness_independent_redteam_20261030/rebuild.py
/Users/vycdev/eyeloop/venv/bin/python results/k0_constructive_witness_independent_redteam_20261030/compare.py
```

There is no RNG or seed in the completed reconstruction. The witness JSON contains no timestamps or filesystem paths. Its first serialization and regeneration after deletion both had SHA-256 `4a9ccfa7543f01206faf02e1483ac1c98cf8228d9de6377538741a0e37e4e383`. The production witness was exposed before this seal; rebuilding cannot undo that exposure.
