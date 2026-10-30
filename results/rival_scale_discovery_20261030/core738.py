"""Synthetic rival audit. No target loaders. One numerical thread."""
import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import copy, datetime, hashlib, itertools, json, math, random, time
from pathlib import Path
from scipy.optimize import linear_sum_assignment
ROOT=Path(__file__).resolve().parent
os.environ['TMPDIR']=str(ROOT/'generated/tmp')
def save(name,x):
    p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_name(p.name+'.tmp')
    tmp.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n');tmp.replace(p)
def read(name):return json.loads((ROOT/name).read_text())
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def clock(stage):
    s=read('START.json');e=time.monotonic()-s['monotonic']
    r=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=e,remaining_seconds=s['cap_seconds']-e)
    with (ROOT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
    if e>=s['cap_seconds']:raise TimeoutError('738 hard limit')
    return r
def inv(p):
    q=[0]*len(p)
    for i,v in enumerate(p):q[v]=i
    return q
def compose(p,q):return [p[x] for x in q]
def encode(k,text,wrong_timing=False):
    out=[]
    for body in text:
        d=k['deck'].copy();row=[]
        for a in body:
            if wrong_timing:d=compose(d,k['actions'][a])
            row.append(d[k['read'][a]])
            if not wrong_timing:d=compose(d,k['actions'][a])
        out.append(row)
    return out
def physical(k,text):
    """Independent moving-card positions, not deck gather."""
    n=k['n'];pos0=inv(k['deck']);inverse=[inv(u) for u in k['actions']];out=[]
    for body in text:
        pos=pos0.copy();row=[]
        for a in body:
            row.append(next(card for card,site in enumerate(pos) if site==k['read'][a]))
            u=inverse[a]
            for card in range(n):pos[card]=u[pos[card]]
        out.append(row)
    return out
def legal(k):
    n=k['n'];A=k['a'];R=k['read'];F=set(k['F'])
    if len(R)!=A or len(set(R))!=A or not set(R)<=F:return False
    if sorted(k['deck'])!=list(range(n)) or sorted(k['S'])!=list(range(n)):return False
    for a,u in enumerate(k['actions']):
        if len(k['pairs'][a])!=k['m']:return False
        z=k['S'].copy()
        for x,y in k['pairs'][a]:
            if not 0<=x<n or not 0<=y<n or x==y:return False
            z[x],z[y]=z[y],z[x]
        if z!=u or R[a] in [u[r] for r in R]:return False
    return True
def canon(seq):
    d={};return [d.setdefault(x,len(d)) for x in seq]
def split(flat,lens):
    out=[];at=0
    for n in lens:out.append(list(flat[at:at+n]));at+=n
    assert at==len(flat);return out
def alignment(truth,other,A):
    matrix=[[0]*A for _ in range(A)]
    for x,y in zip(truth,other):matrix[x][y]+=1
    i,j=linear_sum_assignment(matrix,maximize=True);pm=[0]*A
    for x,y in zip(i,j):pm[int(y)]=int(x)
    return len(truth)-sum(matrix[x][y] for x,y in zip(i,j)),pm
def metric(truth,other,A):
    x=[v for b in truth for v in b];y=[v for b in other for v in b];d,pm=alignment(x,y,A)
    cells=[[b,t] for b,row in enumerate(truth) for t,v in enumerate(row) if v!=pm[other[b][t]]]
    nodes={}
    for b,t in cells:
        # A source prefix identifies an opening-tree node, even after earlier forks.
        node=(t,tuple(truth[b][:t+1]));nodes.setdefault(node,[]).append(b)
    return dict(changed=d,G=(len(x)-d)/len(x),correct=len(x)-d,total=len(x),cells=cells,
        clocks=sorted({t for b,t in cells}),clock_counts={str(t):sum(s==t for b,s in cells) for t in sorted({t for b,t in cells})},
        shared_all=sum(t<2 for b,t in cells),beyond_root=any(t!=0 for b,t in cells),
        opening_nodes=[dict(clock=t,prefix=list(p),bodies=bs,multiplicity=len(bs)) for (t,p),bs in nodes.items()],naming=pm)
def gate(correct,total):return 50*correct>=49*total

def symmetry(k,pair):
    """Find a full involutory colored-action automorphism, or prove none.

    Propagation enforces H U_a = U_sigma(a) H and H^2=1.
    Unreached orbits are completed by exhaustive image branching; first legal
    completion suffices because the text transformation depends only on sigma.
    """
    n,A=k['n'],k['a'];p,q=pair;sig=list(range(A));sig[p],sig[q]=q,p
    R=k['read'];F=set(k['F']);U=k['actions'];V=[inv(u) for u in U]
    def extend(h,seeds):
        h=h.copy();todo=list(seeds)
        while todo:
            x,y=todo.pop()
            if (x in F)!=(y in F):return None
            if h[x]>=0:
                if h[x]!=y:return None
                continue
            if h[y]>=0 and h[y]!=x:return None
            h[x]=y;todo.append((y,x))
            for a in range(A):
                todo.append((U[a][x],U[sig[a]][y]))
                todo.append((V[a][x],V[sig[a]][y]))
        return h
    h=extend([-1]*n,[(R[a],R[sig[a]]) for a in range(A)])
    if h is None:return None
    def finish(h):
        if -1 not in h:return h
        x=h.index(-1)
        # Identity first on unobserved orbits. All branches remain exact.
        for y in [x]+[v for v in range(n) if v!=x and h[v]<0 and (v in F)==(x in F)]:
            z=extend(h,[(x,y)])
            if z is not None:
                ans=finish(z)
                if ans is not None:return ans
        return None
    return finish(h)
def twist(k,text,pair,h):
    p,q=pair;sig=list(range(k['a']));sig[p],sig[q]=q,p
    alt=[[sig[a] if t%2 else a for t,a in enumerate(body)] for body in text]
    kk=copy.deepcopy(k);kk['S']=compose(k['S'],h)
    kk['actions']=[compose(u,h) for u in k['actions']]
    kk['pairs']=[[[h[x],h[y]] for x,y in row] for row in k['pairs']]
    return kk,alt
def root_rivals(k,text):
    a=text[0][0];assert all(b[0]==a for b in text)
    v=inv(k['actions'][a])[k['read'][a]];out=[]
    for b in range(k['a']):
        if b==a or inv(k['actions'][b])[k['read'][b]]!=v:continue
        kk=copy.deepcopy(k);kk['deck']=compose(k['deck'],compose(k['actions'][a],inv(k['actions'][b])))
        pt=[row.copy() for row in text]
        for row in pt:row[0]=b
        out.append((b,kk,pt))
    return out
def find(k,text):
    assert legal(k);ct=encode(k,text);out=[]
    for b,kk,pt in root_rivals(k,text):
        assert legal(kk) and physical(kk,pt)==ct
        out.append(dict(kind='ROOT',letter=b,key=kk,plaintext=pt,**metric(text,pt,k['a'])))
    for pair in itertools.combinations(range(k['a']),2):
        h=symmetry(k,pair)
        if h is None:continue
        kk,pt=twist(k,text,pair,h);m=metric(text,pt,k['a'])
        assert legal(kk) and physical(kk,pt)==ct
        if m['changed']:out.append(dict(kind='PERIOD_TWO',pair=list(pair),H=h,key=kk,plaintext=pt,**m))
    return out
def constructed(n=83,A=27,m=1):
    R=list(range(A));S=list(range(n));pairs=[]
    # Reader pair0/1 shares an outside partner; all other letters are H fixed.
    for a in range(A):
        ps=[[a,A]]
        # Add identical cancelling pairs to retain the requested odd recipe size.
        for _ in range((m-1)//2):ps.extend([[A+1,A+2],[A+1,A+2]])
        pairs.append(ps)
    U=[]
    for ps in pairs:
        z=S.copy()
        for x,y in ps:z[x],z[y]=z[y],z[x]
        U.append(z)
    return dict(n=n,a=A,m=m,deck=list(range(n)),S=S,read=R,F=R,pairs=pairs,actions=U)

VERDICTS=['FAILED_CONTROL','FINDER_WEAK','RIVAL_OVER_BUDGET','RIVAL_WITHIN_BUDGET','CONTROL_LAW_ONLY','NO_N83_RIVAL']
def finalize(data):
    if not data['controls']:return VERDICTS[0]
    if not data['finder_power']:return VERDICTS[1]
    p=[x for r in data['rows'] if r['law']=='K0_661' for x in r['rivals'] if x['beyond_root']]
    e=[x for r in data['rows'] if r['law']=='EXT_613' for x in r['rivals'] if x['beyond_root']]
    if any(x['changed']>20 for x in p):return VERDICTS[2]
    if p:return VERDICTS[3]
    if e:return VERDICTS[4]
    return VERDICTS[5]
def stage4_label(rows,n9):
    good=sum(r.get('best_G',0)>=.98 for r in rows)
    if len(rows)!=8:return 'NOT_RUN' if not rows else 'MIXED'
    import statistics
    shares=[r['after_useful_share'] for r in n9 if r.get('after_useful_share') is not None]
    if good>=6 and shares and statistics.median(shares)>.5:return 'COST_IN_CERTIFICATION'
    if good>=6:return 'FIRST_CLASS_USEFUL'
    if good<=2:return 'DISCOVERY_CAPPED'
    return 'MIXED'
def render(rows):
    return '|Fixture|Verdict|\n|---|---|\n'+''.join('|'+r['id']+'|'+finalize(r['data'])+'|\n' for r in rows)
