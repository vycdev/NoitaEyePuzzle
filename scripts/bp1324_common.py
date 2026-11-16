"""BEAMPOLISH1324: bounded, synthetic card-puzzle experiments only."""
import os, sys
sys.dont_write_bytecode = True
for _k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
           'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
           'RAYON_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
    os.environ[_k] = '1'
import ast, ctypes, datetime as dt, hashlib, json, math, shutil, subprocess, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/bp1324'
R = ROOT/'results/beampolish_1324_20261116'
LANE3 = Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
START = dt.datetime.fromisoformat('2026-11-16T16:08:07+00:00')
LIMIT = 10800
PY = sys.executable
for _d in ('tmp', 'cache', 'inputs', 'answers', 'outputs', 'inherited'):
    (G/_d).mkdir(parents=True, exist_ok=True)
R.mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'),
                  CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),
                  PYTHONDONTWRITEBYTECODE='1')

def defs(path, names, ns=None):
    nodes = [x for x in ast.parse(Path(path).read_text()).body
             if isinstance(x, (ast.FunctionDef, ast.ClassDef)) and x.name in names]
    assert {x.name for x in nodes} == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'),
         globals() if ns is None else ns)

defs(ROOT/'scripts/tq1283_common.py',
     {'utc', 'read', 'write', 'dump', 'event', 'readers', 'inverse', 'defect',
      'legal', 'encrypt', 'decrypt', 'certificate'})
defs(ROOT/'scripts/tq1283_child.py', {'native_input', 'parse'})
defs(ROOT/'scripts/tq1283_replay.py', {'physical'})
defs(ROOT/'scripts/mf1322_run.py', {'keyfile', 'beam_input', 'beam_parse'})

def pin(path):
    path = Path(path); data = path.read_bytes()
    try: label = str(path.relative_to(ROOT))
    except ValueError: label = str(path)
    return dict(path=label, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())

