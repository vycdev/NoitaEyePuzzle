"""Follow-up 3. Count a wrong body position once across all incident copies."""
from replay import library
from screen import *
from collections import defaultdict

def pairs(rows,spans):
    for p,a,q,b,n in spans:
        yield [(160*p+a+j,160*q+b+j,rows[p][a+j],rows[q][b+j]) for j in range(n)]

def valid(groups,dead):
    for row in groups:
        a,b={},{}
        for u,v,x,y in row:
            if u in dead or v in dead:
                a.clear()
                b.clear()
            elif a.setdefault(x,y)!=y or b.setdefault(y,x)!=x:
                return False
    return True

def issues(groups):
    # All conflicts. Vertices are physical positions, with both panels eligible.
    constraints=[]
    for row in groups:
        for i,(_,_,x,y) in enumerate(row):
            for j in range(i):
                if (x==row[j][2])!=(y==row[j][3]):
                    constraints.append(frozenset(pos for z in row[j:i+1] for pos in z[:2]))
    return sorted(constraints,key=len)

def narrow(groups):
    # Only the innermost intervals matter. Locate by distinct last visits.
    rules=[]
    for row in groups:
        a,b={},{}
        prev=-1
        for j,(_,_,x,y) in enumerate(row):
            i,k=a.get(x,-1),b.get(y,-1)
            if i!=k and max(i,k)>prev:
                prev=max(i,k)
                rules.append(frozenset(u for u,_,_,_ in row[prev:j+1]) |
                             frozenset(v for _,v,_,_ in row[prev:j+1]))
            a[x]=b[y]=j
    return rules

def include(rules,k):
    # Route A branches on all ways to cover a smallest remaining constraint.
    if not rules:
        return ()
    used=set()
    needed=0
    for row in rules:
        if used.isdisjoint(row):
            used.update(row)
            needed+=1
            if needed>k:
                return None
    ids={}
    for v in rules[0]:
        key=tuple(i for i,row in enumerate(rules) if v in row)
        ids[key]=v
    for key,v in sorted(ids.items(),key=lambda z:-len(z[0])):
        r=include([x for x in rules if v not in x],k-1)
        if r is not None:
            return (v,)+r
    return None

def binary(rules,k):
    # Route B works on the transpose. Split on using or forbidding the
    # position covering the greatest number of still-uncovered constraints.
    bits=defaultdict(int)
    for i,cover in enumerate(rules):
        for v in cover:
            bits[v]|=1<<i
    def solve(left,pool,rem):
        if not left:
            return ()
        if not rem:
            return None
        found=0
        masks={}
        for v,b in pool.items():
            t=left & b
            found|=t
            if t:
                masks[t]=v
        if found!=left:
            return None
        order=sorted(masks,key=lambda t:-bin(t).count('1'))
        t=order[0]
        if bin(t).count('1')*rem<bin(left).count('1'):
            return None
        v=masks[t]
        keep={masks[x]:x for x in order[1:] if x|t!=t}
        hit=solve(left^t,keep,rem-1)
        if hit is not None:
            return (v,)+hit
        return solve(left,keep,rem)
    return solve((1<<len(rules))-1,bits,k)

def decision(groups,k):
    a=issues(groups)
    b=narrow(groups)
    assert all(any(e<=f for e in b) for f in a) and set(b)<=set(a)
    x=include(a,k)
    y=binary(b,k)
    assert (x is None)==(y is None)
    if x is not None:
        assert len(x)<=k and len(y)<=k and valid(groups,x) and valid(groups,y)
    return x is not None

def tiny():
    spans=[(0,0,1,1,3),(0,1,2,0,3),(1,0,2,0,4)]
    for values in it.product(range(2),repeat=12):
        groups=list(pairs([values[i:i+4] for i in [0,4,8]],spans))
        ids=sorted({x for row in groups for z in row for x in z[:2]})
        n=next(k for k in range(len(ids)+1) if any(valid(groups,s) for s in it.combinations(ids,k)))
        assert decision(groups,n)
        if n: assert not decision(groups,n-1)
    return 2**12

def physical(lib,fast,rows,decks,width,profile):
    # A break in one alignment can always be implemented by deleting an
    # endpoint. Thus the alignment optimum is an upper bound.
    upper=min(map(int,profile['edge_cuts']))
    todo=defaultdict(list)
    lower=Counter()
    for setting in FAMILIES:
        stop,start,w,typ=setting
        if w!=width:
            continue
        raw=ct.create_string_buffer(4096*RECORD.size)
        aux=ct.create_string_buffer(4096*8)
        assert lib.replay(*setting,0,4096,bytes(decks[stop]),bytes(map(len,rows)),flat(rows),raw,aux)==4096
        for d,(_,edges,bound,_) in enumerate(struct.iter_unpack('=4H',aux.raw)):
            lower[bound]+=1
            if bound<upper or edges==upper:
                todo[bound].append((setting,d))
    assert {str(k):n for k,n in lower.items()}==profile['position_lower']
    tries=Counter()
    for k in range(min(lower),upper+1):
        for j in sorted(todo):
            if j>k:
                break
            for setting,d in todo[j]:
                B=decks[setting[0]]
                result=ct.create_string_buffer(sum(map(len,rows)))
                score=ct.create_string_buffer(RECORD.size)
                assert fast.scan(*setting,d,1,bytes(B),bytes(map(len,rows)),flat(rows),score,result)==1
                offset=0
                z=[]
                for seq in rows:
                    z.append(result.raw[offset:offset+len(seq)])
                    offset+=len(seq)
                groups=list(pairs(z,SPANS))
                tries[k]+=1
                if decision(groups,k):
                    return dict(minimum=k,visited=dict(tries),proved_by_packing=sum(n for b,n in lower.items() if b>=k))
    raise AssertionError('no verified upper bound')

if __name__=='__main__':
    tic=time.process_time()
    count=tiny()
    lib=library()
    fast=native()
    orig=json.loads((OUT/'breaks.json').read_text())
    rows=inputs()
    cases=[]
    # Random heads have exactly the same direct geometry. Charge once.
    direct=None
    for (tag,g,dd),meta in zip([('eyes',rows,DECKS)]+list(nulls(rows)),[orig['eyes']]+orig['nulls']):
        assert meta['tag']==tag
        data={'tag':tag}
        for width in [82,83]:
            if time.process_time()-tic>=300:
                data[str(width)]=None
            elif width==83 and tag.startswith('heads'):
                assert rows==g
                data[str(width)]=direct
            else:
                data[str(width)]=physical(lib,fast,g,dd,width,meta['profiles'][str(width)])
                if tag=='eyes' and width==83:
                    direct=data[str(width)]
        cases.append(data)
        print(tag,round(time.process_time()-tic,2),data,flush=True)
    dump('positions.json',dict(tiny=count,cases=cases,cpu=time.process_time()-tic))
