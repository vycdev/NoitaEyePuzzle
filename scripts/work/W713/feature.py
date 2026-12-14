"""Minimum number of independent history features at the first open lag."""
from collections import Counter
import ctypes as C
from hashlib import sha256
from itertools import product
from random import Random
from time import perf_counter,process_time
import json

import controls
import field
import frames
import lags
import replay
import run

LIB = C.CDLL(str(frames.ROOT/'generated/work_W713/feature.dylib'))
for fn in (LIB.combinations,LIB.transposed):
    fn.argtypes = [C.c_int]*4+[C.c_char_p,C.POINTER(C.c_ubyte)]
    fn.restype = C.c_int


def relations(q,L):
    for k in range(L):
        for v in product(range(q),repeat=k):
            yield v[::-1]+(1,)+(0,)*(L-1-k)


def ranks(q,L,m,bases):
    count = (q**L-1)//(q-1)
    d = len(bases[0])
    assert d==len(bases[1]) and 0<d<=128
    out = (C.c_ubyte*count)()
    a,b = bases
    direct = bytes(v[j*m+i] for j in range(1,L+1) for i in range(m) for v in a)
    other = bytes(x for j in range(1,L+1) for v in b for x in v[j*m:(j+1)*m])
    assert len(direct)==len(other)==m*d*L
    assert LIB.combinations(q,L,m,d,direct,out)==count
    first = bytes(out)
    assert LIB.transposed(q,L,m,d,other,out)==count
    assert first==bytes(out)
    return first


