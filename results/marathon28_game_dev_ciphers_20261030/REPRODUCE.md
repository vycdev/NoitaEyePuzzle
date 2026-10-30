# Step475 reproduction

Python3.12, SciPy and Node are already installed. No download or install is needed.
Run one computational worker at a time; numerical pools1 and Node single-thread
mode are enforced by study.py. All nine exact book/helper pins are in
INPUT_CLOSURE.json. No Eye input, private fixture or other running-task output is
needed. Source defaults are redirected to this clone with NOITA_DATA_ROOT.

The original sequence was prepare.py; study.py controls/pilot/main; amended.py
prepare/main/replay; audit475.py; overlap475.py; deliver475.py. The first main is
retained as an excluded cohort after a conservative NULL_REACHES correction.
MAIN_V2 is the final32-group cohort. No encoder or source changed between them.
AMENDMENT describes exactly which outcome summaries were viewed before the
correction. Three unbuilt novelty labels were conservatively downgraded later;
the initial catalogue, idea seal, scientific files and first freeze are preserved.

Do not overwrite the original generated data or reports. Make a new sibling
directory directly under results (so repository-relative imports still resolve),
copy its compact files, and run this serial replay from the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python - <<'PY'
from pathlib import Path
import shutil,sys,datetime as dt
src=Path('results/marathon28_game_dev_ciphers_20261030').resolve()
dst=src.with_name(src.name+'_replay')
dst.mkdir(exist_ok=False)
for p in src.iterdir():
    if p.is_file():shutil.copy2(p,dst/p.name)
for n in ('tmp','cache'):(dst/'generated'/n).mkdir(parents=True)
sys.path.insert(0,str(dst))
import amended as A
S=A.S
S.START=dt.datetime.now(dt.timezone.utc)  # clock-only replay exception
S.rehearse()
S.pilot()
assert __import__('json').loads((dst/'PILOT_GATE.json').read_text())['status']=='PASS'
S.main()  # A.aggregate is already active; packets/scores unchanged, original-v1 verdict differs
A.prepare()
A.main()
A.replay()
import audit475
audit475.main()
for rel in ('jobs.json','packets.jsonl','scores.jsonl'):
    assert (dst/'generated/main_v2'/rel).read_bytes()==(src/'generated/main_v2'/rel).read_bytes()
assert (dst/'MAIN_V2.json').read_bytes()==(src/'MAIN_V2.json').read_bytes()
assert (dst/'MAIN_V2.md').read_bytes()==(src/'MAIN_V2.md').read_bytes()
print('Final jobs, packets, scores, aggregate and prose match')
PY
```

For the exact initial-v1 summary in this replay, temporarily set
`S.aggregate=A.original_aggregate` before S.main, then restore
`S.aggregate=A.aggregate` before A.prepare. This affects only the preserved old
verdict, not any packet, counter or final result. Do not rerun prepare.py against
the historical catalogue unless intending a separate new administrative record;
do not run deliver475.py in the replay because it writes the original report and
pending-file paths. Inspect the task-local MAIN_V2.md for replay prose.

Freeze files contain full code/dependency hashes; packet/score seals precede
aggregation. GENERATED_MANIFEST records size/SHA256 for every ignored bulk file,
including toys, every serialized branch fixture, both main cohorts and the fresh
replay. Clock, IO absolute paths, freeze path labels and timing fields naturally
change in a new directory; final scientific rows and prose must not.
