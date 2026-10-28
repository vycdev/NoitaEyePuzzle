"""Sequential Mac launcher; own-child deadlines and repository-local logs."""
import os
import json
from pathlib import Path
import subprocess
import sys
import time
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/family_discrimination_r2_20261028'
GEN=OUT/'generated'
START=datetime(2026,10,28,17,56,35,tzinfo=timezone.utc).timestamp()
BASE=OUT/'MONOTONIC_BASE.json'
if not BASE.exists():
    now=time.time();mono=time.monotonic()
    BASE.write_text(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),measured_monotonic=mono,conservative_start_monotonic=mono-(now-START),initial_wall_elapsed_s=now-START,note='Initialized after stage1/first-law launch. Conservatively includes all preceding wall seconds; Mac never sleeps. Earlier stage checkpoints use UTC elapsed. All subsequent launches/checkpoints use monotonic time.'))+'\n')
baseline=json.loads(BASE.read_text())['conservative_start_monotonic']

def clock(stage):
    elapsed=time.monotonic()-baseline
    assert elapsed<14400,'four-hour awake cap'
    with (OUT/'MONOTONIC_CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(dict(stage=stage,utc=datetime.now(timezone.utc).isoformat(),elapsed_awake_s=elapsed,remaining_s=14400-elapsed))+'\n')
    return 14400-elapsed

def run(name,args):
    remaining=clock('before '+name)
    env=os.environ.copy()
    for key in ('TMPDIR','TMP','TEMP'):env[key]=str(GEN/'tmp')
    for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):env[key]='1'
    env['PYTHONDONTWRITEBYTECODE']='1'
    with (GEN/(name+'.log')).open('x') as log:
        subprocess.run(args,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=max(1,remaining-120),check=True)
    clock('after '+name)
    print(json.dumps(dict(complete=name,utc=datetime.now(timezone.utc).isoformat())),flush=True)

if __name__=='__main__':
    clock('launcher checkpoint')
    stage=sys.argv[1]
    if stage=='simulate':
        for i in range(1,9):run('simulate_'+str(i),['node','--v8-pool-size=1','scripts/family_discrimination_r2_20261028.cjs','simulate',str(i)])
        run('seal',['node','--v8-pool-size=1','scripts/family_discrimination_r2_20261028.cjs','seal'])
        run('physical_controls',[sys.executable,'-B','scripts/family_discrimination_r2_controls_20261028.py'])
        run('power',[sys.executable,'-B','scripts/family_discrimination_r2_20261028.py','power'])
    elif stage=='observe':
        run('observe',['node','--v8-pool-size=1','scripts/family_discrimination_r2_20261028.cjs','observe'])
        run('results',[sys.executable,'-B','scripts/family_discrimination_r2_20261028.py','results'])
    elif stage!='checkpoint':raise ValueError(stage)