def clock(stage, launch=False, **kw):
    elapsed = (dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    free = shutil.disk_usage(ROOT).free
    event('CLOCK', dict(stage=stage, charged_awake_seconds=elapsed,
                        free_bytes=free, **kw))
    assert elapsed < LIMIT, 'THREE_HOUR_LIMIT'
    if launch: assert free >= 6*1024**3, 'DISK_BELOW_6_GIB'
    return elapsed

def checkpoint(stage, **kw):
    elapsed = clock('checkpoint_'+stage)
    event('STAGES', dict(stage=stage, charged_awake_seconds=elapsed, **kw))
    print(json.dumps(dict(stage=stage, elapsed=elapsed, **kw)), flush=True)

def background():
    try: os.nice(10)
    except PermissionError: pass
    qos = getattr(ctypes.CDLL(None), 'pthread_set_qos_class_self_np', None)
    if qos: qos(9, 0)

def call(args, tag, cap=300):
    elapsed = clock('launch_'+tag, True)
    assert LIMIT-elapsed > cap+120, 'CLOSEOUT_RESERVE'
    beg = time.monotonic()
    with (G/'tmp'/(tag+'.log')).open('w') as log:
        child = subprocess.Popen(list(map(str, args)), stdout=log,
                                 stderr=subprocess.STDOUT)
        event('CHILDREN', dict(event='launch', tag=tag, pid=child.pid, cap=cap))
        try: child.wait(timeout=cap)
        finally:
            if child.poll() is None: child.kill(); child.wait()
            event('CHILDREN', dict(event='reap', tag=tag, pid=child.pid,
                  returncode=child.returncode, seconds=time.monotonic()-beg))
    assert child.returncode == 0, (tag, child.returncode,
                                  (G/'tmp'/(tag+'.log')).read_text()[-3000:])
    return time.monotonic()-beg

def warmkey(path, n=43, a=27):
    v = list(map(int, Path(path).read_text().split()))
    assert len(v) == n*(a+1)
    return dict(q=v[:n], T=[v[n+j*n:n+(j+1)*n] for j in range(a)])

def counts(key, answer):
    return dict(names=sum(x==y for x,y in zip(key['q'],answer['key']['q'])),
                moves=sum(x==y for x,y in zip(key['T'],answer['key']['T'])),
                wrong_move_letters=[j for j,(x,y) in enumerate(zip(key['T'],answer['key']['T'])) if x!=y])

def metrics(p, answer, out):
    key=out['key']; text=out['plaintext']; assert legal(key,p['n'],p['a'])
    correct=sum(x==y for rr,tt in zip(answer['plaintext'],text) for x,y in zip(rr,tt))
    cert=certificate(p,key,text)
    if cert: assert physical(text,key,p['n'])==p['ciphertext']
    return dict(correct=correct, certificate=cert, success=correct>=1007 and cert,
                residual_equivalence=cert, **counts(key,answer))

TABLES={}
def tables():
    global np
    import numpy as np
    for lang in ('en','fi'):
        with np.load(G/f'lm_{lang}.npz') as z: TABLES[lang]={k:z[k] for k in z.files}
defs(ROOT/'scripts/tt1315_audit.py', {'score','replay'})

def native(p,key,tag,seconds=0,seed=1324001):
    stem=G/'outputs'/tag
    native_input(p,str(stem)+'.in'); keyfile(str(stem)+'.warm',key)
    took=call([G/'search',str(stem)+'.in',G/f'lm_{p["language"]}.bin',
               str(stem)+'.out',seconds,seed,str(stem)+'.warm'],tag,max(30,seconds+5))
    dump('SEAL_'+tag,dict(output=pin(str(stem)+'.out'),sealed_utc=utc()))
    out=parse(str(stem)+'.out'); pr=replay(p,out['key'])
    for f in ('plaintext','reader_hits','crib_hits'): assert pr[f]==out[f],f
    for f in ('objective','lm'): assert abs(pr[f]-out[f])<1e-7,f
    out.update(certificate=certificate(p,out['key'],out['plaintext']),seconds=took)
    write(str(stem)+'.json',out)
    return out

def beam(p,key,tag,width=256):
    stem=G/'outputs'/tag
    beam_input(p,str(stem)+'.in')
    # No inherited names reach the beam. cap=0 means decode once, no move search.
    keyfile(str(stem)+'.warm',dict(q=list(range(p['n'])),T=key['T']))
    took=call([G/'beam',str(stem)+'.in',G/f'lm_{p["language"]}.bin',
               str(stem)+'.out',0,width,1324001,str(stem)+'.warm',8],tag,300)
    dump('SEAL_'+tag,dict(output=pin(str(stem)+'.out'),sealed_utc=utc()))
    out=beam_parse(str(stem)+'.out');assert out['key']['T']==key['T']
    out['wall_seconds']=took
    write(str(stem)+'.json',out)
    return out

def conflict(p,out):
    """Independently reconstruct the beam's unique all-known prefix conflict."""
    n=p['n']; T=out['key']['T']; decks=[list(range(n)) for _ in p['ciphertext']]
    names={}; glyphs={}; events=[]
    for t in range(max(map(len,p['ciphertext']))):
        for b,ct in enumerate(p['ciphertext']):
            if t>=len(ct): continue
            x=p['crib'][b][t]
            if x is None:
                return dict(kind='BRANCHING_SUFFIX',depth=out['depth'],
                            next_event=events[out['depth']] if out['depth']<len(events) else None)
            y=ct[t]; card=decks[b][p['readers'][x]]
            now=dict(body=b,clock=t,letter=x,origin_card=card,glyph=y)
            bad=names.get(card) or glyphs.get(y)
            if (card in names and names[card]['glyph']!=y) or (y in glyphs and glyphs[y]['origin_card']!=card):
                assert len(events)==out['depth']
                return dict(kind='FORCED_NAMING_CONTRADICTION',depth=len(events),
                            event=now,earlier=bad,all_prior_letters_supplied=True,
                            no_names_can_satisfy_these_fixed_moves=True,
                            correct_prefix_required=True)
            names[card]=now;glyphs[y]=now;events.append(now)
            decks[b]=[decks[b][(v+1)%n] for v in T[x]]
    return dict(kind='COMPLETE',depth=out['depth'])
