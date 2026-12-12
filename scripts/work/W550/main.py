"""Run from root with python3 -B scripts/work/W550/main.py."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import hashlib, json, math, random, statistics, sys, time
sys.path[:0] = ['scripts/work/W536','scripts']
import screen, replay
from lag4_isomorph_precision import EulerSampler

OUT = Path('results/work/W550')
names = screen.NAMES

def rng(arm, case):
    return random.Random(int.from_bytes(hashlib.sha256(f'W550|{arm}|{case}'.encode()).digest(),'big'))

def load():
    x,h,_ = screen.load()
    assert replay.physical()[:2] == (x,h)
    assert legal(x)
    return x,h,list(screen.runs(x,h))

def legal(x):
    return all(m[0]==66 and all(a!=b for a,b in zip(m,m[1:])) for m in x)

def sweep(s):
    # At a close, older live starts enclose this arc, younger ones cross.
    last={a:i for i,a in enumerate(s)}
    active={}
    n=c=0
    for i,a in enumerate(s):
        if a in active:
            start=active.pop(a)
            older=sum(j<start for j in active.values())
            n+=older
            c+=len(active)-older
        if i!=last[a]:
            active[a]=i
    assert not active
    return n,c

def quad(s):
    positions=defaultdict(list)
    for i,v in enumerate(s):
        positions[v].append(i)
    arcs=sorted((i,j,a) for a,P in positions.items() for i,j in zip(P,P[1:]))
    n=c=0
    for (i,k,a),(j,l,b) in combinations(arcs,2):
        if a==b: continue
        if i<j<l<k: n+=1
        if i<j<k<l: c+=1
    return n,c

def score(n,c):
    return (n-c)/(n+c) if n+c else None

def exact(s):
    edges=Counter(zip(s,s[1:]))
    adj={a:sorted(set(v for u,v in edges if u==a)) for a in s}
    def visit(p):
        if len(p)==len(s):
            assert p[-1]==s[-1]
            yield tuple(p)
            return
        a=p[-1]
        for b in adj[a]:
            if edges[a,b]:
                edges[a,b]-=1
                yield from visit(p+[b])
                edges[a,b]+=1
    return list(visit([s[0]]))

def plant(x,runs,arm,case):
    r=rng(arm,case)
    y=[m[:] for m in x]
    for p,a,b in runs:
        k=(b-a-1)//12
        avoid={x[p][a-1]} | set(x[p][b:b+1])
        pool=sorted(set(range(83))-avoid)
        hub=r.choice(pool)
        pool.remove(hub)
        r.shuffle(pool)
        leaves=[]
        for _ in range(k):
            tri=[pool.pop() for _ in range(3)]
            leaves+=tri+tri[::-1]
        if arm=='neg': r.shuffle(leaves)
        wall=[hub] if k else []
        for v in leaves: wall.extend((v,hub))
        y[p][a:b]=wall+pool[:b-a-len(wall)]
    assert legal(y)
    return y

def n_sampler(x,runs):
    prepared=[]
    for p,m in enumerate(x):
        intervals=[(a,b) for j,a,b in runs if p==j]
        where=[i for a,b in intervals for i in range(a,b)]
        vals=[m[i] for i in where]
        hub,k=Counter(vals).most_common(1)[0]
        other=[v for v in vals if v!=hub]
        # Number of legal ways to put j hubs in where[i:] ignoring fixed neighbors.
        L=len(where)
        nxt=[i+1+int(i+1<L and where[i+1]==a+1) for i,a in enumerate(where)]
        ways=[[1]+[0]*k for _ in range(L+1)]
        for i in reversed(range(L)):
            for j in range(1,k+1):
                ways[i][j]=ways[i+1][j]+ways[nxt[i]][j-1]
        assert ways[0][k]
        prepared.append((m,intervals,where,vals,hub,k,other,nxt,ways))
    def draw(r):
        out=[]
        for m,intervals,where,vals,hub,k,other,nxt,ways in prepared:
            y=m[:]
            while True:
                if k*5>len(vals):
                    v=other[:]
                    r.shuffle(v)
                    i,j=0,k
                    while j:
                        if r.randrange(ways[i][j]) < ways[nxt[i]][j-1]:
                            v.insert(i,hub)
                            j-=1
                            i=nxt[i]
                        else:
                            i+=1
                else:
                    v=vals[:]
                    r.shuffle(v)
                for i,t in zip(where,v): y[i]=t
                if all(t!=u for t,u in zip(y,y[1:])): break
            assert Counter(y)==Counter(m)
            out.extend(tuple(y[a:b]) for a,b in intervals)
        return out
    return draw

def infer(t,values):
    if t is None or None in values:
        return {'empty':values.count(None),'p':None,'delta':None}
    m=statistics.fmean(values)
    return dict(mean=m,sd=statistics.pstdev(values),delta=t-m,
                lo=min(values),hi=max(values),ties=values.count(t),
                p=(1+sum(v>=t for v in values))/(1+len(values)))

def decision(tables):
    if any(v['p'] is None for v in tables): return None
    a,b=sorted(v['p'] for v in tables)
    return a<=.025 and b<=.05 and min(v['delta'] for v in tables)>0

def test(x,runs,arm,case,B):
    obs=[tuple(x[p][a:b]) for p,a,b in runs]
    samplers=[EulerSampler(s) for s in obs]
    gen=n_sampler(x,runs)
    eye=arm=='eye'
    totals=Counter()
    def stats(seqs):
        nc=[]
        for s in seqs:
            v=sweep(s)
            assert quad(s)==v
            nc.append(v)
        n,c=map(sum,zip(*nc))
        totals['runs']+=len(seqs)
        return (n,c),nc
    def loo(v):
        return [score(*(sum(t[k] for t,r in zip(v,runs) if r[0]!=p)
                         for k in (0,1))) for p in range(9)]
    total,local=stats(obs)
    t=score(*total)
    res=dict(nc=total,S=t)
    if eye:
        res['runs']=[dict(panel=names[p],start=a,end=b,nc=z) for (p,a,b),z in zip(runs,local)]
    for kind in ['N','D']:
        values=[]
        unique=set()
        cells=[set() for _ in runs]
        drops=[]
        hist=Counter()
        for j in range(B):
            r=rng(f'{arm}.{case}.{kind}',j)
            w=gen(r) if kind=='N' else [tuple(o.draw(r)) for o in samplers]
            (n,c),nc=stats(w)
            values.append(score(n,c))
            if eye:
                unique.add(tuple(w))
                for u,v in zip(cells,w): u.add(v)
                drops.append(loo(nc))
                hist[n,c]+=1
        z=res[kind]=infer(t,values)
        if eye:
            z.update(distinct=len(unique),nonidentity=len(unique-{tuple(obs)}),
                     loo={name:infer(v,list(col)) for name,v,col in zip(names,loo(local),zip(*drops))},
                     hist=[[a,b,v] for (a,b),v in sorted(hist.items())])
            for i,(u,s) in enumerate(zip(cells,obs)):
                row=res['runs'][i]
                row[kind]=dict(distinct=len(u),nonidentity=len(u-{s}),
                               variable_sites=sum(len(set(col))>1 for col in zip(*u)))
                if kind=='D' and len(s)<=10:
                    paths=exact(s)
                    assert u<=set(paths)
                    row['exact']=[dict(path=v,nc=quad(v),S=score(*quad(v))) for v in paths]
    res['call']=decision([res['N'],res['D']])
    res['checked']=totals['runs']
    return res

if __name__=='__main__':
    start=time.monotonic()
    x,h,runs=load()
    out={}
    for arm in ['pos','neg','eye']:
        if arm=='eye':
            out[arm]=test(x,runs,arm,0,999)
            print({k:v if k not in ('D','N') else {a:b for a,b in v.items() if a not in ('hist','loo')}
                   for k,v in out[arm].items() if k!='runs'})
        else:
            out[arm]=[test(plant(x,runs,arm,i),runs,arm,i,199) for i in range(24)]
            print(arm,Counter(z['call'] for z in out[arm]),flush=True)
        out['seconds']=time.monotonic()-start
        (OUT/'main.json').write_text(json.dumps(out,indent=1)+'\n')
        print(out['seconds'],flush=True)
