"""Follow-up 3. Necessary conditions on supplied ties, without any key search."""
from collections import Counter,defaultdict
from itertools import product,combinations,permutations
import json
import time
from functools import lru_cache

from model import CELLS,L,TMP,plan,save
from generate import label
from audit import ATLAS,unpack,kernel

POS=[1000*p+c for p in range(9) for c in range(1,L.LENS[p])]


def distance(f):
    # Every closed cycle of length d costs d-1. Close each path on itself.
    starts = set(f)-set(f.values())
    opened = set()
    for x in starts:
        while x in f:
            opened.add(x)
            x=f[x]
    left = set(f)-opened
    cycles=0
    while left:
        u=left.pop()
        v=f[u]
        while v!=u:
            left.remove(v)
            v=f[v]
        cycles+=1
    return len(f)-cycles


def forest(f):
    # Kruskal rank, including reverse-edge pairs and self-loops.
    roots={}
    for x,y in f.items():
        a,b=roots.get(x,x),roots.get(y,y)
        roots[x]=a
        roots[y]=b
        if a!=b:
            for t,v in roots.items():
                if v==b:
                    roots[t]=a
    return len(roots)-len(set(roots.values()))


def tiny():
    n=5
    universe=tuple(range(n))
    d={universe:0}
    seen=[universe]
    for a in seen:
        for i,j in combinations(range(n),2):
            b=list(a)
            b[i],b[j]=b[j],b[i]
            b=tuple(b)
            if b not in d:
                d[b]=d[a]+1
                seen.append(b)
    r={}
    for v,z in d.items():
        for mask in range(1<<n):
            f=tuple((i,v[i]) for i in range(n) if mask>>i&1)
            r[f]=min(z,r.get(f,n))
    for f,z in r.items():
        assert distance(dict(f))==forest(dict(f))==z
    return len(r)


def graph(m,k):
    adj=defaultdict(set)
    diff=set()
    def link(p,a,q,b,w):
        for i in range(w):
            x,y=p*1000+a+i,q*1000+b+i
            adj[x].add(y)
            adj[y].add(x)
    for row in ATLAS:
        (p,q)=[L.NAMES.index(n) for n in row['bodies']]
        (a,end),(b,_)=row['coordinates']
        link(p,a+1,q,b+1,end-a)
    for (p,q),s in L.SPRE.items():
        link(p,1,q,1,s)
        diff.add((p*1000+s+1,q*1000+s+1))
    for a,b in [(25+k[0],32),(33+k[1],49)]:
        link(0,a,1,a,b+1-a)
    for c in {25,24+k[0],33,32+k[1],50}:
        diff.add((c,1000+c))
    if m=='P':
        intervals=[(21+k[2],27),(29,31)]
        ends=[21,20+k[2],28,32]
    elif m=='one':
        intervals=[(21+k[2],42)]
        ends=[21,20+k[2]]
    else:
        intervals=[(25,27),(29,31),(35,35),(38,40),(42,42)]
        ends=[21,24,28,32,34,36,37,41]
    for a,b in intervals:
        link(6,a,8,a,b+1-a)
    for c in ends:
        diff.add((6000+c,8000+c))
    roots={}
    for u in POS:
        if u in roots:
            continue
        queue=[u]
        roots[u]=u
        for v in queue:
            for w in adj[v]:
                if w not in roots:
                    queue.append(w)
                    roots[w]=u
    edges={tuple(sorted((roots[x],roots[y]))) for x,y in diff}
    return roots,edges


@lru_cache(None)
def constraints(m,k):
    ids,_,req,_=plan(m,k)
    root,edges=graph(m,k)
    groups=defaultdict(list)
    for i in POS:
        p,c=divmod(i,1000)
        assert ids[p][c]==root[i]
        groups[root[i]].append(i)
    assert edges=={tuple(sorted([ids[q][c],ids[p][c]])) for q in req for p,c in req[q]}
    pairs={xy for g in groups.values() for xy in combinations(g,2)}
    runs=[]
    for x,y in sorted(pairs):
        if (x-1,y-1) in pairs:
            continue
        n=1
        while (x+n,y+n) in pairs:
            n+=1
        p,a=divmod(x,1000)
        q,b=divmod(y,1000)
        need=x+n in root and y+n in root and tuple(sorted([root[x+n],root[y+n]])) in edges
        runs.append((p,a,q,b,n,need))
    assert sum(t[4] for t in runs)==len(pairs)
    return runs,len(pairs)


def check(rows,m,k,both=False):
    runs,n=constraints(m,k)
    errors=[]
    moved={0:set(),6:set()}
    status={}
    for p,a,q,b,w,need in runs:
        left=rows[p][a:a+w]
        right=rows[q][b:b+w]
        f=dict(zip(left,right))
        g=dict(zip(right,left))
        ok=len(f)==len(g) and all(g[y]==x and f[x]==y for x,y in zip(left,right))
        if both:
            assert ok==(kernel(left)==kernel(right))
        ix=(p,a,q,b,w)
        if not ok:
            errors.append(('kernel',ix))
            continue
        if need and f.get(rows[p][a+w])==rows[q][b+w]:
            errors.append(('next',ix))
        if a==b and (p,q) in [(0,1),(6,8)]:
            if p==0:
                prior=sum(t for t,x in zip(k[:2],(25,33)) if x<a)
            elif m=='one':
                prior=k[2] if a>21 else 0
            elif m=='P':
                prior=(k[2] if a>21 else 0)+(a>28)
            else:
                prior=sum(t for t,x in [(4,21),(1,28),(3,32),(2,36),(1,41)] if x<a)
            d=distance(f)
            assert d==forest(f)
            for x,y in f.items():
                if x!=y:
                    moved[p].update((x,y))
            if d>2*prior:
                errors.append(('cost',ix,d,2*prior))
            if len(moved[p])>4*prior:
                errors.append(('support',ix,len(moved[p]),4*prior))
            if a>1:
                status[str(p)+'_'+str(a)]=[w,d,len(moved[p]),prior]
    return errors,status


if __name__=='__main__':
    begin=time.monotonic()
    size=tiny()
    checked=0
    for cell in CELLS:
        base=TMP/(label(cell)+'_ref')
        with base.with_suffix('.bin').open('rb') as f:
            raw=json.loads(base.with_suffix('.json').read_text())
            for i in range(100):
                rows=unpack(f)
                k=tuple(raw[i][7:])
                errors,_=check(rows,cell[0],k)
                assert not errors,errors
                checked+=1
            # Break the shared opening without altering the components.
            rows[1][2]=rows[1][1]
            rows[0][2]=(rows[0][1]+1)%83
            assert 'kernel' in {e[0] for e in check(rows,cell[0],k)[0]}
    out={}
    for m in ['P','one','five']:
        verdict=Counter()
        reasons=Counter()
        results=[]
        for k in product(range(1,5),range(1,5),[4] if m=='five' else range(1,5)):
            runs,pairs=constraints(m,k)
            errors,status=check(L.EYES,m,k,True)
            verdict['fail' if errors else 'pass']+=1
            reasons.update({e[0] for e in errors})
            results.append(dict(lengths=k,runs=len(runs),pairs=pairs,errors=errors,costs=status))
        out[m]=dict(counts=verdict,reasons=reasons,cases=results)
        print(m,verdict,reasons,results[0],results[-1])
    save('closure',dict(tiny=size,checked=checked,broken=18,cells=out,seconds=round(time.monotonic()-begin,3)))
