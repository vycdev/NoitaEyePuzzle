"""Audit the new-range pass when all E2 links are removed."""
from common import *
import positions
from collections import defaultdict

def closure(spans):
    edges={((p,a+i),(q,b+i)) for p,a,q,b,n in spans for i in range(n)}
    graph=defaultdict(set)
    components={}
    for x,y in sorted(edges):
        graph[x].add(y)
        graph[y].add(x)
        group=components.get(x,{x})|components.get(y,{y})
        for v in group:
            components[v]=group
    # Compare incremental unions against reachability from each vertex.
    closed=set()
    for x in graph:
        visit=[x]
        seen={x}
        for v in visit:
            for y in graph[v]-seen:
                visit.append(y)
                seen.add(y)
        assert seen==components[x]
        closed.update((x,y) for y in seen if x<y)
    runs=[]
    for (p,a),(q,b) in sorted(closed):
        if ((p,a-1),(q,b-1)) in closed:continue
        n=1
        while ((p,a+n),(q,b+n)) in closed:n+=1
        runs.append((p,a,q,b,n))
    assert sum(z[4] for z in runs)==len(closed)
    return dict(original=len(edges),new=len(closed-edges),runs=runs)

def move(wire,B,h,typ,start):
    # Reconstruct each rank by following a single printed token through
    # swaps, using the pre-shuffle state for every raw clock independently.
    def swaps(c):
        s=state((h+(c-32)*81)%N)
        pairs=[]
        for i in range(81,0,-1):
            s=s*16807%P
            v,r=divmod(i*s,P)
            pairs.append((i,v+(r>P//2)))
        return pairs if typ==0 else pairs[::-1]
    work={c:swaps(c) for c in range(start,max(map(len,wire)))}
    result=[]
    for row in wire:
        x=y=0 if start==1 else B.index(5)
        z=[]
        for c in range(start,len(row)):
            b=B.index(row[c])
            v=b-(b>x)
            for i,j in work[c]:
                if v==i:v=j
                elif v==j:v=i
            y=v+(v>=y)
            z.append(B[y])
            x=b
        result.append(z)
    return result

def analyze(z,start,close):
    raw=[[None]*start+row for row in z]
    assert all(len(row)<160 for row in raw)
    groups=list(positions.pairs(raw,f.SPANS))
    failed=[]
    evidence=[]
    for j,row in enumerate(groups,1):
        for i,k in it.combinations(range(len(row)),2):
            u,v,x,y=row[i]
            w,t,r,s=row[k]
            if (x==r)!=(y==s):
                assert v//160==t//160==2
                evidence.append([v%160,t%160,j,i,k,x,y,r,s])
                failed.append(j)
    assert failed and all(j<=5 for j in failed)
    breaks=[]
    pack=[]
    for e in sorted(evidence,key=lambda x:x[1]):
        if not breaks or e[0]>breaks[-1]:
            breaks.append(e[1])
            pack.append(e)
    assert all(e[1]<f[0] for e,f in zip(pack,pack[1:]))
    assert positions.valid(groups,[320+i for i in breaks])
    issues=positions.issues(groups)
    minimal=positions.narrow(groups)
    assert set(minimal)<=set(issues)
    assert all(any(e<=p for e in minimal) for p in issues)
    for k in range(len(breaks)+1):
        a,b=positions.include(issues,k),positions.binary(minimal,k)
        assert (a is None)==(b is None)
        if a is not None:
            assert positions.valid(groups,a) and positions.valid(groups,b)
            break
    assert a is not None
    other=f.conflicts(z,start,close['runs'])
    assert all(allowed(raw[p][i:i+n],raw[q][j:j+n])==(x+y==0)
               for (p,i,q,j,n),x,y in zip(close['runs'],other[::2],other[1::2]))
    return dict(conflicts=[failed.count(j) for j in range(1,16)],intervals=evidence,
                disjoint=pack,e2=breaks,any_k=k,any_a=a,any_b=b,closure_conflicts=other)

def run():
    t0=time.monotonic()
    close=closure([z for z in f.SPANS if 2 not in (z[0],z[2])])
    wire=f.inputs()
    out=[]
    for key,h,p,ok in read('ties')['cases']:
        if not ok:continue
        assert p==2
        cell=CELLS.index(key)
        for stop,start,d in aliases(cell,h):
            B=f.DECKS[stop]
            m=list(f.mask_rows(stop,d,82,cell%2,max(map(len,wire))-start))
            z=physical(B,start,wire,m)
            assert z==move(wire,B,h,cell%2,start)
            detail=analyze(z,start,close)
            out.append(dict(cell=key,h=h,stop=stop,frame=start,delay=d,detail=detail))
    dump('exception',dict(closure=close,replays=out,seconds=time.monotonic()-t0))
    print(close)
    for item in out:
        print(item)
if __name__=='__main__':
    run()
