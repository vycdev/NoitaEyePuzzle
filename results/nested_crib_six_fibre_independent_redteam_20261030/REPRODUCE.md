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

## Re-sealed v5 reconstruction

The completed v5 procedure and all dependencies are pinned by FREEZE_V5.json, a copy of the active FREEZE_V2.json that the frozen program reads. The v2–v4 freeze records were overwritten by reuse of that filename. It preserves the original source selection and limits, but the original control, pilot and hard-clock timestamps are historical. To regenerate the six physical/CNF sets and their disk reports in a new empty owned directory without pretending to re-run a blind protocol, run:

```sh
mkdir -p results/nested_crib_six_fibre_independent_redteam_20261030/generated/v5_reconstruct
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python - <<'PY'
import sys
from pathlib import Path
h=Path('results/nested_crib_six_fibre_independent_redteam_20261030').resolve()
sys.path.insert(0,str(h))
import census_v5 as v
out=h/'generated/v5_reconstruct'
assert not any(out.iterdir())
v.checkfreeze()
for seed,mode in v.c.IDS:
    v.do_fibre(seed,mode,out)
PY
```

Compare each output's `payload.result.rows` physical and SAT sets, and `payload.assessment` report, to the v5 first-run files. Whole-worker times vary. The stored v5 rebuild did this comparison for every level; the 391 source inputs and corresponding environment must remain available.
