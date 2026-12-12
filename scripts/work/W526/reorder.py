"""Count two ordered stem copies and test intervening multiset capacity."""
from itertools import combinations
from collections import Counter
import json,time
import screen,replay,skips

def forward(w):
    pairs=[(i,j) for i,j in combinations(range(len(w)),2) if w[i]==w[j] and j-i>=21]
    def walk(path,lo,hi,used):
        if len(path)==7:
            yield path
            return
        for i,j in pairs:
            if i>=lo and j>=hi and w[i] not in used:
                if path and i+15+(6-len(path))>path[0][1]:
                    continue
                yield from walk(path+[(i,j)],i+1,j+1,used|{w[i]})
    yield from walk([],0,0,set())

def backward(w):
    # Fix final stem's start, then enumerate last-to-first by positions.
    pos={x:[i for i,y in enumerate(w) if y==x] for x in set(w)}
    for start in range(21,len(w)-6):
        x=w[start]
        for first in pos[x]:
            if first>start-21:
                break
            def walk(a,b,seen,path):
                if len(path)==6:
                    yield [(first,start)]+path
                    return
                remaining=6-len(path)
                for i in range(first+remaining,a):
                    v=w[i]
                    if v in seen:
                        continue
                    for j in pos[v]:
                        if start+remaining<=j<b:
                            yield from walk(i,j,seen|{v},[(i,j)]+path)
            yield from walk(start-14,len(w),{x},[])

def assess(w,path):
    x=[w[i] for i,j in path]
    assert x==[w[j] for i,j in path] and len(set(x))==7
    a,b=path[-1][0]+1,path[0][1]
    expected=Counter([x[1],x[1],x[3],x[5],x[6],x[6]])
    total=Counter(w[a:b])
    # Choose T before the 13 middle letters. Every heading rank is distinct.
    best=-1
    same=False
    exact=False
    for i in range(a,b-13+1):
        v=w[i]
        total[v]-=1
        if v in x or b-i-1<13:
            continue
        need=expected+Counter([v])
        supported=sum((need&total).values())
        best=max(best,supported)
        if supported==7 and total[x[0]]:
            same=True
            free=[n for u,n in total.items() if u not in x and u!=v and n>0]
            if len(free)>=3 and max(free)>=3:
                exact=True
    # Independent capacity check: among unassigned signs take their first
    # occurrence as T, then count the other available copies directly.
    alt=-1
    same2=False
    exact2=False
    for v in set(w[a:b-13])-set(x):
        pool=w[w.index(v,a)+1:b]
        score=sum(min(pool.count(s),n) for s,n in zip(x+[v],[0,2,0,1,0,1,2,1]))
        alt=max(alt,score)
        if score==7 and x[0] in pool:
            same2=True
            others=set(pool)-set(x)-{v}
            exact2|=len(others)>=3 and any(pool.count(s)>=3 for s in others)
    assert (best,same,exact)==(alt,same2,exact2)
    return best,same,exact

def audit(w):
    a=sorted(forward(w))
    assert a==sorted(backward(w))
    scores=Counter()
    same=literal=0
    survivors=[]
    for path in a:
        score,u,v=assess(w,path)
        scores[score]+=1
        same+=u
        literal+=v
        if score>=4:
            survivors.append(path)
    return dict(pairs=len(a),hist=scores,same=same,literal=literal,survivors=survivors)

def original(w,delete=False):
    hits=[]
    for mode,t in zip(screen.MODES,replay.phrases(screen.MID)):
        src=screen.tokens(mode)
        if delete:
            t=t[:10]+t[11:]
            del src[10]
        # Independent equality-only rejection first, then strict on survivors.
        for relax in [True,False]:
            a=skips.tuples(w,src,relax)
            b=skips.left(w,t,relax)
            assert (a is None)==(b is None)
            if a is None:
                break
        if a is not None:
            hits.append(mode)
    return hits

def main():
    start=time.monotonic()
    plant=replay.sig('ONGELMATONSYSTEMSAUNAONGELMA')
    assert audit(plant)['literal']>0
    out={}
    for k,b in replay.read().items():
        w=b[1:]
        record=[audit(w),audit(w[::-1])]
        record[0]['drop_U']=original(w,True)
        record[1]['original']=original(w[::-1])
        out[k]=record
        print(k,[(a['pairs'],a['hist'],len(a['survivors'])) for a in record],
              record[0]['drop_U'],record[1]['original'],flush=True)
    out['seconds']=time.monotonic()-start
    print(out['seconds'])
    (screen.OUT/'reorder.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    main()
