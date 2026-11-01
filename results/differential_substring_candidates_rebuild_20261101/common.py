"""Shared schema and literal recipes. No decoder physics in this module."""
import os,sys,json,hashlib,signal,faulthandler,time
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]; G=ROOT/'generated'
def entry():
    print('ENTRY859',flush=True); faulthandler.enable(); signal.alarm(0)
    for t in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF): signal.setitimer(t,0)
    for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'): os.environ[k]='1'
    os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),UV_THREADPOOL_SIZE='1')
def utc(): return datetime.now(timezone.utc).isoformat()
def blob(x): return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n'
def save(p,x): Path(p).write_text(blob(x))
def load(p): return json.loads(Path(p).read_bytes())
def sha(b): return hashlib.sha256(b).hexdigest()
def parse(b):
    # json.loads consumes the ENTIRE document; trailing non-whitespace is an error.
    return json.loads(b)
def dfa(A,g):
    if g=='FREE': return [[0]*A],[0]
    if g=='NOZERO': return [[1]+[0]*(A-1),[1]*A],[0]
    if g=='NOEQUAL':
        dead=A+1
        return [list(range(1,A+1))]+[[dead if a==p else a+1 for a in range(A)] for p in range(A)]+[[dead]*A],list(range(A+1))
    if g=='STARTZERO': return [[1]+[2]*(A-1),[1]*A,[2]*A],[0,1]
    raise ValueError(g)
def query(N,A,name,g,wire,p0=0,I=None,F=None,ident=''):
    table,end=dfa(A,g)
    return dict(id=ident,N=N,A=A,rho=[q if name==0 else (q**3+7)%N for q in range(N)],dfa=table,I=[[s,0] for s in range(A)] if I is None else I,F=end if F is None else F,p0=p0,wire=wire)
def words(A,L):
    import itertools
    for n in range(L+1):
        for w in itertools.product(range(A),repeat=n): yield list(w)
def recipes():
    for N,A in ((5,3),(83,27),(83,30)):
        for name in range(2):
            for g in ('FREE','NOZERO','NOEQUAL','STARTZERO'):
                bank=words(3,3) if N==5 else ([],[0],[1],[0,1],[A-1,0,1],[0,0,1,0])
                for j,b in enumerate(bank): yield (N,A,name,g,b,f'{N}/{A}/{name}/{g}/{j}')
def group(paths):
    groups={}
    for i,p in enumerate(paths):
        if p['accept']: groups.setdefault(tuple(p['source']),[]).append(i)
    return [dict(word=list(w),paths=ix) for w,ix in sorted(groups.items())]
def observe(paths,groups):
    # Total joins: never infer, repair, or discard an inconsistent group.
    diagnostics=[]; certificates=[]; covered=set()
    for gi,g in enumerate(groups):
        matches=[]
        for pi in g.get('paths',[]):
            if not isinstance(pi,int) or not 0<=pi<len(paths): diagnostics.append(['missing_path',gi,pi]); continue
            p=paths[pi]
            if p.get('source')!=g.get('word') or not p.get('accept'): diagnostics.append(['inconsistent_join',gi,pi])
            else: matches.append(pi); covered.add(pi)
        if not matches: diagnostics.append(['empty_join',gi])
        certificates.append(matches[0] if matches else None)
    for pi,p in enumerate(paths):
        if p.get('accept') and pi not in covered: diagnostics.append(['ungrouped_path',pi])
    kind='NONE' if not groups else 'UNIQUE' if len(groups)==1 else 'AMBIGUOUS'
    return dict(kind=kind,distinct_sources=len(groups),state_multiplicity=sum(len(g.get('paths',[])) for g in groups),diagnostics=diagnostics,certificate=certificates[:2])
def decide(obs,complete):
    return 'INCOMPLETE' if not complete else 'INVALID_REPORT' if obs['diagnostics'] else obs['kind']
def assembly(rows,complete=True,cap=None):
    for r in rows:
        r['observer']=observe(r['paths'],r['groups']); r['decision']=decide(r['observer'],complete)
    return dict(protocol='859-DIFF-v1',complete=complete,cap=cap,rows=rows,summary=dict(rows=len(rows),distinct_sources=sum(len(r['groups']) for r in rows)))
