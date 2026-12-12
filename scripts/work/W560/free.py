"""Any forward window, any assignment to different panels. No cipher fitting."""
import itertools as it
import json
import math
import time
from collections import defaultdict
from screen import data, planted, menu, forms, WORDS, LENGTHS, OUT


def accept(t,x,strict):
    return all((a==b if u==v else (not strict or a!=b))
               for (u,a),(v,b) in it.combinations(zip(t,x),2))


def bits(m):
    while m:
        low = m & -m
        yield low.bit_length()-1
        m -= low


def windows(b,w,strict):
    return [(p,s,x[s:s+len(w)]) for p,x in enumerate(b)
            for s in range(1,len(x)-len(w)+1) if accept(w,x[s:s+len(w)],strict)]


def links(u,v,X,Y,strict):
    # For every admissible occurrence of u, bit set of compatible occurrences of v.
    where = defaultdict(int)
    same = defaultdict(int)
    for k,(p,s,y) in enumerate(Y):
        same[p] |= 1<<k
        for j,c in enumerate(y):
            where[j,c] |= 1<<k
    result = []
    for p,s,x in X:
        m = ((1<<len(Y))-1) ^ same[p]
        for a,c in zip(u,x):
            for j,d in enumerate(v):
                if a==d:
                    m &= where[j,c]
                elif strict:
                    m &= ~where[j,c]
        result.append(m)
    return result


def build(b,words,strict):
    X = {w:windows(b,w,strict) for w in words}
    adj = {(u,v):links(u,v,X[u],X[v],strict) for u,v in it.permutations(words,2)}
    return X,adj


def solve(X,adj,ws,allowed=None):
    if allowed is None:
        allowed = {w:(1<<len(X[w]))-1 for w in ws}
    w,*rest = ws
    if not rest:
        return bin(allowed[w]).count('1')
    total = 0
    for i in bits(allowed[w]):
        nxt = {v:allowed[v]&adj[w,v][i] for v in rest}
        if all(nxt.values()):
            total += solve(X,adj,rest,nxt)
    return total


def validate():
    for b,g,bad in planted(list(menu())):
        ps,_,_,ws,ss = g
        X = {w:[(p,s,b[p][s:s+len(w)])] for w,p,s in zip(ws,ps,ss)}
        for strict in (True,False):
            adj = {(u,v):links(u,v,X[u],X[v],strict) for u,v in it.permutations(ws,2)}
            assert solve(X,adj,ws)==int(not bad)


def main():
    start = time.monotonic()
    validate()
    b = data()
    results = {}
    for strict in (True,False):
        for ws in forms(WORDS):
            X,adj = build(b,ws,strict)
            counts = {}
            for n in (1,2,3,6):
                for sub in it.combinations(ws,n):
                    # Prefer short lists then overlapping token sets.
                    order = []
                    while len(order)<len(sub):
                        remaining = [w for w in sub if w not in order]
                        order.append(min(remaining,key=lambda w:(
                            -len(set(w)&set(''.join(order))),len(X[w]))))
                    counts[' '.join(sub)] = solve(X,adj,order)
            volume = sum(math.prod(LENGTHS[p]-len(w) for p,w in zip(ps,ws))
                         for ps in it.permutations(range(9),6))
            results[strict and 'strict '+ws[4] or 'equal '+ws[4]] = dict(
                counts=counts,volume=volume,please=X['PLEASE'])
            print(strict,ws[4],volume,counts,flush=True)
    results['elapsed'] = time.monotonic()-start
    print(results['elapsed'])
    (OUT/'free.json').write_text(json.dumps(results,indent=2)+'\n')


if __name__=='__main__':
    main()
