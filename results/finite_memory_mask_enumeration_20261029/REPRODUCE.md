# Reproduction, dependencies and bulk retention

Original production commands, from repository root (all serial):

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/finite_memory_mask_enumeration_20261029/run.py freeze
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/finite_memory_mask_enumeration_20261029/run.py controls
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/finite_memory_mask_enumeration_20261029/run.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/finite_memory_mask_enumeration_20261029/run.py main
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/finite_memory_mask_enumeration_20261029/run.py audit
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/finite_memory_mask_enumeration_20261029/run.py manifest
```

Do not overwrite the original freeze, CLOCK or exclusive-create datasets.
The original start is deliberately pinned; the dated production driver will
reject a later experiment outside its3h cap. For deterministic offline
regeneration of all scientific tables, accepting DAGs, certificates and
physical witnesses, use this exact command. It creates a fresh owned directory,
uses the original frozen source/definition pins, and compares every artifact
hash. It does not reset the original clock or pretend to be a fresh experiment.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python - <<'PY'
import json, sys
from pathlib import Path
base = Path('results/finite_memory_mask_enumeration_20261029').resolve()
sys.path.insert(0, str(base))
import run as r
r.check_freeze()
fresh = base/'generated'/'offline_replay'
fresh.mkdir(exist_ok=False)
for name, targets in [('pilot', r.E.artificial_targets()),
                      ('main', [('quoted49', r.E.TARGET, 24)])]:
    r.build(fresh/name, targets)
    r.finalize(fresh/name, targets)
    reference = base/'generated'/name/'MANIFEST.json'
    if reference.exists():
        assert r.read(fresh/name/'MANIFEST.json') == r.read(reference)
print('PASS all scientific fields and deterministic artifact hashes')
PY
```

To regenerate exhaustive physical-source histograms, independently:

```sh
clang++ -O2 -std=c++17 results/finite_memory_mask_enumeration_20261029/oracle.cpp -o results/finite_memory_mask_enumeration_20261029/generated/offline_replay/oracle
results/finite_memory_mask_enumeration_20261029/generated/offline_replay/oracle results/finite_memory_mask_enumeration_20261029/generated/offline_replay/PHYSICAL.csv
```

The regenerated PHYSICAL.csv hash must match its entry in GENERATED_MANIFEST.
The histogram counts are normalized by A^(N+k), covering every left string and
common initial state, so degree e equals c_e(A-1)^e. To regenerate the full
short-mask, planted and decoder checks without writing historical receipts,
copy the six SOURCE files named in FREEZE plus FREEZE.json to a new owned
`generated/control_replay/` directory, compile oracle there under its generated/
subdirectory, and invoke `import run; run.controls()` from that directory.
The copied run module resolves ROOT to its own directory. This calls the
identical frozen controls without the historical production clock wrapper.

Dependencies: Python3.12.15 standard library and Apple clang++ with C++17.
No numpy, package installation, public download, external service or corpus
is needed. Fixture namespace281000000; all comparisons are exact integers.
All numerical thread pool environment variables are set to1 before imports.

Bulk files, including full accepting/forward DAGs, complete physical traces,
64 plant pairs, exhaustive histograms, clean regenerated copies and helper
binary, remain under ignored generated/. GENERATED_MANIFEST.json gives exact
file sizes/SHA256 and total size. Compact CELLS/TABLE/VALIDATION and the frozen
source are committed. Missing bulk is regenerable; no missing-input blocker.

Exact isolated control-replay command (run once per fresh destination):

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python - <<'PY'
import os, shutil, subprocess
from pathlib import Path
base = Path('results/finite_memory_mask_enumeration_20261029').resolve()
replay = base/'generated'/'control_replay'
replay.mkdir(exist_ok=False)
for name in ['PROTOCOL.md','THEORY.md','engine.py','verify.py','run.py','oracle.cpp','FREEZE.json']:
    shutil.copy2(base/name, replay/name)
(replay/'generated').mkdir()
subprocess.run(['clang++','-O2','-std=c++17',str(replay/'oracle.cpp'),'-o',str(replay/'generated'/'oracle')], check=True)
subprocess.run(['/Users/vycdev/eyeloop/venv/bin/python','-c',
                'import run as r; r.check_freeze(); r.controls()'],
               cwd=replay, env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}, check=True)
PY
```

Control counts, source-oracle histograms and plant packets reproduce exactly;
elapsed-runtime fields and original UTC provenance logs are not claimed to
regenerate with identical timestamps. Frozen scientific dataset hashes do.
