# Step507 exact reproduction

Run from the repository root. Use `/Users/vycdev/eyeloop/venv/bin/python`, clang++, one worker and numerical threads1. All mutable/generated paths belong to `results/n11_tiny_catalogues_completed_independent_20261030/generated/`. Model and likelihood pins are in INPUT_CLOSURE.json and packets507.py. The only external historical source roots are the completed paths named below; no campaign/common/history module executes. No private, Eye or historical evaluator-answer input is needed.

For a new machine/check-out, first populate the owned pinned source copies (if the original relative paths are absent in this checkout, use the exact completed lane1 paths recorded in INPUT_CLOSURE.json). Do not overwrite existing sealed receipts when inspecting this run; use an isolated checkout for end-to-end reproduction.

```sh
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1
mkdir -p results/n11_tiny_catalogues_completed_independent_20261030/generated/deps
cp results/differential_crib_solver_20261029/model.py results/n11_tiny_catalogues_completed_independent_20261030/generated/deps/model.py
cp results/full_partition_scaling_20261029/source_probability.py results/n11_tiny_catalogues_completed_independent_20261030/generated/deps/source_probability.py
cp results/full_partition_scaling_20261029/source_bounds.py results/n11_tiny_catalogues_completed_independent_20261030/generated/deps/source_bounds_original.txt
/Users/vycdev/eyeloop/venv/bin/python results/n11_tiny_catalogues_completed_independent_20261030/packets507.py
clang++ -std=c++17 -O3 results/n11_tiny_catalogues_completed_independent_20261030/enumerate507.cpp -o results/n11_tiny_catalogues_completed_independent_20261030/generated/enumerate507
clang++ -std=c++17 -O3 results/n11_tiny_catalogues_completed_independent_20261030/named_oracle507.cpp -o results/n11_tiny_catalogues_completed_independent_20261030/generated/named_oracle507
/Users/vycdev/eyeloop/venv/bin/python results/n11_tiny_catalogues_completed_independent_20261030/controls507.py
```

The reported final pre-freeze control invocation used `run(ROOT/'generated/controls_v3')` from controls507, preserving two earlier development destinations. This is the exact equivalent command for that destination:

```sh
/Users/vycdev/eyeloop/venv/bin/python - <<'PY'
import sys
from pathlib import Path
p=Path('results/n11_tiny_catalogues_completed_independent_20261030')
sys.path.insert(0,str(p))
from controls507 import run
run(p/'generated/controls_v3')
PY
```

The historical start/deadline in run507.py is deliberately fixed to this run, so replaying its dated controller later will stop at the deadline. For an audit now, call the **unchanged scientific functions** directly into an empty owned destination, using the original input closure. This reconstructs complete independent objects without changing or replaying a historical budget decision:

```sh
/Users/vycdev/eyeloop/venv/bin/python - <<'PY'
import json,subprocess,sys
from pathlib import Path
p=Path('results/n11_tiny_catalogues_completed_independent_20261030').resolve()
sys.path.insert(0,str(p))
from packets507 import generate
from core507 import enumerate_packet,frozen_flat_likelihood,numerical_prose
out=p/'generated/manual_empty_audit'
assert not out.exists()
out.mkdir()
generate(out)
subprocess.run(['clang++','-std=c++17','-O3',str(p/'enumerate507.cpp'),'-o',str(out/'enumerate507')],check=True)
likelihood=frozen_flat_likelihood(out)
prose=[]
for tag in range(463000000,463000012):
    packet=json.loads((out/f'packet{tag}.json').read_text())
    cat,receipt=enumerate_packet(packet,out/'census',likelihood,binary=out/'enumerate507')
    assert cat==json.loads((p/f'generated/census/case{tag}.catalogue.json').read_text())
    prose.append(numerical_prose(cat))
assert '\n'.join(prose)+'\n'==(p/'NUMERICAL_PROSE.txt').read_text()
PY
```

Exact commands used during the dated run, after final controls:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/n11_tiny_catalogues_completed_independent_20261030/run507.py freeze
/Users/vycdev/eyeloop/venv/bin/python results/n11_tiny_catalogues_completed_independent_20261030/run507.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/n11_tiny_catalogues_completed_independent_20261030/run507.py census
/Users/vycdev/eyeloop/venv/bin/python results/n11_tiny_catalogues_completed_independent_20261030/compare507.py
```

The last command stopped at a missing stateless `c.canon` interface before any case comparison. The separate post-seal adapter supplies canon, split and a solver270 aligned_distance import without running the historical module. Frozen code stays byte-identical. Successful commands then were:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/n11_tiny_catalogues_completed_independent_20261030/reference_adapter507.py compare
/Users/vycdev/eyeloop/venv/bin/python results/n11_tiny_catalogues_completed_independent_20261030/audit507.py
/Users/vycdev/eyeloop/venv/bin/python results/n11_tiny_catalogues_completed_independent_20261030/reference_adapter507.py rebuild
/Users/vycdev/eyeloop/venv/bin/python results/n11_tiny_catalogues_completed_independent_20261030/audit507.py --rebuild
/Users/vycdev/eyeloop/venv/bin/python results/n11_tiny_catalogues_completed_independent_20261030/finalize507.py
```

Reference replay uses only the original completed tiny reference: controls463 HARNESS plus search349.cpp prefix, AST-selected evaluator/domain/physics/ball functions, and pinned source likelihood. Original476 and463 TINY_CONTROLS receipts and original476 `generated/solver/tiny463000000.output.json` through `...011.output.json` are opened only after the seal, authenticated, and compared. These are saved tiny solver outputs, not planted evaluator answers. All generated reference sources/outputs stay owned and ignored. Historical module files remain immutable.

`INDEPENDENT_SEAL.json` seals every independent key stream, packet, table and numerical prose before result access. `GENERATED_MANIFEST.json` lists SHA-256 and sizes for all952 retained generated files (including early development/fault artifacts); compiled hashes may vary by compiler, while exact scientific objects are deterministic. `REBUILD.json` and the rebuilt linkage receipt establish the complete route, rather than merely copying cached result objects. Delivery checks are staged whitespace and `scripts/check_artifact_budget.py`; no research-map build is run in this side lane.
