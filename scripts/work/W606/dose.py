"""Nested planting experiment. Same M reference within each packet."""
from main import *

def quick(x,runs):
    total=0
    for p,a,b in runs:
        last={}
        for i in range(a,b):
            v=x[p][i]
            j,d=last.get(v,(-1000,0))
            total+=i-j==d
            last[v]=i,i-j
    return total

def reference(x,runs,arm,B):
    hist=Counter()
    for j in range(199):
        y=shuffle(x,B,rng(arm,j))
        t=quick(y,runs)
        if j==0: assert count(y,runs)==t
        hist[t]+=1
    return hist

def study(x,runs,i):
    M,S=blocks(runs,'M'),blocks(runs,'S')
    y=shuffle(x,M,rng('dose',i))
    z,records,attempts=plant(y,runs,rng('dose-edit',i))
    H=reference(y,runs,f'dose{i}-M',M)
    used=set()
    signs=set()
    wanted=set()
    rows=[]
    for k in range(7):
        if k:
            e,moves=records[k-1]
            p,v,t,d=e
            assert v not in signs and moves
            signs.add(v)
            wanted.add(e)
            sites={t,t+d,t+2*d}
            for a,b in moves:
                assert a in sites and b not in sites and y[p][b]==v!=y[p][a]
                y[p][a],y[p][b]=y[p][b],y[p][a]
            endpoints=[u for pair in moves for u in pair]
            assert len(endpoints)==len(set(endpoints))
            for u in sites.union(endpoints):
                assert u in dict(M)[p] and (p,u) not in used
                used.add((p,u))
            assert wanted<=set(events(y,runs)) and legal(y[p])
            assert Counter(x[p])==Counter(y[p])
        t=count(y,runs)
        assert t==quick(y,runs)
        G=reference(y,runs,f'dose{i}-{k}-S',S)
        tails=[1+sum(f for n,f in h.items() if n>=t) for h in (H,G)]
        rows.append([t,*tails])
    assert y==z
    return dict(attempts=attempts,rows=rows)

def summarize(results):
    for k in range(7):
        rows=[r['rows'][k] for r in results]
        calls=[(a<=10 and min(a,b)<=5,b<=10 and min(a,b)<=5) for t,a,b in rows]
        print(k,Counter(t for t,a,b in rows),[sum(c) for c in zip(*calls)],sum(map(all,calls)))

if __name__=='__main__':
    start=time.perf_counter()
    x,runs=load()
    results=[]
    for i in range(100):
        results.append(study(x,runs,i))
        if i%10==9: print(i+1,time.perf_counter()-start,flush=True)
    (OUT/'dose.json').write_text(json.dumps(dict(seconds=time.perf_counter()-start,cases=results))+'\n')
    summarize(results)