def kernel(y,L,s,q,m=82):
    # Drop coordinate 0 in every block of m, then solve the rectangle
    # equations by back substitution, keeping H as well as T.
    u = m-1
    n = u*(L+1)
    pivots = [None]*n
    for a,b in lags.rows_for(y,L,s,q,m):
        def remove(mask):
            return sum(1<<(j-j//m-1) for j in field.indices(mask) if j%m)
        field.insert(pivots,(remove(a),remove(b)),q)
    dim,forms = field.coordinates(pivots,q)
    primary = [field.unpack(r,n) for r in field.transpose(forms,dim)]
    # Independently stack raw clock + offset + history + tag incidences
    # in rank-major order, with T last in each rank. Reverse panels.
    keys = [0]*max(map(len,y))
    off = [0]*len(y)
    cols = [0]*n
    c = 0
    for i,r in enumerate(reversed(y)):
        for t in range(s,len(r)):
            z = 1 << (c if q==2 else 3*c)
            off[i] += z
            keys[t] += z
            for dt in range(L+1):
                idx = r[t-dt]
                if idx:
                    cols[(idx-1)*(L+1)+L-dt] += z
            c += 1
    raw = replay.kernel(q,n,c,off+keys,cols)
    second = [tuple(v[i*(L+1)+L-dt] for dt in range(L+1) for i in range(u)) for v in raw]
    assert len(second)==dim
    assert all(field.accepts(pivots,v,q) for v in second)
    return primary,second


def restricted(q,L,m,basis,coeff):
    d = len(basis)
    p = [None]*d
    for i in range(m):
        field.insert(p,field.packed(((k,sum(c*v[(j+1)*m+i] for j,c in enumerate(coeff)))
                                     for k,v in enumerate(basis)),q),q)
    before = p.count(None)
    for i in range(m):
        field.insert(p,field.packed(((k,v[i]) for k,v in enumerate(basis)),q),q)
    return d-before,before-p.count(None)


def tiny():
    rng = Random(713)
    count = Counter()
    for q,L in product((2,3),(1,2,3)):
        for i in range(20):
            m,d = rng.randrange(2,7),rng.randrange(1,5)
            a = [tuple(rng.randrange(q) for _ in range(m*(L+1))) for _ in range(d)]
            got = ranks(q,L,m,(a,a[::-1]))
            for coeff,r in zip(relations(q,L),got):
                vectors = [[sum(c*v[(j+1)*m+i] for j,c in enumerate(coeff))%q
                            for i in range(m)] for v in a]
                image = {tuple(sum(x*z for x,z in zip(vals,coord))%q for coord in zip(*vectors))
                         for vals in product(range(q),repeat=d)}
                assert len(image)==q**r
                assert restricted(q,L,m,a,coeff)[0]==r
                count['small'] += 1
        for i in range(4):
            y = [[rng.randrange(4) for _ in range(t)] for t in (L+3,L+4,L+2)]
            bases = kernel(y,L,L,q,4)
            assert ranks(q,L,3,bases)
            count['small_system'] += 1
    return count


def plants():
    rng = Random(713)
    books = controls.load()
    bases = frames.decks()
    stats = Counter()
    for (name,f,u),L,q in product(frames.MACHINES,(8,9),(2,3)):
        s = 9 if L==9 else (22 if f=='F2' else 24)
        for lang in (['EN'] if q==3 else ['EN','FI']):
            x,_,h = controls.draw(books,rng,f,q,lang)
            n = max(map(len,x))
            a = [rng.randrange(q) for _ in range(L-1)]+[1]
            k = [rng.randrange(q) for _ in range(n)]
            o = [rng.randrange(q) for _ in x]
            tags = [[rng.randrange(q) if t<s else
                     (k[t]+o[i]+sum(h[r[t-d-1]]*a[d] for d in range(L)))%q
                     for t in range(len(r))] for i,r in enumerate(x)]
            table,y = controls.table_and_ranks(rng,x,tags,q)
            controls.roundtrip(bases[name],f,u,y,table,x)
            v = [(t-table[0][1])%q for _,t in table[1:]]
            for c in a:
                v.extend((c*(h[table[0][0]]-h[i]))%q for i,_ in table[1:])
            assert any(v[:81])
            # Use only the known solution line, not all nuisance directions
            # on unobserved rank coordinates.
            for row in lags.rows_for(y,L,s,q):
                def total(bits):
                    return sum(v[j-j//82-1] for j in field.indices(bits) if j%82)
                assert (total(row[0])-total(row[1]))%q==0
            values = ranks(q,L,81,([v],[v]))
            assert values.count(0)==(q**(L-1)-1)//(q-1)
            stats[lang+str(q)] += 1
            stats['characters'] += sum(map(len,x))
    return stats


def zero_tags(basis,q,m):
    """Subspace with zero T. It measures dependencies that change H only."""
    d = len(basis)
    p = [None]*d
    for i in range(m):
        field.insert(p,field.packed(((k,v[i]) for k,v in enumerate(basis)),q),q)
    dim,forms = field.coordinates(p,q)
    directions = []
    for r in field.transpose(forms,dim):
        x = field.unpack(r,d)
        v = tuple(sum(a*b for a,b in zip(x,col))%q for col in zip(*basis))
        assert not any(v[:m])
        directions.append(v)
    return directions


def main():
    before,wall = process_time(),perf_counter()
    tests = dict(tiny=tiny(),plants=plants())
    print(tests,flush=True)
    data = {}
    bases = frames.decks()
    msgs = frames.inputs()
    for machine in frames.MACHINES:
        name,f,u = machine
        y,bad = frames.packet(bases[name],f,u,msgs)
        assert not bad
        for q,L in product((2,3),(8,9)):
            s = 9 if L==9 else (22 if f=='F2' else 24)
            both = kernel(y,L,s,q)
            d = len(both[0])
            got = ranks(q,L,81,both)
            nuisance = [zero_tags(b,q,81) for b in both]
            d0 = len(nuisance[0])
            assert len(nuisance[1])==d0
            null = ranks(q,L,81,nuisance) if d0 else bytes(len(got))
            projected = bytes(d-r-(d0-r0) for r,r0 in zip(got,null))
            first = next((a for a,r in zip(relations(q,L),projected) if r),None)
            if first:
                checks = [restricted(q,L,81,b,first) for b in both]
                assert checks[0]==checks[1] and checks[0][1]>0
            z = dict(n=len(got),dim=d,ranks=Counter(got),nuisance=d0,
                     dimensions=Counter(projected),first_nonconstant=first,
                     rank_hash=sha256(got).hexdigest(),tag_hash=sha256(projected).hexdigest())
            label = run.key(machine)+f'_{q}_{L}'
            print(label,d,z['ranks'],round(process_time()-before,3),flush=True)
            data[label] = z
    frames.save('feature.json',dict(controls=tests,cells=data,cpu=round(process_time()-before,3),
                seconds=round(perf_counter()-wall,3)))


if __name__=='__main__':
    main()
