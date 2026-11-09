"""Task-local CRIBRECAP puzzle research utilities; imports never read Eye data."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT / 'generated/cr1235'
R = ROOT / 'results/cribrecap_1235_20261109'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'),TEMP=str(G/'tmp'),TMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import ast, collections, datetime as dt, functools, hashlib, itertools, json, math, random, re, shutil, subprocess, time
from functools import lru_cache
PY = '/Users/vycdev/eyeloop/venv/bin/python'
START = dt.datetime.fromisoformat('2026-11-09T20:07:25+00:00')
DEADLINE = START + dt.timedelta(hours=4)
TAIL_END = DEADLINE - dt.timedelta(minutes=20)
RULE='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
ALIGN=[54,57,60,50,52,54,56,58,60]
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8) and j in (4,6,7,8) else 5
TREE=[(i,j,fork(i,j))for i in range(9)for j in range(i+1,9)]
L = [98,102,117,101,136,123,118,119,113]
ABC = 'abcdefghijklmnopqrstuvwxyz '
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b): return hashlib.sha256(b).hexdigest()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n');q.replace(p)
def dump(n,x): write(R/(n+'.json'),x)
def pin(p):
    p=Path(p);return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=sha(p.read_bytes()))
def event(n,x):
    R.mkdir(parents=True,exist_ok=True)
    with (R/(n+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage):
    e=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    event('CLOCK1235',dict(stage=stage,charged_awake_seconds=e,method='UTC elapsed charged on owner-declared nonsleeping Mac'))
    assert e<14400,'HARD_DEADLINE'
    return e
def disk(stage,launch=True):
    f=shutil.disk_usage(ROOT).free;event('DISK1235',dict(stage=stage,free_bytes=f))
    assert f>= (6 if launch else 3)*1024**3,'DISK_FLOOR'
    return f
def setup():
    for p in ('tmp','cache/clang','books','inputs','answers','outputs','logs'):(G/p).mkdir(parents=True,exist_ok=True)
    R.mkdir(parents=True,exist_ok=True)
def defs(p,names,ns):
    nodes=[n for n in ast.parse(Path(p).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),ns)
def checkpoint(label):
    clock('checkpoint:'+label);disk('checkpoint')
    paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('cr1235_*')]
    paths += [str(R.relative_to(ROOT))]
    if (G/'.gitignore').exists():paths.append(str((G/'.gitignore').relative_to(ROOT)))
    paths += [str(p.relative_to(ROOT)) for p in (ROOT/'notes/CRIBRECAP_20261109.md',ROOT/'notes/pending/step1235_IDEAS_ROWS.md') if p.exists()]
    subprocess.run(['git','add','--',*paths],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
    subprocess.run(['git','-c','pack.threads=1','commit','-m','CRIBRECAP step1235: '+label],check=True)
    for _ in range(15):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
    raise RuntimeError('PUSH_RETRIES_EXHAUSTED')
def pushed(name):
    p=R/(name+'.json');assert subprocess.check_output(['git','show','origin/main:'+str(p.relative_to(ROOT))])==p.read_bytes()
def job_status(stage):
    x=subprocess.check_output([str(Path.home()/'eyeloop/longjob_runner.sh'),'status'],text=True,timeout=20).strip()
    event('JOBWATCH1235',dict(stage=stage,status=x))
    return x
def run(cmd,label,cap=None,not_after=TAIL_END):
    clock(label);disk('before:'+label);tick=time.monotonic();last=tick;reason='EXIT'
    log=G/'logs'/f'{label}.log'
    with log.open('w') as f:
        p=subprocess.Popen(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,env=os.environ.copy())
        event('CHILDREN1235',dict(action='launch',pid=p.pid,label=label,cmd=cmd))
        try:
            while p.poll() is None:
                time.sleep(1);now=time.monotonic()
                if now-last>=30:disk('running:'+label,False);last=now
                if (cap is not None and now-tick>cap) or dt.datetime.now(dt.timezone.utc)>=not_after:
                    reason='TIME_LIMIT';p.terminate();break
            try:code=p.wait(timeout=5)
            except subprocess.TimeoutExpired:p.kill();code=p.wait();reason+=':OWN_KILL'
        finally:
            if p.poll() is None:p.kill();p.wait()
    rec=dict(code=code,seconds=time.monotonic()-tick,reason=reason,log=pin(log))
    event('CHILDREN1235',dict(action='reaped',pid=p.pid,label=label,**rec));return rec
DESIGNS={'BEATTY17':17,'COSTAS19':19,'STERN17':17,'PROUHET13':13}
defs(ROOT/'scripts/m101_1175_models.py',{'permutation','independent_permutation','fractions'},globals())
defs(ROOT/'scripts/m97_1149_models.py',{'chart'},globals())
if __name__=='__main__':setup();checkpoint(sys.argv[1])
