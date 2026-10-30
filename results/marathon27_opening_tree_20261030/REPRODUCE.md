# Reproduce step461

Use Python3.12 with NumPy/SciPy and Node, one computational worker at a time.
All nine public book files and exact helper pins are in INPUT_CLOSURE.json;
the unchanged scientific implementation and its dependencies are in FREEZE.json.
No network, install, game, private fixture, Eye file or other task output is needed.

Do not overwrite the sealed original run. Copy this task's compact files into
a new sibling result directory inside this repository, with an empty generated/
directory containing tmp/ and cache/. Relative helper paths resolve from that
sibling. Do not rerun prepare.py: it attests the original catalogue/clock and
copies frozen helper bytes. Do not change the historical source/key namespaces.
Use the explicit venv interpreter; the bare `python` command is absent here.

The following snippets show scientific regeneration in the fresh sibling.
Run from the repository root, and change `p` to that sibling. Each snippet is a
single serial process; Node children use --single-threaded --v8-pool-size=1.
`stage()` checks the historical deadline; for a later replay, replace only
S.START in memory by the current UTC time. This changes clocks, not the science.
Keep the original START/FREEZE/CLOCK files as historical attestations.

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python - <<'PY'
import sys, datetime as dt
from pathlib import Path
p=Path('results/marathon27_opening_tree_20261030_replay').resolve()
sys.path.insert(0,str(p))
from serializer import S
S.START=dt.datetime.now(dt.timezone.utc)
for name,base,n in [('rehearsal',461000000,16),('pilot',461010000,8),('main',461100000,32)]:
    arms=['B0','CGE','RI3','STB'] if name=='main' else S.ARMS
    q,s,t,a=S.stage(name,base,n,arms)
    z=S.aggregate(s,arms)
    S.export(S.G/name,z,name+'_summary')
PY
```

Every scientific arm survived pilot, so main uses all four originals and their
own nulls. The snippet retains main's original B0,CGE,RI3,STB ordering.
Each trial's generator is otherwise identical and order-independent.
Compare hashes of jobs/packets/scores
to GENERATED_MANIFEST.json; absolute paths occur only in IO receipts.

The original sequence was `study.py rehearse`, `study.py pilot`, then
`serializer.py repair`, `serializer.py main`, `audit.py`, `deliver.py`.
`study.py pilot` historically raises at the final prose round-trip after writing
its valid PILOT.json; SERIALIZER_AMENDMENT.json records and pins the repair.
Use serializer.S.export for repaired exports; it sorts prose rows/floor columns
without changing the scientific aggregator. The original failed pilot prose
remains preserved in generated/pilot/.

The real physical branch instruments, actual nulls and synthetic reference
targets are in generated/branch_fixtures/ and pinned by REHEARSAL.json. They repeat
realizable groups for capability only, with no independence or population-power
claim. Independent plans/trees/coset checks are in audit.py. The full main replay
re-encodes every key and rechecks all null invariants; REPLAY.json lists matches.

The generated report, pending handoff and manifests are produced by deliver.py
in the original measured run. For a later replay, do not run that finalizer
against the shared notes paths; inspect only the task-local regenerated summaries.
