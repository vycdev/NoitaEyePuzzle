# Synthetic reproduction only

Do not rerun stage0 or open the sealed arrows. Preserve the original receipts.
Use the venv Python3.12 (numpy/scipy/ortools) and Node, with one worker and
OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=NUMEXPR_NUM_THREADS=1,
UV_THREADPOOL_SIZE=1, Node --v8-pool-size=1. No installation is needed.

The source pins in FREEZE.json are a post-pilot inventory. All public book pins
and paths are in results/fingerprint_catalogue_20261029/PROTOCOL.json; the frozen
repetition_structure loader validates them. Existing public corpora must be
present under the main clone as in the original factories. Read only those
exact book paths and the source dependency closure of the pinned modules.

To reproduce without changing historical receipts, import the task module,
redirect OUT/GEN to a new ignored generated subdirectory, copy only GEOMETRY,
and give the reproduction its own clock. From repository root:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B - <<'PY'
import importlib.util, shutil
from datetime import datetime,timezone
from pathlib import Path
p=Path('scripts/w1_e2_coset_global_completion_20261030.py').resolve()
spec=importlib.util.spec_from_file_location('replay483',p)
s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
original=s.OUT
s.OUT=original/'generated/reproduce';s.GEN=s.OUT/'generated'
s.GEN.mkdir(parents=True,exist_ok=False)
s.START=datetime.now(timezone.utc).isoformat()
shutil.copyfile(original/'GEOMETRY.json',s.OUT/'GEOMETRY.json')
s.stage1()
# JS uses the production GEOMETRY metadata only, never production arrows.
s.stage2generate()
s.stage2()
PY
```

Compare exact arm statuses, input hashes, and counts. Runtime/capped search can
vary by machine or solver version. The general-positive timeout must not become
UNSAT. Do not invoke the closeout helper during reproduction: it updates ledgers.
The exact commands originally run were stage0,stage1,stage2generate,stage2 via
scripts/w1_e2_coset_global_completion_20261030.py, then
scripts/w1_e2_coset_global_audit_20261030.py and the closeout helper.
The delivery helper folds permitted incoming handoffs after a rebase.
Stage0 is a historically consumed one-use read, not a reproduction instruction.
