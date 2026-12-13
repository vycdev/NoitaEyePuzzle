"""When 30 symbols suffice, at least 23 adjacent rank pairs must be absent."""
import json, random, time
from itertools import combinations_with_replacement
from trial import OUT, inputs, encode, SIZE
from palette import segments
ALL=(1<<83)-1
PAIRS=list(combinations_with_replacement(range(83),2))
PAIR_MASK=[(1<<j)|(1<<((j+1)%83)) for j in range(83)]

def bits(x):
    while x:
        a=x&-x
        yield a.bit_length()-1
        x-=a

def high(rows):
    v=ALL
    adj=[ALL^(1<<i) for i in range(83)]
    for row in rows:
        for t,y in enumerate(row):
            a,b=(y-2)%83,(y-2-t)%83
            if a==b:
                v&=~(1<<a)
            else:
                adj[a]&=~(1<<b)
                adj[b]&=~(1<<a)
    # Forbid a pair of vertices also when their union forces a third
    # adjacent pair that is already impossible or conflicts with one.
    original=adj.copy()
    for i,j in PAIRS:
        missing=PAIR_MASK[i]|PAIR_MASK[j]
        implied=[k for k,m in enumerate(PAIR_MASK) if m&missing==m]
        if any(not (v>>a&1) or (a!=b and not (original[a]>>b&1))
               for a in implied for b in implied):
            adj[i]&=~(1<<j)
            adj[j]&=~(1<<i)
    # Direct per-occurrence alphabet check independent of pair formula.
    for i,j in PAIRS:
        if not (v>>i&1 and v>>j&1):
            continue
        missing=PAIR_MASK[i]|PAIR_MASK[j]
        ok=all(any(not missing>>((y-shift)%83)&1 for shift in (1,2,t+1,t+2))
               for row in rows for t,y in enumerate(row))
        assert ok==(i==j or bool(adj[i]>>j&1))
    return v,adj

def projected(rows,w):
    # Assign one bit per omission test.
    universe=(1<<len(PAIRS))-1
    forbidden=[sum(1<<p for p,(i,j) in enumerate(PAIRS)
                   if (PAIR_MASK[i]|PAIR_MASK[j])>>z&1) for z in range(83)]
    def blocked(mask):
        result=0
        for z in bits(mask&ALL):
            result|=forbidden[z]
        return result
    valid=universe
    for row in rows:
        dp=[valid]
        for preds in segments(row,w):
            ok=0
            for back,h,c in preds:
                ok|=dp[-back]&~(blocked(h)&blocked(c))
            dp.append(ok)
        valid=dp[-1]
    adj=[0]*83
    v=0
    for p in bits(valid):
        i,j=PAIRS[p]
        if i==j:
            v|=1<<i
        else:
            adj[i]|=1<<j
            adj[j]|=1<<i
    return v,adj

def coloring(v,adj):
    best=0
    calls=0
    def visit(candidates,k):
        nonlocal best,calls
        calls+=1
        best=max(best,k)
        if best>=23:
            return
        pool=candidates
        color=0
        order=[]
        while pool:
            color+=1
            rest=pool
            while rest:
                b=rest&-rest
                j=b.bit_length()-1
                order.append((j,color))
                pool^=b
                rest&=pool&~adj[j]
        for j,c in reversed(order):
            if k+c<=best or best>=23:
                return
            visit(candidates&adj[j],k+1)
            candidates^=1<<j
    visit(v,0)
    return best,calls

def pivot(v,adj):
    # Bron-Kerbosch over Python sets, with a threshold exit.
    N={i:set(bits(v&adj[i])) for i in bits(v)}
    best=calls=0
    def walk(P,X,k):
        nonlocal best,calls
        calls+=1
        best=max(k,best)
        if len(P)+k<=best or best>=23:
            return
        u=max(P|X,key=lambda j:len(N[j]&P))
        for j in P-N[u]:
            walk(P&N[j],X&N[j],k+1)
            P.remove(j)
            X.add(j)
            if best>=23:
                return
    walk(set(N),set(),0)
    return best,calls

def summarize(graph):
    v,adj=graph
    a,calls=coloring(v,adj)
    b,other=pivot(v,adj)
    assert a==b
    return [bin(v).count('1'),sum(bin(adj[i]&v).count('1') for i in bits(v))//2,a,calls,other]

def main():
    start=time.monotonic()
    rng=random.Random(630)
    for w in (5,22,44,67,68,83,135):
        rows=[encode(bytes(rng.randrange(30) for _ in range(n)),(w,1,1,w%2)) for n in SIZE]
        graph=high(rows) if w>=68 else projected(rows,w)
        assert summarize(graph)[2]==23
        segments.cache_clear()
    rows=inputs()[1]
    broad=summarize(high(rows))
    print('wide',broad,flush=True)
    data=json.loads((OUT/'palette.json').read_text())['rows']
    detail={}
    for w,x in enumerate(data,1):
        if x['minima'][2]<=30 and (w<68 or broad[2]>=23):
            detail[w]=summarize(projected(rows,w))
            print(w,detail[w],flush=True)
            segments.cache_clear()
    (OUT/'conflict.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,wide=broad,detail=detail)))
if __name__=='__main__':
    main()
