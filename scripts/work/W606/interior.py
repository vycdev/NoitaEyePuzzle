"""Enumerate completions fixing the two outermost hits of every sign."""
from main import *
from itertools import permutations

def distributions(m):
    pos=defaultdict(list)
    for i,v in enumerate(m):
        pos[v].append(i)
    inner=sorted(i for L in pos.values() for i in L[1:-1])
    residual=Counter(m[i] for i in inner)
    w=m[:]
    def visit(j):
        if j==len(inner):
            if legal(w): yield tuple(w)
            return
        i=inner[j]
        for v in residual:
            if residual[v] and pos[v][0]<i<pos[v][-1]:
                residual[v]-=1
                w[i]=v
                yield from visit(j+1)
                residual[v]+=1
    words=list(visit(0))
    check=set()
    for seq in permutations(m[i] for i in inner):
        y=m[:]
        for i,v in zip(inner,seq): y[i]=v
        if legal(y) and all(y.index(v)==m.index(v) and y[::-1].index(v)==m[::-1].index(v) for v in pos):
            check.add(tuple(y))
    assert sorted(check)==sorted(words)
    run=[(0,0,len(m))]
    return Counter(count([y],run) for y in words)

def convolve(A,B):
    C=Counter()
    for a,f in A.items():
        for b,g in B.items(): C[a+b]+=f*g
    return C

if __name__=='__main__':
    start=time.perf_counter()
    x,runs=load()
    H={(p,a,b):distributions(x[p][a:b]) for p,a,b in runs}
    result=dict(spans={names[p]+'.'+str(a):h for (p,a,b),h in H.items()})
    for fixed in ('none','W2','W3'):
        total=Counter({0:1})
        for k,h in H.items():
            total=convolve(total,h if names[k[0]]!=fixed else Counter({count(x,[k]):1}))
        result[fixed]=dict(hist=total,tail=str(1-Fraction(total[0],sum(total.values()))))
    result['seconds']=time.perf_counter()-start
    print(result)
    (OUT/'interior.json').write_text(json.dumps(result,indent=1)+'\n')
