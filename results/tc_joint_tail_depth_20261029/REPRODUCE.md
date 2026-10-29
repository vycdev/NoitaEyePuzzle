# Step200 reproduction

Python3.12.15, NumPy2.5.4, SciPy1.18.1; no installs. Code is task-owned,
single-worker and sets all numerical pools to1. Exact immutable input hashes
are in INPUTS.json and VALIDATION.json. Restore the exact saved files at their
named paths; fresh draws cannot replace them. Never open raw Eye data or its
pair table. No corpus, generator, detector or game process is needed.

Historical commands (each completed in seconds):

```
TMPDIR="$PWD/results/tc_joint_tail_depth_20261029/generated/tmp" XDG_CACHE_HOME="$PWD/results/tc_joint_tail_depth_20261029/generated/cache" /Users/vycdev/eyeloop/venv/bin/python -B results/tc_joint_tail_depth_20261029/study.py prepare
TMPDIR="$PWD/results/tc_joint_tail_depth_20261029/generated/tmp" XDG_CACHE_HOME="$PWD/results/tc_joint_tail_depth_20261029/generated/cache" /Users/vycdev/eyeloop/venv/bin/python -B results/tc_joint_tail_depth_20261029/study.py pilot
TMPDIR="$PWD/results/tc_joint_tail_depth_20261029/generated/tmp" XDG_CACHE_HOME="$PWD/results/tc_joint_tail_depth_20261029/generated/cache" /Users/vycdev/eyeloop/venv/bin/python -B results/tc_joint_tail_depth_20261029/validate.py
```

Those commands write original receipts; preserve originals before any replay.
For a later non-destructive numeric replay, use a task-local ignored replay folder
and reset only the historical timing anchor, without changing the protocol:

```
/Users/vycdev/eyeloop/venv/bin/python -B - <<'PY'
import os,sys,datetime
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
task=Path('results/tc_joint_tail_depth_20261029').resolve()
os.environ['TMPDIR']=str(task/'generated/tmp')
os.environ['XDG_CACHE_HOME']=str(task/'generated/cache')
sys.path.insert(0,str(task))
import study,validate
replay=task/'generated/replay'
replay.mkdir(exist_ok=True)
(replay/'generated').mkdir(exist_ok=True)
for name in ('PROTOCOL.md','FREEZE.json'):
    (replay/name).write_bytes((task/name).read_bytes())
study.OUT=replay; study.GEN=replay/'generated'
study.START=datetime.datetime.now(datetime.timezone.utc)
study.prepare(); study.pilot(); validate.run()
PY
```

The exact scalar vectors and artificial shifted vectors live under ignored
generated/. No target depth command exists in study.py: the only historical
stages are prepare and pilot. depth.py contains the registered generic secondary
and main-analysis routines, unused after the power stop. A new target study needs
new owner/orchestrator direction and its own power pre-registration.

No statistical method was changed after the pilot. The final study.py edit only
shortened console output; the frozen numeric operations are unchanged. Input
generation was never run. Generated manifests cover retained numeric bulk;
temporary and empty cache directories need no content hashes.
