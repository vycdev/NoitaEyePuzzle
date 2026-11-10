"""TCROWS1278: task-local clocks, pinned pure puzzle code and reaped children."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT / 'generated/tr1278'
R = ROOT / 'results/tcrows_1278_20261110'
START = '2026-11-10T20:52:03+00:00'
for d in ('tmp', 'cache', 'inputs', 'outputs', 'answers', 'checks', 'books'):
    (G / d).mkdir(parents=True, exist_ok=True)
R.mkdir(parents=True, exist_ok=True)
(G / '.gitignore').write_text('*\n')
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS', 'RAYON_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), PYTHONDONTWRITEBYTECODE='1', PYTHONPYCACHEPREFIX=str(G/'cache'))
import ast, collections, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time, types, functools, unicodedata
PY = '/Users/vycdev/eyeloop/venv/bin/python'
ABC = 'abcdefghijklmnopqrstuvwxyz '
L = [98,102,117,101,136,123,118,119,113]
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b): return hashlib.sha256(b).hexdigest()
def read(p): return json.loads(Path(p).read_text())
def write(p, x):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = G/'tmp'/('atomic_'+sha(str(p).encode())+'.json')
    tmp.write_text(json.dumps(x, indent=2, sort_keys=True, ensure_ascii=False)+'\n')
    os.replace(tmp, p)
def dump(n, x): write(R/(n+'.json'), x)
def pin(p):
    p = Path(p); b = p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)), bytes=len(b), sha256=sha(b))
def event(n, x):
    with (R/(n+'.jsonl')).open('a') as f: f.write(json.dumps(dict(utc=utc(), **x))+'\n')
def clock(stage, disk=False):
    elapsed=(dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(START)).total_seconds()
    free=shutil.disk_usage(ROOT).free
    event('CLOCK', dict(stage=stage, elapsed=elapsed, free_bytes=free))
    assert elapsed<10800, 'THREE_HOUR_AWAKE_LIMIT'
    if disk: assert free>=6*1024**3, 'DISK_BELOW_6_GIB'
    return elapsed
def checkpoint(stage, **kw): dump('CHECKPOINT_'+stage, dict(utc=utc(), elapsed=clock('checkpoint_'+stage), **kw))
def defs(path, names, ns):
    nodes=[n for n in ast.parse((ROOT/path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),ns)
def launch(tag, p, mode, cap=None):
    elapsed=clock('child_'+tag, True); cap=cap or p['cap']
    assert 10800-elapsed>cap+300, 'CLOSEOUT_RESERVE'
    ip=G/'inputs'/(tag+'.json'); op=G/'outputs'/(tag+'.json'); log=op.with_suffix('.log')
    assert not op.exists(), tag
    write(ip,p); tick=time.monotonic(); env=os.environ.copy(); env['TC1245_CASE_STARTED_MONO']=str(tick)
    with log.open('w') as f:
        child=subprocess.Popen([PY,'-B','scripts/tr1278_solver.py',mode,str(ip),str(op)],stdout=f,stderr=subprocess.STDOUT,env=env)
        event('CHILDREN', dict(event='launch',tag=tag,pid=child.pid,cap=cap,workers=1))
        reason=None
        try:
            try: rc=child.wait(timeout=cap)
            except subprocess.TimeoutExpired: reason='OUTER_INCLUSIVE_CAP';child.kill();rc=child.wait()
        finally:
            if child.poll() is None: child.kill();child.wait()
    seconds=time.monotonic()-tick
    event('CHILDREN',dict(event='reap',tag=tag,pid=child.pid,returncode=rc,seconds=seconds,reason=reason))
    if not op.exists(): write(op,dict(status='CAPPED' if reason else 'ERROR',reason=reason or 'CHILD_EXIT_'+str(rc),keys=[],seconds=seconds))
    out=read(op)
    if rc!=0: out.update(child_returncode=rc,outer_reason=reason);write(op,out)
    row=dict(tag=tag,status=out['status'],seconds=seconds,input=pin(ip),output=pin(op),log=pin(log),returncode=rc,outer_reason=reason)
    event('CALLS',row);print('DONE',tag,out['status'],round(seconds,3),flush=True)
    return out,row

# Supplying bookkeeping before importing the immutable scalar model avoids all
# historical runtime imports and writes to earlier tasks' generated folders.
fc=types.ModuleType('tc1245_common')
fc.__dict__.update({k:v for k,v in globals().copy().items() if not k.startswith('__')})
sys.modules['tc1245_common']=fc
import tc1245_model as model
defs('scripts/pf1275_puzzle.py', {'truncated','forward'}, globals())
defs('scripts/pt1270_puzzle.py', {'contract','fold','plant','condition'}, globals())
@functools.lru_cache(None)
def corpus(lang):
    source=R/'SOURCES.json'
    if not source.exists(): source=ROOT/'results/tcpartial_1270_20261110/SOURCES.json'
    out=[]
    for b in read(source)['books']:
        if b['language']!=lang: continue
        assert pin(ROOT/b['body']['path'])==b['body']
        out.append((b['id'],[s for v in read(ROOT/b['body']['path']) if len(s:=fold(v))>=140]))
    assert out
    return out

def queried_rows(p, key):
    """Inverse observation paths of a replayed prefix witness, not planted paths."""
    model.verify(p,key); queries=collections.defaultdict(set); n=p.get('n',83); a=p.get('a',27); rs=model.banks(n,a)
    for row in p['crib']:
        assert all(x is not None for x in row)
        for t,x in enumerate(row):
            site=rs[x]
            for j in reversed(row[:t]):
                queries[j].add(site); site=(key['T'][j][site]+1)%n
    return {j:sorted(queries[j]) for j in range(a)}
