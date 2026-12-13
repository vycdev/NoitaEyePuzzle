"""Partial clause calibration and two-mask conditional control."""
import bisect
from functools import lru_cache
from collections import defaultdict
import itertools
import json
import time
from joins import compare, LENS, weights
import screen as sc


def valid(y):
    return all(a!=b for a,b in zip([66]+y,y))


def flags(i,v):
    return ((v-sc.CUT[i%6])%83<30,(v+sc.CUT[i%6])%83<30)


def matching(group,values):
    # Label duplicates. Their multiplicity factor is constant across outcomes.
    n=len(values)
    target=flags(group[0],values[0])
    choices=[[i for i,v in enumerate(values) if flags(t,v)==target] for t in group]
    @lru_cache(None)
    def count(k,mask):
        if k==n:
            return 1
        return sum(count(k+1,mask|(1<<i)) for i in choices[k] if not mask>>i&1)
    total=count(0,0)
    assert total>0
    if n<=6:
        assert total==sum(all(i in allowed for i,allowed in zip(order,choices))
                          for order in itertools.permutations(range(n)))
    def assign(y,r):
        u=r.randrange(total)
        mask=0
        for k,t in enumerate(group):
            for i in choices[k]:
                if not mask>>i&1:
                    size=count(k+1,mask|(1<<i))
                    if u<size:
                        y[t]=values[i]
                        mask|=1<<i
                        break
                    u-=size
            else:
                raise AssertionError
        assert u==0
    return assign


def prepare(p):
    jobs=[]
    for row in p:
        sets=defaultdict(list)
        for t,v in enumerate(row):
            sets[t//26,flags(t,v)].append(t)
        jobs.append([matching(group,[row[i] for i in group]) for group in sets.values()])
    return jobs


def conditional(p,r,jobs,seen):
    out=[]
    moved=0
    for j,row in enumerate(p):
        while True:
            y=row.copy()
            for assign in jobs[j]:
                assign(y,r)
            if valid(y):
                break
        assert all(sorted(row[a:a+26])==sorted(y[a:a+26]) for a in range(0,len(row),26))
        assert list(itertools.starmap(flags,enumerate(y)))==list(itertools.starmap(flags,enumerate(row)))
        moved+=sum(a!=b for a,b in zip(row,y))
        seen.update((j,t) for t,v in enumerate(y) if row[t]!=v)
        out.append(y)
    return out,len(seen),moved


def plants(r,mode=None,books=None):
    keep=dict(zip(r.sample(range(9),3),[26,26,13])) if mode else {}
    p=[]
    for j,n in enumerate(LENS):
        for retry in range(50000):
            x=[r.randrange(83) for _ in range(n)]
            if j in keep:
                size=keep[j]
                u=r.randrange(n-size+1)
                ends=list(itertools.accumulate(len(v)-size+1 for v in books))
                i=r.randrange(ends[-1])
                b=bisect.bisect_right(ends,i)
                a=i-(ends[b-1] if b else 0)
                x[u:u+size]=map(sc.A.index,books[b][a:a+size])
            y=sc.forward(x,sc.CUT,mode) if mode else x
            if valid(y):
                if mode:
                    assert sc.decode(y,sc.CUT,mode)==x
                p.append(y)
                break
        else:
            raise RuntimeError('cap')
    return p


def choose(p,tables):
    best=None
    for s in (1,-1):
        for lang,w in tables.items():
            value,used=compare(p,s,w)
            if best is None or abs(value)>best[0]:
                best=[abs(value),s,lang,'S' if value>0 else 'R' if value<0 else '-']
    return best


if __name__=='__main__':
    start=time.perf_counter()
    tables={lang:weights(v[:25]) for lang,v in sc.books()}
    noise=[choose(plants(sc.rng('noise',i)),tables)[0] for i in range(1,1000)]
    print('noise',time.perf_counter()-start,flush=True)
    stats=[]
    for lang,verses in sc.books():
        for j in (2,3,6,7):
            m=sc.MENU[j]
            group=[]
            for i in range(1,65):
                q=plants(sc.rng(f'sparse-{lang}-{j}',i),m,verses[25:])
                v,s,l,d=choose(q,tables)
                tail=1+sum(h>=v-1e-8 for h in noise)
                group.append([lang,j,i,v,s,l,d,tail,int(tail<=50),int(d==m[0]),
                              int((s,l,d)==(m[2],lang,m[0])),int(tail<=50 and (s,l,d)==(m[2],lang,m[0]))])
            print(lang,j,list(map(sum,list(zip(*group))[-4:])),flush=True)
            stats.extend(group)
    print('aggregate',list(map(sum,list(zip(*stats))[-4:])),flush=True)
    p=sc.eyes()[2]
    selected=choose(p,tables)
    jobs=prepare(p)
    seen=set()
    cond=[]
    for i in range(1,1000):
        q,movable,moved=conditional(p,sc.rng('conditional',i),jobs,seen)
        cond.append([choose(q,tables)[0],movable,moved])
    print('actual',selected,'conditional',sum(v>=selected[0]-1e-8 for v,a,b in cond),
          movable,sum(v[2] for v in cond)/999)
    (sc.OUT/'sparse.json').write_text(json.dumps(dict(noise=noise,sparse=stats,conditional=cond),
                                               separators=(',',':'))+'\n')
    print('seconds',time.perf_counter()-start)
