"""Measure word-width slack and locate minimal impossible repetition sets."""
import json,time
from itertools import combinations,product
from collections import Counter
from screen import OUT
from order import forward,valid
from replay import load,lines


def bounded(x,row,caps):
    # For equal endpoint ranks and an identical previous prefix,
    # only the earliest finishing occurrence need be considered.
    need=Counter(x)
    freq=Counter(row)
    domains=[]
    for j,w in enumerate(caps):
        u,v=x[2*j:2*j+2]
        intervals=[]
        for b in range(2*j+1,len(row)-2*(len(caps)-1-j)):
            if v!='.' and freq[row[b]]<need[v]:
                continue
            for a in range(max(2*j,b-w+1),b):
                if u!='.' and freq[row[a]]<need[u]:
                    continue
                intervals.append((a,b))
        domains.append(intervals)
    def visit(i,start,d):
        if i==len(caps):
            return []
        u,v=x[2*i:2*i+2]
        seen=set()
        for a,b in domains[i]:
            if a<start or (u in d and row[a]!=d[u]) or (v in d and row[b]!=d[v]):
                continue
            if u!='.' and row[a:].count(row[a])<x[2*i:].count(u):
                continue
            if v!='.' and row[b:].count(row[b])<x[2*i+1:].count(v):
                continue
            key=(row[a] if u!='.' else None,row[b] if v!='.' else None)
            if key in seen:
                continue
            seen.add(key)
            nxt=d.copy()
            if u!='.':
                nxt[u]=row[a]
            if v!='.':
                nxt[v]=row[b]
            rest=visit(i+1,b+1,nxt)
            if rest is not None:
                return [a,b]+rest
    return visit(0,0,{})


def backward(x,row,caps=None):
    freq=Counter(row)
    def rec(k,end,p):
        if k<0:
            return p
        lo=k
        if caps and k%2==0:
            lo=max(lo,end-caps[k//2]+1)
        if x[k]=='.' and (not caps or k%2==0):
            return rec(k-1,end-1,[end-1]+p)
        if caps and k%2 and x[k]=='.':
            # Free end can be immediately after its partner in a
            # right-to-left maximization, regardless of word capacity.
            for a in range(end-2,k-2,-1):
                u=x[k-1]
                if u!='.' and row[:a].count(row[a])<x[:k-1].count(u):
                    continue
                z=x.find(u,k+1)
                if u!='.' and z>=0 and row[a]!=row[p[z-k-1]]:
                    continue
                ans=rec(k-2,a,[a,a+1]+p)
                if ans is not None:
                    return ans
                if u=='.':
                    break
            return None
        future=x.find(x[k],k+1) if x[k]!='.' else -1
        used=set()
        for j in range(end-1,lo-1,-1):
            t=row[j]
            if x[k]!='.' and freq[t]<x.count(x[k]):
                continue
            if x[k]!='.' and row[:j].count(t)<x[:k].count(x[k]):
                continue
            if future>=0 and t!=row[p[future-k-1]]:
                continue
            if caps is None or k%2==0:
                if t in used:
                    continue
                used.add(t)
            q=rec(k-1,j,[j]+p)
            if q is not None:
                return q
    return rec(len(x)-1,len(row),[])


def feasible(x,y,caps):
    a=bounded(x,y,caps)
    b=backward(x,y,caps)
    assert (a is None)==(b is None)
    if a is not None:
        for p in (a,b):
            assert valid(x,y,p)
            assert all(p[i+1]-p[i]<caps[i//2] for i in range(0,len(p),2))
    return a


def main():
    start=time.perf_counter()
    cases=0
    for x in ('ABAB','A.BA','.AB.AB','AB..BA'):
        for y in product(range(2),repeat=7):
            for cap in product([2,4],repeat=len(x)//2):
                ok=any(valid(x,y,p) and all(p[2*i+1]-p[2*i]<w for i,w in enumerate(cap))
                       for p in combinations(range(7),len(x)))
                assert (feasible(x,y,cap) is not None)==ok
                cases+=1
    data=json.loads((OUT/'order.json').read_text())
    rows=load()
    first=data['2984']
    words=lines()
    lengths=[len(w) for i in range(2984,2987) for w in words[i]]
    out=dict(tiny=cases,slack={},subsets={})
    for name,p in first['body_witnesses'].items():
        ceiling=max([0]+[p[2*i+1]-p[2*i]+1-v for i,v in enumerate(lengths)])
        lo,hi=-1,ceiling
        while hi-lo>1:
            mid=(hi+lo)//2
            if feasible(first['pattern'],rows[name],[v+mid for v in lengths]) is None:
                lo=mid
            else:
                hi=mid
        q=feasible(first['pattern'],rows[name],[v+hi for v in lengths])
        assert q is not None
        out['slack'][name]=[hi,[i+1 for i in q]]
        print(name,hi,flush=True)
    pattern=data['2985']['pattern']
    minimal=[]
    for k in range(7):
        for letters in combinations('AILMNS',k):
            if any(set(z)<=set(letters) for z in minimal):
                continue
            x=''.join(c if c in letters else '.' for c in pattern)
            passing=[]
            for name,row in rows.items():
                a=forward(x,row)
                b=backward(x,row)
                assert (a is None)==(b is None)
                if a is not None:
                    assert valid(x,row,a) and valid(x,row,b)
                    passing.append(name)
            label=''.join(letters)
            out['subsets'][label]=passing
            if not passing:
                minimal.append(label)
                print(label,flush=True)
    out.update(seconds=time.perf_counter()-start,minimal=minimal)
    print(cases,out['seconds'])
    (OUT/'explain.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
