"""BANK2 task-owned synthetic practice-puzzle bookkeeping."""
import os, sys
sys.dont_write_bytecode = True
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[v] = '1'
import ast, collections, datetime as dt, hashlib, json, math, random, shutil, signal, subprocess, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/b2_1358'; R=ROOT/'results/bank2_1358_20261117'
PY='/Users/vycdev/eyeloop/venv/bin/python'
START=dt.datetime.fromisoformat('2026-11-17T05:55:18+00:00')
for d in ('tmp','cache','inputs','outputs','banks','books'):(G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def defs(path,names,ns):
    nodes=[v for v in ast.parse(Path(path).read_text()).body if isinstance(v,(ast.FunctionDef,ast.ClassDef)) and v.name in names]
    assert {v.name for v in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/tq1283_common.py',{'utc','read','write','dump','pin','event','readers','inverse','defect','legal','encrypt','decrypt','certificate'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse'},globals())
defs(ROOT/'scripts/tq1283_replay.py',{'physical','projection'},globals())
defs(ROOT/'scripts/rp1348_run.py',{'priority'},globals())
TAGS=['EN_a','FI_a','EN1','FI0']
def paths(tag):
    if tag in ('EN_a','FI_a'):
        base=ROOT/'generated/rw1351'
        return base/f'inputs/{tag}.json',base/f'answers/{tag}.json',[base/f'outputs/{tag}_pool{j}.json' for j in range(6)]
    old={'EN0':'en0_r38','EN1':'en1_r38','FI0':'fi0_r38','FI1':'fi1_r38'}[tag];base=ROOT/'generated/rp1348'
    return base/f'inputs/{old}.json',base/f'answers/{old}.json',[base/'saved'/f'{old}_s{j}.json' for j in range(3)]+[base/'outputs'/f'{old}_extra{j}.json' for j in range(3)]
def clock(stage,solver=False,**kw):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(); free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,awake_seconds=elapsed,free_bytes=free,**kw))
    assert elapsed<14400,'FOUR_HOUR_LIMIT'
    if solver:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def run(cmd,label,timeout=120,**kw):
    clock('launch_'+label,True); started=time.monotonic()
    p=subprocess.Popen(list(map(str,cmd)),**kw)
    event('CHILDREN',dict(event='launch',label=label,pid=p.pid,argv=list(map(str,cmd))))
    try:rc=p.wait(timeout=timeout)
    finally:
        if p.poll() is None:p.kill();p.wait()
        event('CHILDREN',dict(event='reap',label=label,pid=p.pid,returncode=p.returncode,seconds=time.monotonic()-started))
    assert rc==0,(label,rc)
def checkpoint(label):
    elapsed=clock('checkpoint_'+label)
    dump('CHECKPOINT',dict(stage=label,utc=utc(),awake_seconds=elapsed))
    owned=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('b2_1358_*') if p.is_file()]
    owned+=['results/bank2_1358_20261117']
    owned += [p for p in ('notes/BANK2_20261117.md','notes/pending/step1358_IDEAS_ROWS.md') if (ROOT/p).exists()]
    subprocess.run(['git','add','--',*owned],check=True,timeout=60)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True,timeout=60)
    subprocess.run(['git','diff','--cached','--check'],check=True,timeout=60)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode:
        subprocess.run(['git','-c','pack.threads=1','commit','-m','BANK2 1358: '+label],check=True,timeout=60)
    for _ in range(12):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
    raise RuntimeError('PUSH_FAILED')
def pool_input(tag):
    ip,ap,ps=paths(tag); p=read(ip)
    dest=G/f'inputs/{tag}.json';write(dest,p);native_input(p,G/f'inputs/{tag}.in')
    keys=[read(x)['key'] for x in ps]
    for k in keys:assert legal(k,29)
    pool=G/f'inputs/{tag}.pool'
    pool.write_text(' '.join(map(str,[len(keys)]+[v for k in keys for row in k['T'] for v in row]))+'\n')
    return dict(input=pin(ip),pool=pin(pool),sources=[pin(x) for x in ps])
def grade(tag,path):
    ip,ap,_=paths(tag);p=read(ip);a=read(ap);o=read(path)
    assert legal(o['key'],29)
    c=certificate(p,o['key'],o['plaintext'])
    if c:assert physical(o['plaintext'],o['key'],29)==p['ciphertext'] and decrypt(p['ciphertext'],o['key'],29)==o['plaintext']
    correct=sum(x==y for r,s in zip(a['plaintext'],o['plaintext']) for x,y in zip(r,s))
    return dict(correct=correct,certified=c,gate_accuracy=bool(c and correct>=1007),equivalence_certified=bool(c and encrypt(a['plaintext'],a['key'],29)==p['ciphertext']),objective=o['objective'],output=pin(path))
def select(p,ps):
    return max(ps,key=lambda path:(certificate(p,read(path)['key'],read(path)['plaintext']),read(path)['objective'],str(path)))
