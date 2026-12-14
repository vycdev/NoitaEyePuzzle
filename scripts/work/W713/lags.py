"""Independent per-lag tables. Compute the tag space two ways."""
from collections import Counter
import itertools
from random import Random
from time import perf_counter
import sys
import json

import field
import frames
import controls
import replay
import run


def rows_for(y,L,s,q,m=82):
    # With one clock per time and one offset per panel, the residual
    # must agree on every rectangle containing this pivot clock and panel.
    i = max(range(len(y)),key=lambda i:len(y[i]))
    z = y[i]
    assert all(len(r)>s for r in y)
    for r in y:
        if r is z:
            continue
        for t in range(s+1,len(r)):
            terms = []
            for j in range(L+1):
                off = m*j
                terms.extend([(off+r[t-j],1),(off+z[t-j],-1),
                              (off+r[s-j],-1),(off+z[s-j],1)])
            yield field.packed(terms,q)


def direct(y,L,s,q,m=82):
    rows = [None]*(m*(L+1))
    for eq in rows_for(y,L,s,q,m):
        field.insert(rows,eq,q)
    return rows[:m]


def explicit(y,L,s,q,m=82):
    # Build full incidence columns, no clock or panel differencing.
    # Sign on a nuisance column has no effect on its span.
    n = max(map(len,y))
    offsets,keys = [0]*len(y),[0]*n
    h = [0]*(L*m)
    tags = [0]*m
    j = 0
    for t in range(s,n):
        for p,r in enumerate(y):
            if t < len(r):
                u = 1 << (j if q==2 else 3*j)
                offsets[p] |= u
                keys[t] |= u
                for d in range(L):
                    h[d*m+r[t-1-d]] |= u
                tags[r[t]] |= u
                j += 1
    return replay.kernel(q,m,j,offsets+keys+h,tags)


def one(y,L,s,q,m=82):
    rows = direct(y,L,s,q,m)
    b = explicit(y,L,s,q,m)
    res, v = field.test(rows,q,field.CAP)
    replay.compare(b,rows,v,q)
    return res,rows


def small():
    rng = Random(713)
    count = Counter()
    for q,L in itertools.product((2,3),(1,2)):
        m = 3 if q==2 or L==1 else 2
        for i in range(20):
            y = [[rng.randrange(m) for j in range(n)] for n in (6,7,5)]
            s = L+i%2
            report,rows = one(y,L,s,q,m)
            accepted = set()
            for v in itertools.product(range(q),repeat=m*(L+1)):
                count['trials'] += 1
                residuals = [[sum(v[m*d+r[t-d]] for d in range(L+1))%q
                              for t in range(s,len(r))] for r in y]
                if all(len({(x-y)%q for x,y in zip(r,residuals[1])})==1 for r in residuals):
                    accepted.add(v[:m])
            assert len(accepted)==q**report['dim']
            assert all(field.accepts(rows,v,q) for v in accepted)
            count['tiny'] += 1
    return count


def plants():
    rng = Random(713)
    books = controls.load()
    bases = frames.decks()
    counts = Counter()
    for (name,f,u),L,q in itertools.product(frames.MACHINES,(2,6,9),(2,3)):
        for lang in (['EN'] if q==3 else ['EN','FI']):
            x,_,_ = controls.draw(books,rng,f,q,lang)
            h = [[rng.randrange(q) for _ in range(82//q)] for _ in range(L)]
            k = [rng.randrange(q) for _ in range(max(map(len,x)))]
            offsets = [rng.randrange(q) for _ in x]
            assert len(set(offsets))>=2
            tags = [[rng.randrange(q) if t<L else
                     (k[t]+offsets[i]+sum(h[d][r[t-1-d]] for d in range(L)))%q
                     for t in range(len(r))] for i,r in enumerate(x)]
            table,y = controls.table_and_ranks(rng,x,tags,q)
            controls.roundtrip(bases[name],f,u,y,table,x)
            v = tuple(tag for _,tag in table)
            for s in (L,22 if f=='F2' else 24):
                rows = direct(y,L,s,q)
                assert field.accepts(rows,v,q)
                replay.compare(explicit(y,L,s,q),rows,v,q)
                counts['projections'] += 1
            counts[f'{lang}{q}'] += 1
            counts['characters'] += sum(map(len,x))
    return counts


def audit_tie():
    msgs = frames.inputs()
    y,bad = frames.packet(frames.decks()['D'],'F3',0,msgs)
    b = replay.explicit(y,2,1,1,'fixed',24)
    signatures = list(zip(*b))
    sizes = Counter(signatures)
    majority,n = sizes.most_common(1)[0]
    assert n==41
    # Binary balance requires every other class opposite the 41-class.
    other = [int(x!=majority) for x in signatures]
    p = {}
    for row in b:
        p[max(i for i,v in enumerate(row) if v)] = row
    for i in sorted(p,reverse=True):
        if other[i]:
            other = [u^v for u,v in zip(other,p[i])]
    assert any(other)
    # A shorter parity witness, if present.
    reps = [signatures.index(sig) for sig in sizes if sig!=majority]
    for i,j,k in itertools.combinations(reps,3):
        if all(r[i]^r[j]^r[k]^r[signatures.index(majority)]==0 for r in b):
            return [signatures.index(majority),i,j,k]
    return 'nonzero residual'


def eye():
    start = perf_counter()
    msgs = frames.inputs()
    bases = frames.decks()
    data = {}
    for machine in frames.MACHINES:
        name,f,u = machine
        y,bad = frames.packet(bases[name],f,u,msgs)
        assert not bad
        for q in (2,3):
            for cut in (False,True):
                results = []
                for L in range(1,11):
                    s = (22 if f=='F2' else 24) if cut else L
                    r,_ = one(y,L,s,q)
                    results.append(r)
                assert sorted(r['dim'] for r in results)==[r['dim'] for r in results]
                label = run.key(machine)+'_'+str(q)+'_'+('late' if cut else 'start')
                data[label] = results
                print(label,[(r['dim'],r['largest'],r['status']) for r in results if r['dim']>1],
                      round(perf_counter()-start,3),flush=True)
    return dict(cells=data,tie=audit_tie())


def clean_null(msgs,rng):
    out = []
    for msg in msgs:
        tail = msg[25:]
        while True:
            rng.shuffle(tail)
            if all(x!=y for x,y in zip([msg[24]]+tail,tail)):
                break
        out.append(msg[:25]+tail)
    return out


if __name__=='__main__':
    start = perf_counter()
    if sys.argv[1]=='controls':
        record = dict(tiny=small(),plants=plants())
        print(record)
    elif sys.argv[1]=='eye':
        record = eye()
    else:
        raise ValueError
    record['seconds'] = round(perf_counter()-start,3)
    print(record['seconds'])
    frames.save('lags_'+sys.argv[1]+'.json',record)
