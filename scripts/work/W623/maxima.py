"""Upper bounds by intersecting constraints on simultaneous decodings."""
from support import *


def maximal(seq,low):
    out=[]
    for m in sorted(set(seq), key=lambda x:(-bin(x).count('1'),x)):
        if bin(m).count('1')<low: break
        if not any((m&y)==m for y in out): out.append(m)
    return out


def requirements(n,low):
    ok=[[sum(1<<k for k in range(64) if inv[k][t][z]<n) for z in range(82)] for t in range(41)]
    universe=(1<<64)-1
    req=[]
    for row in ok:
        req.append(maximal(row,low))
    physical=[[] for _ in range(83)]
    physical[66]=[universe]
    for t in range(1,136):
        for z,subset in enumerate(ok[(t-1)%41]):
            d=(z+17*t)%82
            if t==1:
                physical[d+(d>=66)].append(subset)
            else:
                physical[d].append(subset)
                physical[d+1].append(subset)
    req.extend(maximal(row,low) for row in physical)
    return req


def dfs(req,low):
    seen=set()
    found=set()
    def visit(m):
        if m in seen: return
        seen.add(m)
        if len(seen)>10000000: raise TimeoutError
        smallest=None
        for row in req:
            if any(m&k==m for k in row): continue
            children=maximal([m&k for k in row],low)
            if not children: return
            if smallest is None or len(children)<len(smallest): smallest=children
            if len(children)==1: break
        if smallest is None: found.add(m)
        else:
            for c in smallest: visit(c)
    visit((1<<64)-1)
    return maximal(found,low),len(seen)


def fixed(n,low):
    # Independent forward codec, keeping only inclusion-maximal key families.
    curr={(1<<64)-1}
    visited=0
    ticks=[]
    ranks=[set() for _ in range(83)]
    for t in range(1,136):
        groups=[0]*82
        for k,(_,f,_) in enumerate(maps):
            for z in f[(t-1)%41][:n]:
                groups[z]|=1<<k
        if t<=41: ticks.append(set(groups))
        for z,m in enumerate(groups):
            pos=(z+17*t)%82
            for y in ([pos+int(pos>=66)] if t==1 else [pos,pos+1]): ranks[y].add(m)
    del ranks[66]
    for options in ticks+ranks:
        nxt=set()
        for m in curr:
            if any(m|k==k for k in options):
                nxt.add(m)
                continue
            for k in options:
                v=m&k
                if bin(v).count('1')>=low: nxt.add(v)
        visited+=len(nxt)
        if visited>10000000: raise TimeoutError
        curr=set()
        for k in sorted(nxt,key=lambda k:-bin(k).count('1')):
            if all(k|a!=a for a in curr): curr.add(k)
    return curr,visited


def prove(n,lower):
    ticks=masks(n,False)
    req=requirements(n,lower)
    print(n,lower,[len(r) for r in req[:41]],flush=True)
    order=sorted(req,key=len)
    sets,nodes=dfs(order,lower)
    print('dfs',nodes,Counter(bin(x).count('1') for x in sets),flush=True)
    check,count=fixed(n,lower)
    assert set(sets)==check
    hist=Counter(bin(x).count('1') for x in sets)
    upper=max(hist)
    for m in sets:
        keys=list(positions(m))
        if len(keys)<upper: break
        c=ticks[keys[0]]
        for k in keys[1:]: c=intersect(c,ticks[k])
        assert c
        if len(set.union(*(set(d) for d in reach(c))))!=83: continue
        w=construct(n,False,keys,c) or repair(n,False,keys,c)
        if w:
            print(w,flush=True)
            return dict(n=n,upper=upper,witness=w,states=[nodes,count],hist=hist)
    return dict(n=n,upper=upper,witness=None,states=[nodes,count],hist=hist)


if __name__=='__main__':
    start=time.process_time()
    results=[prove(row['n'],row['attained']) for row in read(OUT/'letters.json')['results'] if not row['same']]
    write(OUT/'maxima.json',dict(cpu=time.process_time()-start,results=results))
