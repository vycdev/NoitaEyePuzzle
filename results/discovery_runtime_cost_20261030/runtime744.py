"""Owned clocks, exclusive layer timing, seals, physical replay and audit labels."""
import datetime,hashlib,itertools,json,os,resource,time
from contextlib import contextmanager
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PYTHON='/Users/vycdev/eyeloop/venv/bin/python'
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[name]='1'
os.environ['TMPDIR']=str(ROOT/'generated/tmp');os.environ['PYTHONDONTWRITEBYTECODE']='1'
def save(name,x):
    p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True)
    tmp=ROOT/'generated/tmp'/('atomic_'+p.name);tmp.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n');tmp.replace(p)
def read(n):return json.loads((ROOT/n).read_text())
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def clock(stage):
    s=read('START.json');e=time.monotonic()-s['monotonic']
    row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=e,remaining_seconds=14400-e)
    with (ROOT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    assert e<14400;return row
def canon(xs):
    names={};return tuple(names.setdefault(x,len(names)) for x in xs)
def canonical(out):
    return dict(complete=out['complete'],classes=sorted([dict(plaintext=list(r['plaintext']),source=str(Fraction(r['source']))) for r in out['classes']],key=lambda x:x['plaintext']))
def reference(tag):
    x=read(f'generated/references/{tag}.json');return x.get('catalogue',canonical(x) if 'classes' in x else None)
def calibration():
    out={}
    for name,fn in [('python',lambda:pycal()),('native',lambda:nativecal())]:
        w=time.monotonic();c=time.process_time();value=fn();out[name]=dict(wall=time.monotonic()-w,cpu=time.process_time()-c,value=value)
    return out
def pycal():
    x=744000000
    for i in range(800000):x=(1664525*x+1013904223)&0xffffffff
    return x
def nativecal():
    b=b'\x74'*33554432
    h=None
    for i in range(8):h=hashlib.sha256(b).hexdigest()
    return h
class Meter:
    def __init__(self):self.layers={};self.stack=[];self.last=(time.monotonic(),time.process_time())
    def tick(self):
        now=(time.monotonic(),time.process_time())
        if self.stack:
            d=self.layers.setdefault(self.stack[-1],dict(wall=0.,cpu=0.));d['wall']+=now[0]-self.last[0];d['cpu']+=now[1]-self.last[1]
        self.last=now
    @contextmanager
    def layer(self,name):
        self.tick();self.stack.append(name)
        try:yield
        finally:self.tick();self.stack.pop()
    def wrap(self,fn,name):
        def wrapped(*a,**kw):
            with self.layer(name):return fn(*a,**kw)
        return wrapped

def physical(key,text):
    # Moving cards: update each card's site with U inverse. No deck-gather code.
    n=key['n'];out=[]
    inverse=[]
    for action in key['actions']:
        inv=[0]*n
        for site,dest in enumerate(action):inv[dest]=site
        inverse.append(inv)
    for body in text:
        pos=[0]*n
        for site,card in enumerate(key['deck']):pos[card]=site
        row=[]
        for token in body:
            row.append(pos.index(key['read'][token]));pos=[inverse[token][site] for site in pos]
        out.append(row)
    return out

def aligned_correct(truth,other,A):
    assert len(truth)==len(other)
    return max(sum(x==perm[y] for x,y in zip(truth,other)) for perm in itertools.permutations(range(A)))
def gate(correct,total):return 50*correct>=49*total

def cause(ratio,wall,cal):
    if ratio>=3:return 'CODE_PATH'
    if ratio<1.5 and (wall>=3*12.8 or cal>=1.5):return 'LOAD_OR_CORE'
    if ratio<1.5 and wall<2*12.8:return 'NOT_REPRODUCED'
    return 'MIXED'
def discovery(rows,n9,ran=True,n9stop=False):
    if n9stop:return 'DISCOVERY_CAPPED_AT_N9'
    if not ran:return 'NOT_RUN'
    import statistics
    good=sum(any(gate(v['correct'],v['total']) for v in r.get('grades',[])) for r in rows)
    shares=[r['after_useful_share'] for r in n9 if r.get('after_useful_share') is not None]
    if good>=6 and shares and statistics.median(shares)>.5:return 'COST_IN_CERTIFICATION'
    if good>=6:return 'FIRST_CLASS_USEFUL'
    if good<=2:return 'DISCOVERY_CAPPED'
    return 'MIXED'

def finalize(x):
    return dict(cause=cause(x['ratio'],x['wall'],x['calibration']),discovery=discovery(x['rows'],x['n9'],x['ran'],x['n9stop']),weights=0)
def render_final(rows):
    return '|Fixture|Cause|Discovery|\n|---|---|---|\n'+''.join(f"|{r['id']}|{finalize(r['data'])['cause']}|{finalize(r['data'])['discovery']}|\n" for r in rows)
def validate_final(x):
    y=finalize(x);assert y['cause'] in ['CODE_PATH','LOAD_OR_CORE','NOT_REPRODUCED','MIXED'];assert y['discovery'] in ['COST_IN_CERTIFICATION','FIRST_CLASS_USEFUL','DISCOVERY_CAPPED','MIXED','NOT_RUN','DISCOVERY_CAPPED_AT_N9'];assert y['weights']==0;return y

def legal_key(key,p):
    """Exact legality for the packet's declared F size, including saved732 F=A."""
    n,A,m=p['n'],p['a'],p['m'];sites=list(range(n));R=key['read'];F=key['F']
    if (key['n'],key['a'],key['m'])!=(n,A,m):return False
    if len(R)!=A or len(set(R))!=A or len(F)!=p['f'] or len(set(F))!=p['f'] or not set(R)<=set(F)<=set(sites):return False
    if sorted(key['deck'])!=sites or sorted(key['S'])!=sites:return False
    if len(key['actions'])!=A or len(key['pairs'])!=A:return False
    for j,(u,pairs) in enumerate(zip(key['actions'],key['pairs'])):
        if len(pairs)!=m:return False
        v=key['S'].copy()
        for pair in pairs:
            if len(pair)!=2:return False
            x,y=pair
            if x==y or not(0<=x<n and 0<=y<n):return False
            v[x],v[y]=v[y],v[x]
        if v!=u or R[j] in [u[r] for r in R]:return False
    return True
