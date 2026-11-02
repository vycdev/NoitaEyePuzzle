# Reproduction — step909

Work from the repository root in lane1 on macOS Apple Silicon. Python is
`/Users/vycdev/eyeloop/venv/bin/python`; use `-B` and the one-thread environment
set by study909.py. Dependencies: standard library, NumPy, SciPy, clang++.
No install, download, game or Eye input is required. Input SHA256 values and
byte-exact original/copy pairs are in PINS.json. The public book archive is
results/eye_map_source_20261030/generated/books.json, plus the Newton public
text and the allowlisted committed framing protocol. The copied renderer's
book path is intentionally unchanged and absolute to lane1.

Never overwrite historical results to reproduce. Make an ignored mirror:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B - <<'PY'
from pathlib import Path
import datetime,json,shutil
p=Path('results/opening_depth_map2_20261102')
q=p/'generated/reproduction'
q.mkdir(exist_ok=False)
for x in p.iterdir():
    if x.suffix in ['.py','.cpp','.md'] or x.name=='POWER909.json':
        shutil.copyfile(x,q/x.name)
start=json.loads((p/'START.json').read_text())
start['start_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
(q/'START.json').write_text(json.dumps(start))
PY
```

Use the mirror as the script prefix in the following ordered commands. All
stages run serially. Its copied START.json changes only the elapsed-time
origin, never a seed or source input. Do not re-append or redesign the frozen
protocol: the existing POWER909.json fixes pilot512 and the exact arithmetic.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/opening_depth_map2_20261102/generated/reproduction/study909.py diagnosis
/Users/vycdev/eyeloop/venv/bin/python -B results/opening_depth_map2_20261102/generated/reproduction/study909.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/opening_depth_map2_20261102/generated/reproduction/study909.py factorial
env TMPDIR="$PWD/results/opening_depth_map2_20261102/generated/reproduction/generated" clang++ -O3 -std=c++17 results/opening_depth_map2_20261102/generated/reproduction/topology909.cpp -o results/opening_depth_map2_20261102/generated/reproduction/generated/topology909
env TMPDIR="$PWD/results/opening_depth_map2_20261102/generated/reproduction/generated" clang++ -O3 -std=c++17 -dynamiclib results/opening_depth_map2_20261102/generated/reproduction/topology909.cpp -o results/opening_depth_map2_20261102/generated/reproduction/generated/topology909.dylib
/Users/vycdev/eyeloop/venv/bin/python -B results/opening_depth_map2_20261102/generated/reproduction/study909.py validate_kernel
/Users/vycdev/eyeloop/venv/bin/python -B results/opening_depth_map2_20261102/generated/reproduction/validate_dp909.py
/Users/vycdev/eyeloop/venv/bin/python -B results/opening_depth_map2_20261102/generated/reproduction/study909.py component_census
/Users/vycdev/eyeloop/venv/bin/python -B results/opening_depth_map2_20261102/generated/reproduction/study909.py components
env TMPDIR="$PWD/results/opening_depth_map2_20261102/generated/reproduction/generated" clang++ -O3 -std=c++17 -dynamiclib results/opening_depth_map2_20261102/generated/reproduction/recount893.cpp -o results/opening_depth_map2_20261102/generated/reproduction/generated/recount893.dylib
/Users/vycdev/eyeloop/venv/bin/python -B results/opening_depth_map2_20261102/generated/reproduction/validate909.py
/Users/vycdev/eyeloop/venv/bin/python -B results/opening_depth_map2_20261102/generated/reproduction/audit909.py
```

Expected scientific outputs: diagnosis SEED_CHANCE; reference C1=186/1024,
G3L=166/1024; pilot controls pass; main factorial counts C1=39,44,174,167 and
G3L=34,32,184,171 in GEN/GEN,GEN/EYE,EYE/GEN,EYE/EYE order; both
TOPOLOGY_CARRIES; component mains C1=48,63,107 and G3L=40,48,102 in
ROOT_SIZES,ROOT_PARTITION,FULL_TOPOLOGY order. All14336 main nulls score0.
Prices including log2(3):5.065925,11.450937,30.944613 bits. Final MAP_PRICED.
Recount:34304 integrity rows,1072 independent counters,408 passing component
main rows,3840 latent trees,14 hand controls,4 injected faults caught.

The exact full sampler enumerates9! orders on every invocation and reports
probability1.45165890594124e-9, with the deterministic arithmetic enclosure.
Census seed, conditional stream seeds, uniforms/parent histories, source seeds
and all text/null rows are saved in generated/. The manifest hashes the bulk.
Timings, local receipt paths and binary hashes can vary with the compiler;
scientific counts, trees and labels are deterministic on this environment.

Do not run finalize909.py as part of a read-only replay: it performs authorized
lane1 ledger/report housekeeping. Its original use produced the report and
first-failure strata, folded pending rows, and generated compact manifests.
The original closeout additionally runs the artifact budget check on staged
changes, scripts/build_research_map.py and tests/test_research_map.cjs.
