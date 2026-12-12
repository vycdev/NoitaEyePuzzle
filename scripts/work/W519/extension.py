"""Common-cut / common-offset lower bounds on exceptions. Counts only."""
from functools import lru_cache
from itertools import product
from time import perf_counter
import json
from trial import OUT,read,SIZES,book,MENU,route
from ragged import pairs,charges,audit_charges,pop

NS = tuple(SIZES[i] for i,j in pairs)


@lru_cache(None)
def cuts(w):
    # Share predecessor set and direction for identical insertion columns.
    first = 14-w
    ins = [n%first for n in NS]
    result = {tuple([0]*3)}
    for a in set(ins):
        others = [x for x in range(first) if x!=a]
        triples = set()
        for flags in product([0,1],repeat=first-1):
            prev = [j for j,f in zip(others,flags) if f]
            for d in [1,-1]:
                loc = []
                for n,i in zip(NS,ins):
                    if i!=a:
                        loc.append(0)
                        continue
                    size = sum(n//first+(j<n%first) for j in prev)
                    t = size+(n//first if d==1 else 0)
                    # Direct tagged append in a representative extension.
                    order = prev+[a]+[j for j in others if j not in prev]
                    tags = [j for x in order for j in list(range(x,n+1,first))[::d]]
                    assert tags.index(n)==t
                    loc.append(t)
                triples.add(tuple(loc))
        result = {tuple(a+b for a,b in zip(u,v)) for u in result for v in triples}
    return sorted(result)


@lru_cache(None)
def options(w,a):
    # Contribution vectors (u,v, x0,y0,z0, x1,y1,z1, x2,y2,z2)
    b = (a+1)%w
    others = [j for j in range(w) if j not in [a,b]]
    def vec(j,U,V):
        stuff = [int(U),int(V)]
        for n in NS:
            q = len(range(j,n,w))
            r = len(range(j,n+1,w))
            stuff.extend((q*U,r*U,r*V))
        return tuple(stuff)
    out = set()
    for rev in (0,1):
        states = {vec(b,1,0) if rev else vec(a,0,1)}
        for j in others:
            adds = [vec(j,1,1),vec(j,rev,1-rev)]
            states |= {tuple(x+y for x,y in zip(t,v)) for t in states for v in adds}
        out.update(states)
    alt = set()
    for part in product(range(3),repeat=len(others)):
        L = sum(1<<j for j,g in zip(others,part) if g==0)
        M = sum(1<<j for j,g in zip(others,part) if g<=1)
        for U,V in [(L,M|(1<<a)),(M|(1<<b),L)]:
            def at(mask,n):
                return pop(mask)*(n//w)+pop(mask&((1<<(n%w))-1))
            alt.add((pop(U),pop(V),*(x for n in NS for x in (at(U,n),at(U,n+1),at(V,n+1)))))
    assert out==alt
    return out


def evaluate(rows,w,verify):
    domain = cuts(w)
    sums = [[[10000]*len(domain) for j in range(w)] for i in range(3)]
    checks = 0
    for a in range(w):
        indices = [tuple((t+w-1-a)//w for t in triple) for triple in domain]
        compressed = sorted(set(indices))
        slots = {key:i for i,key in enumerate(compressed)}
        # Distinct output ordinals u,v. Relax everything outside these two columns.
        minima = {}
        for u,v,*off in options(w,a):
            for r,s in product([1,-1],repeat=2):
                vecs = []
                for j,(i,k) in enumerate(pairs):
                    args = rows[i],rows[k],w,a,*off[3*j:3*j+3],r,s
                    z = charges(*args)
                    if verify:
                        assert z==audit_charges(*args)
                    vecs.append(z)
                checks += 1
                A,B,C = vecs
                costs = [2*A[x]+B[y]+C[z] for x,y,z in compressed]
                if (u,v) in minima:
                    costs = list(map(min,costs,minima[u,v]))
                minima[u,v] = costs
        for (u,v),values in minima.items():
            expanded = [values[slots[i]] for i in indices]
            for j,k in enumerate([a,u,v]):
                sums[j][k] = list(map(min,sums[j][k],expanded))
    # One minimum from each slot, for each first-grid insertion triple.
    vectors = [list(map(sum,zip(*by_col))) for by_col in sums]
    score = min(map(max,zip(*vectors)))
    assert score<10000
    return dict(local=checks,cut_triples=len(domain),weighted=score,loss=(score+1)//2)


def main():
    start = perf_counter()
    controls = []
    for lang,w,a in [('EN',4,'LZBD'),('FI',10,'BDLZ')]:
        s = book(lang)
        rows = []
        for n in SIZES:
            p,s = s[:n],s[n:]
            rows.append([(p[j]+j*j+13)%83 for j in route(n,a)])
        clean = evaluate(rows,w,False)
        assert clean['loss']==0
        # Damage precisely 20 distinct cells in the five compared panels.
        for i in [3,1,2,6,7]:
            for j in (0,25,60,95):
                rows[i][j] = (rows[i][j]+41)%83
        harmed = evaluate(rows,w,False)
        assert harmed['loss']<=20
        controls.append([lang,a,clean['loss'],harmed['loss']])
    out = dict(controls=controls)
    print(controls,flush=True)
    for w in [4,10]:
        out[str(w)] = evaluate(read()[2],w,True)
        print(w,out[str(w)],flush=True)
    out['seconds'] = perf_counter()-start
    print(out['seconds'])
    (OUT/'extension.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
