"""Owned MARATHON108 puzzle research utilities; imports never read Eye input."""
import os, sys
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'results/marathon108_1216_20261109'
G = R / 'generated'
for p in (R, G, *[G/x for x in ('tmp','cache','books','inputs','answers','outputs','logs')]):
    p.mkdir(parents=True, exist_ok=True)
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), PYTHONDONTWRITEBYTECODE='1', CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'), PIP_CACHE_DIR=str(G/'cache/pip'))
import collections, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time
START = dt.datetime.fromisoformat('2026-11-09T04:28:40+00:00')
DEADLINE = START + dt.timedelta(hours=4)
PY = '/Users/vycdev/eyeloop/venv/bin/python'
L = [98,102,117,101,136,123,118,119,113]
ABC = 'abcdefghijklmnopqrstuvwxyz '
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    q=p.with_suffix(p.suffix+'.tmp')
    q.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n'); os.replace(q,p)
def dump(n,x): write(R/(n+'.json'),x)
def pin(p):
    p=Path(p); return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def event(n,x):
    # Live writers stay in ignored storage. Stage-boundary snapshots, rather
    # than mutable live logs, are committed so delivery cannot race a writer.
    with (G/'logs'/('runtime_'+n+'.jsonl')).open('a') as f: f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def merge_events():
    for source in (G/'logs').glob('runtime_*.jsonl'):
        dest=R/source.name.removeprefix('runtime_')
        lines=set(dest.read_text().splitlines() if dest.exists() else [])|set(source.read_text().splitlines())
        dest.write_text('\n'.join(sorted(lines,key=lambda s:(json.loads(s).get('utc',''),s)))+'\n')
def clock(stage):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    event('CLOCK1216',dict(stage=stage,awake_seconds=elapsed,method='Conservative UTC elapsed on owner-declared never-sleeping Mac'))
    assert elapsed<14400, 'FOUR_HOUR_CAP'
    return elapsed
def disk(stage,launch=True):
    free=shutil.disk_usage(ROOT).free
    event('DISK1216',dict(stage=stage,free_bytes=free))
    if launch: assert free>=5*1024**3,'DISK_BELOW_5_GiB'
    return free
def run(cmd, label, cap=None):
    """Only our direct child is stopped; no other process inventory/intervention."""
    clock(label); disk('before:'+label)
    log=G/'logs'/f'{label}.log'
    tick=time.monotonic(); last=tick
    with log.open('w') as f:
        child=subprocess.Popen(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,env=os.environ.copy())
        event('CHILDREN1216',dict(label=label,pid=child.pid,action='launch',cmd=cmd))
        while child.poll() is None:
            time.sleep(1)
            now=time.monotonic()
            if now-last>=30:
                free=disk('running:'+label,False); last=now
                if free<3*1024**3: child.terminate(); reason='DISK_BELOW_3_GiB'; break
            if (cap is not None and now-tick>cap) or dt.datetime.now(dt.timezone.utc)>=DEADLINE-dt.timedelta(minutes=15):
                child.terminate(); reason='CALL_OR_AWAKE_CAP'; break
        else: reason='EXIT'
        try: code=child.wait(timeout=5)
        except subprocess.TimeoutExpired: child.kill(); code=child.wait(); reason+=':KILL_OWN_CHILD'
    event('CHILDREN1216',dict(label=label,pid=child.pid,action='reaped',code=code,seconds=time.monotonic()-tick,reason=reason))
    return dict(code=code,seconds=time.monotonic()-tick,log=pin(log),reason=reason)
def checkpoint(label,record=True):
    if record: clock('checkpoint:'+label)
    merge_events()
    for name in ('rebase-merge','rebase-apply'):
        p=Path(subprocess.check_output(['git','rev-parse','--git-path',name],text=True).strip())
        assert not p.exists(), 'CHECKPOINT_REBASE_IN_PROGRESS: preserve and recover before committing'
    paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('m108_1216_*')]
    paths += [str(R.relative_to(ROOT)), 'notes/MARATHON108_20261109.md','notes/pending/step1216_IDEAS_ROWS.md']
    paths=[p for p in paths if (ROOT/p).exists()]
    def save_owned(suffix):
        subprocess.run(['git','add','--',*paths],check=True)
        subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
        subprocess.run(['git','diff','--cached','--check'],check=True)
        if subprocess.run(['git','diff','--cached','--quiet']).returncode:
            subprocess.run(['git','-c','pack.threads=1','commit','-m','MARATHON108 step1216: '+suffix],check=True)
    save_owned(label)
    for _ in range(12):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
        # Our independent monitor can append a resource receipt during push.
        # Preserve those owned writes in another ordinary commit, never stash,
        # reset, amend a pushed freeze or drop the live receipt.
        save_owned('preserve live resource receipts before rebase')
        pull=subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],timeout=60)
        if pull.returncode:
            dirty=subprocess.check_output(['git','diff','--name-only'],text=True).splitlines()
            assert dirty and all(p.startswith(str(R.relative_to(ROOT))+'/') or p.startswith('scripts/m108_1216_') or p in ('notes/MARATHON108_20261109.md','notes/pending/step1216_IDEAS_ROWS.md') for p in dirty),('REBASE_EXTERNAL_FAILURE',dirty)
    raise RuntimeError('PUSH_RETRIES_EXHAUSTED')
if __name__=='__main__': checkpoint(sys.argv[1])
