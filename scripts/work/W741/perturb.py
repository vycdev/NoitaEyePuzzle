"""Finite two-swap robustness. Never write trial decks or candidate supports."""
from stops import *
from collections import Counter
import itertools


def cover(n,rows):
    return ' '.join(map(str,[n,len(rows)]+[v for r in rows for v in [len(r)]+sorted(r)]))


def get(queries):
    start=time.monotonic()
    p=subprocess.run([str(GEN/'cover')],input='\n'.join(queries)+'\n',
                     capture_output=True,text=True,check=True)
    data=iter(p.stdout.splitlines());out=[]
    for _ in queries:
        flat,dfs,N=map(int,next(data).split())
        rows=[tuple(map(int,next(data).split()[1:])) for _ in range(N)]
        out.append((flat,dfs,rows))
    assert next(data,None) is None
    return out,time.monotonic()-start


def validate():
    rng=random.Random(741)
    sm=[]
    for n in range(5,10):
        for _ in range(10):
            sm.append((n,[set(rng.sample(range(n),rng.randrange(1,n))) for _ in range(rng.randrange(1,10))]))
    checks,t=get([cover(n,rows) for n,rows in sm])
    for (n,rows),(_,_,supports) in zip(sm,checks):
        actual=set()
        for perm in itertools.permutations(range(n)):
            key=tuple(i for i,x in enumerate(perm) if x!=i)
            if 2<=len(key)<=4 and all(not row.isdisjoint(key) for row in rows):
                actual.add(key)
        assert actual==set(supports)
    return dict(cases=len(sm),wall=t)


def inputs():
    data=json.loads((OUT/'stops.json').read_text())
    W=slices(eyes());queries=[];windows=[]
    for k,lens,_ in data['rows']:
        assert 9+len(queries)==k
        rows=[tuple(w[:l]) for l,(_,_,w) in zip(lens,W) if l>0]
        windows.append(rows);queries.append(cover(83,[set(r) for r in rows]))
    tests,t=get(queries)
    return windows,tests,t


def robustness():
    checks=validate()
    ws,c,t=inputs()
    lines=[]
    meta={}
    for k in [9,82]+list(range(10,82)):
        flat,dfs,subsets=c[k-9];W=ws[k-9]
        assert all(tuple(sorted(row))==row for row in subsets)
        p=[k,len(W),len(subsets)]+load.deck(k)[0]
        for rows in W,subsets:
            for row in rows:p.extend([len(row)]+list(row))
        lines.append(' '.join(map(str,p)))
        counts=Counter(map(len,subsets))
        meta[k]=dict(direct=flat,branch=dfs,counts=counts,settings=counts[2]+2*counts[3]+9*counts[4])
    rows,tm=run('robust',lines)
    for k,status,n,*_ in rows:
        assert status or meta[k]['settings']==n
    print(Counter(r[1] for r in rows),tm,sum(r[2] for r in rows))
    (OUT/'perturb.json').write_text(json.dumps(dict(validation=checks,cover_wall=t,meta=meta,rows=rows,times=tm))+'\n')


if __name__=='__main__':
    robustness()
