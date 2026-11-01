"""Shared literal recipes, schema and entire parser; no shared decoder kernels."""
import os, sys, signal, faulthandler, json, hashlib, time
from pathlib import Path
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
G=ROOT/'generated'
GRAMMARS=('FREE','NOZERO','NOEQUAL','STARTZERO')
STREAMS=('query','candidate','physical','observer','decision','report','parsed','consumer')
CAPS=dict(occ=400000,coord=32000000,transitions=2000000,grammar=3000000,
          pairs=200000,incidences=1200000,parser=32000000,bytes=1000000000)
CAT=dict(occ=23008,coord=1600000,transitions=100000,grammar=150000,
         pairs=10000,incidences=50000,parser=1500000,bytes=30000000)
SMALL=dict(occ=12000,coord=3000000,transitions=200000,grammar=100000,
           pairs=20000,incidences=100000,parser=3000000,bytes=60000000)
ORACLE=dict(occ=1920,coord=200000,transitions=10000,grammar=10000,
            pairs=0,incidences=10000,parser=100000,bytes=5000000)
DELIVERY=dict(occ=5000,coord=1000000,transitions=100000,grammar=100000,
              pairs=10000,incidences=100000,parser=1000000,bytes=100000000)
COMPARE=dict(occ=0,coord=500000,transitions=0,grammar=0,pairs=0,
             incidences=0,parser=1000000,bytes=60000000)

def entry():
    faulthandler.enable()
    signal.alarm(0)
    for k in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF):
        signal.setitimer(k,0)
    for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
        os.environ[k]='1'
    for k,p in [('TMPDIR',G/'tmp'),('XDG_CACHE_HOME',G/'cache')]:
        p.mkdir(parents=True,exist_ok=True); os.environ[k]=str(p)
    print('ENTRY856',os.getpid(),flush=True)

def utc(): return datetime.now(timezone.utc).isoformat()
def blob(x): return json.dumps(x,sort_keys=True,separators=(',',':'))+'\n'
def sha(b): return hashlib.sha256(b).hexdigest()
def save(p,x): Path(p).write_text(blob(x))
def load(p): return json.loads(Path(p).read_text())
class Meter:
    def __init__(self): self.d={k:0 for k in CAPS}
    def add(self,**kw):
        for k,v in kw.items(): self.d[k]+=v
    def tree(self,x):
        self.add(parser=1)
        if isinstance(x,dict):
            for v in x.values(): self.tree(v)
        elif isinstance(x,(list,tuple)):
            for v in x: self.tree(v)
        elif isinstance(x,(int,float)): self.add(coord=1)
    def encode(self,x):
        self.tree(x); raw=blob(x).encode(); self.add(bytes=len(raw)); return raw
    def parse(self,raw):
        self.add(bytes=len(raw)); text=raw.decode('utf-8')
        obj,end=json.JSONDecoder().raw_decode(text)
        if text[end:].strip(): raise ValueError('TRAILING_REPORT')
        self.tree(obj); return obj

def rho(N,name): return [q if name==0 else (q**3+7)%N for q in range(N)]
def dfa(A,g):
    # All machines COMPLETE. Last state dead where present, nonaccepting.
    if g=='FREE': return [[0]*A],0,[0]
    if g=='NOZERO': return [[1 if a==0 else 0 for a in range(A)],[1]*A],0,[0]
    if g=='NOEQUAL':
        dead=A+1
        return [[a+1 for a in range(A)]]+[[dead if a==p else a+1 for a in range(A)] for p in range(A)]+[[dead]*A],0,list(range(A+1))
    if g=='STARTZERO': return [[1 if a==0 else 2 for a in range(A)],[1]*A,[2]*A],0,[0,1]
    raise ValueError(g)

def query(qid,N,A,name,g,b,m,I=None,F=None,p0=0,wire=None):
    tab,start,ends=dfa(A,g)
    m.add(occ=2,coord=4*len(b)+N+A*len(tab),transitions=len(b),grammar=A*len(tab))
    p=p0; w=[]; names=rho(N,name)
    for v in b: p=(p+1+v)%N; w.append(names[p])
    return dict(id=qid,N=N,A=A,name=name,rho=names,grammar=g,dfa=tab,p0=p0,b=list(b),wire=w if wire is None else wire,
                I=sorted([list(x) for x in ([(s,start) for s in range(A)] if I is None else I)]),F=ends if F is None else F)

def catalogue(m):
    # A literal radix recipe; no candidate-source oracle here.
    import itertools
    out=[]
    for N,A in ((5,3),(83,27),(83,30)):
        words=[list(w) for n in range(4) for w in itertools.product(range(3),repeat=n)] if N==5 else [[],[0],[1],[0,1],[A-1,0,1],[0,0,1,0]]
        for name in (0,1):
            for g in GRAMMARS:
                for j,b in enumerate(words): out.append(query(f'{N}:{A}:{name}:{g}:{j}',N,A,name,g,b,m))
    assert len(out)==416
    return out

def grouping(paths,m):
    out={}
    for path in paths:
        m.add(incidences=1,coord=len(path['source'])+2)
        if path['accepted']: out.setdefault(tuple(path['source']),[]).append(path['initial'])
    return [dict(source=list(w),initial=sorted(v)) for w,v in sorted(out.items())]

def observe(row,m):
    groups=row['candidates']; p=row['paths']; k=len(groups)
    witness=None
    if k>1:
        # One checkable full-path pair; never pretend a pair census.
        a=next(x for x in p if x['accepted'] and x['source']==groups[0]['source'])
        b=next(x for x in p if x['accepted'] and x['source']==groups[1]['source'])
        witness=[p.index(a),p.index(b)]; m.add(pairs=1,coord=2)
    return dict(id=row['query']['id'],valid=row['valid'],distinct=k,
                initial_multiplicity=sum(len(x['initial']) for x in groups),
                rejected=sum(not x['accepted'] for x in p),ambiguity=witness)

def decide(obs): return 'NONE' if obs['distinct']==0 else ('UNIQUE' if obs['distinct']==1 else 'AMBIGUOUS')
def summary(observers):
    out={}
    for o in observers:
        key=str(o['distinct']); out[key]=out.get(key,0)+1
    return dict(rows=len(observers),histogram=out,initial_multiplicity=sum(o['initial_multiplicity'] for o in observers))

def assemble(rows,m,status='COMPLETE',expected=416):
    observers=[observe(r,m) for r in rows]
    decisions=[dict(id=o['id'],verdict=decide(o)) for o in observers]
    return dict(schema='diff-candidates-856-v1',status=status,expected=expected,
                rows=rows,observer=observers,decision=decisions,summary=summary(observers))

def streams(report,parsed,consumer):
    return dict(query=[r['query'] for r in report['rows']],
                candidate=[dict(id=r['query']['id'],valid=r['valid'],candidates=r['candidates']) for r in report['rows']],
                physical=[dict(id=r['query']['id'],paths=r['paths']) for r in report['rows']],
                observer=report['observer'],decision=report['decision'],report=report,parsed=parsed,consumer=consumer)
