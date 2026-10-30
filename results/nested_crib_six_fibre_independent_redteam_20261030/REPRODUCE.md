# Reconstruction

The exact saved inputs are the six paths authenticated in INPUT_AUTH.json. They require the separately stored step391 generated files at the absolute source path in census.py and the owner venv with python-sat; the manifest is checked against the tracked step391 manifest. All generated results are ignored and their hashes and sizes are recorded in GENERATED_MANIFEST.json. The frozen script has the original absolute UTC limit and is not suitable for rerunning the original pilot protocol later without a separately disclosed new freeze.

To reconstruct the six physical/CNF class sets from the saved inputs into a new empty owned directory, from the repository root run:

```sh
mkdir -p results/nested_crib_six_fibre_independent_redteam_20261030/generated/reconstruct
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python - <<'PY'
import sys
from pathlib import Path
h=Path('results/nested_crib_six_fibre_independent_redteam_20261030').resolve()
sys.path.insert(0,str(h))
import census
out=h/'generated/reconstruct'
assert not any(out.iterdir())
census.auth()
for seed,mode in census.IDS:
    p=census.load(seed,mode)
    census.runone(p,out/f'{seed}_{mode}.json')
    census.report(p,out/f'{seed}_{mode}.json')
PY
```

The first and second full run files include solver timing, which varies; compare their `sets` objects and regenerated report rows, not byte hashes. This reconstruction does not remedy the failed pre-pilot control gate. The post-seal historical audit compared exactly the six sealed producer sets; no sampler was run.
