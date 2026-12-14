"""Minimum number of freely shared running key streams, panel blocks fixed."""
from collections import Counter,defaultdict
from itertools import product,combinations
from random import Random
from time import perf_counter,process_time

import controls
import field
import frames
import replay
import run


def partitions(n):
    if n==0:
        yield ()
        return
    for p in partitions(n-1):
        for i in range(len(p)):
            yield p[:i]+(p[i]+(n-1,),)+p[i+1:]
        yield p+((n-1,),)


def split(p):
    for i,b in enumerate(p):
        for mask in range(1,1<<(len(b)-1)):
            a = tuple(x for j,x in enumerate(b[1:]) if (mask>>j)&1)
            other = tuple(x for x in b if x not in a)
            yield tuple(sorted(p[:i]+(a,other)+p[i+1:]))


def database():
    allp = sorted(partitions(9),key=lambda p:(len(p),p))
    assert len(set(allp))==len(allp)==21147
    assert [sum(len(p)==k for p in allp) for k in range(1,10)]==[1,255,3025,7770,6951,2646,462,36,1]
    ix = {p:i for i,p in enumerate(allp)}
    above = [[ix[a] for a in split(p)] for p in allp]
    for i,lst in enumerate(above):
        assert len(set(lst))==len(lst)
        for j in lst:
            assert len(allp[j])==len(allp[i])+1
            assert all(any(set(a)<=set(b) for b in allp[i]) for a in allp[j])
    incidence = Counter(j for lst in above for j in lst)
    assert all(incidence[i]==len(p)*(len(p)-1)//2 for i,p in enumerate(allp))
    return allp,above


def edges(p,y):
    for b in p:
        ref = max(b,key=lambda i:len(y[i]))
        for j in b:
            if j!=ref:
                yield j,ref


def edge_rows(y,q,s,m):
    def one(r,t):
        return [(r[t],1),(m+r[t-1],-1),(2*m+r[t-2],-1)]
    def inv(terms):
        return [(r,-a) for r,a in terms]
    allrows = {}
    for j,z in enumerate(y):
        for i,w in enumerate(y):
            if i==j or len(z)>len(w):
                continue
            start = one(w,s)+inv(one(z,s))
            allrows[j,i] = [field.packed(start+one(z,t)+inv(one(w,t)),q) for t in range(s+1,len(z))]
    return allrows


def explicit(y,q,s,m,p):
    # Independent panel-major incidence with one key column per block/clock.
    off = [0]*len(y)
    tags = [0]*m
    first = [0]*m
    second = [0]*m
    keys = []
    pos = 0
    for b in p:
        if len(b)==1:
            continue
        end = sorted(len(y[i]) for i in b)[-2]
        block = [0]*(end-s)
        for i in b:
            r = y[i]
            for t in range(s,min(end,len(r))):
                z = 1 << (pos if q==2 else 3*pos)
                pos += 1
                block[t-s] |= z
                off[i] |= z
                tags[r[t]] |= z
                first[r[t-1]] |= z
                second[r[t-2]] |= z
        keys.extend(block)
    return replay.kernel(q,m,pos,keys+off+first+second,tags)


def decide(y,q,s,m,p,table):
    piv = [None]*(3*m)
    for e in edges(p,y):
        for row in table[e]:
            field.insert(piv,row,q)
    rows = piv[:m]
    res,w = field.test(rows,q,field.CAP)
    replay.compare(explicit(y,q,s,m,p),rows,w,q)
    return res,rows


def checks():
    rng = Random(713)
    stats = Counter()
    for q in (2,3):
        m = 2 if q==3 else 3
        y = [[rng.randrange(m) for _ in range(l)] for l in (7,6,5,8)]
        eqs = edge_rows(y,q,2,m)
        for p in partitions(4):
            solutions = set()
            for v in product(range(q),repeat=3*m):
                a = [[(v[r[t]]-v[m+r[t-1]]-v[2*m+r[t-2]])%q for t in range(2,len(r))] for r in y]
                if all(len({(u-v)%q for u,v in zip(a[i],a[j])})==1 for b in p for i,j in combinations(b,2)):
                    solutions.add(v[:m])
                stats['trial'] += 1
            z,rows = decide(y,q,2,m,p,eqs)
            assert q**z['dim']==len(solutions) and all(field.accepts(rows,v,q) for v in solutions)
            stats['tiny'] += 1
    bases = frames.decks()
    books = controls.load()
    for name,f,u in frames.MACHINES:
        for lang,q in (('EN',2),('FI',2),('EN',3)):
            x,_,h1 = controls.draw(books,rng,f,q,lang)
            n = max(map(len,x))
            h2 = [rng.randrange(q) for _ in h1]
            o = [rng.randrange(q) for _ in x]
            p = ((0,1,2),(3,4),(5,),(6,7,8))
            key = [[rng.randrange(q) for _ in range(n)] for _ in p]
            assert len(set(map(tuple,key)))==len(p)
            which = {i:j for j,b in enumerate(p) for i in b}
            tags = [[(key[which[i]][t]+o[i]+(h1[r[t-1]]+h2[r[t-2]] if t>=2 else 0))%q
                     for t in range(len(r))] for i,r in enumerate(x)]
            table,y = controls.table_and_ranks(rng,x,tags,q)
            controls.roundtrip(bases[name],f,u,y,table,x)
            s = 22 if f=='F2' else 24
            z,rows = decide(y,q,s,82,p,edge_rows(y,q,s,82))
            assert z['status']=='yes' and field.accepts(rows,tuple(t for _,t in table),q)
            stats[lang+str(q)] += 1
            stats['characters'] += sum(map(len,x))
    return stats


class Limit(Exception):
    pass


def cover(y,s,q,parts,above,deadline):
    table = edge_rows(y,q,s,82)
    weight = [sum(len(table[e]) for e in edges(p,y)) for p in parts]
    bysize = defaultdict(list)
    for j,p in enumerate(parts):
        bysize[len(p)].append(j)
    for v in bysize.values():
        v.sort(key=weight.__getitem__)
    reports = {}
    def probe(j):
        if j not in reports:
            if process_time()>deadline:
                raise Limit
            reports[j] = decide(y,q,s,82,parts[j],table)[0]
        return reports[j]['status']
    def no(j):
        return reports.get(j,{}).get('status') in ('oversize','exhausted')
    def winner(size):
        for j in bysize[size]:
            if probe(j)=='yes':
                return j
        return None
    def below(size):
        # Failure at a refinement implies failure here. Prioritize a
        # more restrictive refinement covering many other coarsenings.
        pool = Counter(k for j in bysize[size] for k in above[j])
        for j in bysize[size]:
            adj = above[j]
            if not any(no(k) for k in adj):
                if adj:
                    t = max(adj,key=lambda k:(k not in reports,weight[k],pool[k]))
                    if t not in reports:
                        probe(t)
                if not any(no(k) for k in adj) and probe(j)=='yes':
                    return j
            pool.subtract(adj)
        return None
    try:
        witness = winner(6)
        if witness is None:
            for n in range(7,10):
                witness = winner(n)
                if witness is not None:
                    break
        if witness is not None:
            while len(parts[witness])>1:
                lower = below(len(parts[witness])-1)
                if lower is None:
                    break
                witness = lower
    except Limit:
        pass
    negative = sorted(j for j in reports if no(j))
    yes = sorted(j for j,r in reports.items() if r['status']=='yes')
    blocked = set(negative)
    for j in reversed(range(len(parts))):
        if any(k in blocked for k in above[j]):
            blocked.add(j)
    assert not blocked.intersection(yes)
    return dict(negative=negative,passed=yes,upper=len(parts[yes[0]]) if yes else None,
                lower=min(len(p) for j,p in enumerate(parts) if j not in blocked),
                first_partition=parts[yes[0]] if yes else None,status=Counter(z['status'] for z in reports.values()),
                tried=sum(z['tried'] for z in reports.values()),covered=len(blocked))


def main():
    before,wall = process_time(),perf_counter()
    parts,above = database()
    tests = checks()
    print(tests,flush=True)
    data = {}
    bases = frames.decks()
    msgs = frames.inputs()
    for machine in frames.MACHINES:
        name,f,u = machine
        y,bad = frames.packet(bases[name],f,u,msgs)
        assert not bad
        for q in (2,3):
            if process_time()>before+598:
                return
            z = cover(y,22 if f=='F2' else 24,q,parts,above,before+598)
            label = run.key(machine)+'_'+str(q)
            data[label] = z
            print(label,z['lower'],z['upper'],z['status'],round(process_time()-before,3),flush=True)
            frames.save('streams.json',dict(controls=tests,cells=data,cpu=round(process_time()-before,3),
                        seconds=round(perf_counter()-wall,3)))


if __name__=='__main__':
    main()
