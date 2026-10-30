# Reproduction and preservation — step 496

Dependencies: Python 3.12 standard library and clang++ with C++17. No corpora,
network, package installation, RNG seed, Eye symbols, detector or private input
is used. One computational child at a time; the parent blocks while it runs.
All executable/log/cache/temp writes belong in ignored task-local generated/.

The original order was check496.py run, verify496.py, replay496.py, fork496.py.
The last checker found the cross-input counterexample, preserves the initial
agreement status, and sets THEOREM_FALSE. Do not run a later scientific stage.
THEORY.md and its original seal remain unchanged; CORRECTION.md supersedes the
no-eligible-escape inference. THEORY_SUPPLEMENT.md is a disclosed subsequent
scope supplement, not part of the original Stage1 seal.

To reproduce into EMPTY sibling storage without overwriting original receipts,
run this from the repository root. The only override resets the charged clock
to the new replay start; scientific machines, enumerations and rules are fixed.
Use a fresh destination name on every replay.

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
/Users/vycdev/eyeloop/venv/bin/python - <<'PY'
from pathlib import Path
import datetime as dt
import os, shutil, sys
src = Path('results/single_register_commutation_20261030').resolve()
dst = src.with_name(src.name + '_replay')
dst.mkdir(exist_ok=False)
for p in src.iterdir():
    if p.suffix in ('.py', '.cpp', '.md'):
        shutil.copy2(p, dst / p.name)
for name in ('tmp', 'cache'):
    (dst / 'generated' / name).mkdir(parents=True)
os.environ.update(TMPDIR=str(dst/'generated/tmp'),
                  XDG_CACHE_HOME=str(dst/'generated/cache'))
sys.path.insert(0, str(dst))
import check496 as C
C.START = dt.datetime.now(dt.timezone.utc)  # clock-only replay override
sys.argv = ['check496.py', 'run']
C.main()
import verify496, replay496, fork496
verify496.main()
replay496.main()
fork496.main()
import json
for name in ('FIXTURES.json', 'SUPPLEMENT.json', 'FINITE_WINDOWS.json',
             'CROSS_INPUT_FORK.json', 'STAGE2_STATUS.json'):
    assert json.loads((dst/name).read_text()) == json.loads((src/name).read_text()), name
for family, rows in json.loads((src/'CENSUS.json').read_text()).items():
    new = json.loads((dst/'CENSUS.json').read_text())[family]
    strip = lambda r: {k:v for k,v in r.items() if k != 'elapsed_seconds'}
    assert list(map(strip, rows)) == list(map(strip, new))
print('Scientific counts, counterexample and THEOREM_FALSE status match')
PY
```

The production exhaustive census was independently recompiled/re-enumerated
by replay496.py and all scientific fields matched. Its finite-window engine
is separately written from the universal paired-tree engine. verify496.py
also independently enumerates 18 small cells in Python. Different cells and
the observable subclass overlap: table visits and representative checks are
not counted as disjoint new draws or independent observations.

For the optional existing-output fixture checks, set the same module clock
override and use check496.py replay and verify496.py replay. These verify the
original compact numerical receipts, not a new experiment. fork496.py is the
final step in any full reconstruction, to restore the correct mandatory-stop
status after the preliminary engine's provisional agreement status.

The production final note and pending handoff are manually written and are
not touched by any checker. Generated binaries/logs are pinned in
GENERATED_MANIFEST.json; complete compact source/receipt pins are in
DELIVERY_AUDIT.json. No research-map build is part of this side-lane task.
