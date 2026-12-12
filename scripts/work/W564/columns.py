"""Containment certificates by intersecting bitsets of (scale, translation)."""
from itertools import product
from time import perf_counter
import json
import trial as t

MODES = ('CC','CP','PC','PP')
BANKS = [list(range(30)), t.L, sorted(t.L+[t.A.index(x) for x in ".,!?'\":-"])]
assert list(map(len,BANKS)) == [30,45,53]


def plants():
    texts = list(t.base558.verse())
    for i in range(24):
        rd = t.rng('Force',i)
        mode = MODES[i%4]
        a,b = rd.randrange(83),rd.randrange(83)
        scale = rd.randrange(1,83)
        x = [[] for _ in range(9)]
        p = [texts[i//4%2][j*140:j*140+n-1] for j,n in enumerate(t.base558.LENS)]
        # Unknown wire contains plaintext multiplied by inverse(scale).
        q = [[v*pow(scale,-1,83)%83 for v in row] for row in p]
        for k in range(135):
            col = []
            for j,row in enumerate(q):
                if k<len(row):
                    z = row[k]
                    for typ,m,d in zip(mode,(a,b),(4,33)):
                        if k>=d:
                            z += m*(x if typ=='C' else q)[j][k-d]
                    col.append((j,z))
            bad = {((x[j][-1] if k else 66)-z)%83 for j,z in col}
            f = rd.choice(sorted(set(range(83))-bad))
            for j,z in col:
                x[j].append((z+f)%83)
        assert all(map(t.base558.legal,x))
        yield x,mode,a,b,scale,p


def columns(rows,mode,a,b):
    # Arbitrary per-time offset. Use 0 for missing inputs.
    vectors = []
    for c in rows:
        v = list(c)
        for k in range(len(c)):
            v[k] %= 83
            if k+4<len(c):
                v[k+4] -= a*(c if mode[0]=='C' else v)[k]
            if k+33<len(c):
                v[k+33] -= b*(c if mode[1]=='C' else v)[k]
        vectors.append(v)
    return [[v[k] for v in vectors if len(v)>k] for k in range(135)]


def masks(bank):
    return [sum(1<<((s-1)*83+(y-s*x)%83) for s in range(1,83) for y in bank)
            for x in range(83)]


def count_bits(n):
    return bin(n).count('1')


def survivors(cols,table):
    candidates = (1<<(82*83))-1
    for v in cols:
        possible = table[v[0]]
        for x in v[1:]:
            possible &= table[x]
        # Expand nonempty translation blocks to full blocks without crossing.
        lo = ((1<<(82*83))-1)//((1<<83)-1)
        hi = lo<<82
        hits = (((possible & ~hi)+ (hi-lo))|possible) & hi
        candidates &= (hits>>82)*((1<<83)-1)
        if not candidates:
            return 0
    return count_bits(candidates)//83


def exceptions(col,table):
    # Bit j = translation j covers >=k rows so far.
    allbits = (1<<83)-1
    levels = [allbits]+[0]*len(col)
    for i,x in enumerate(col):
        m = table[x]&allbits
        for j in range(i+1,0,-1):
            levels[j] |= m & levels[j-1]
    return levels.count(0)


def main():
    start = perf_counter()
    tables = [masks(b) for b in BANKS]
    for x,mode,a,b,scale,p in plants():
        cols = columns(x,mode,a,b)
        for k,col in enumerate(cols):
            assert len({(row[k]-scale*z)%83 for row,z in zip([r for r in p if k<len(r)],col)}) == 1
        assert all(survivors(cols,table) for table in tables)
    rows = t.base558.packet()[2]
    data = {}
    for mode in MODES:
        counts = [[0,0] for _ in BANKS]
        signed = []
        for a,b in product(range(83),repeat=2):
            cols = columns(rows,mode,a,b)
            for j,table in enumerate(tables):
                late = survivors(cols[66:],table)
                counts[j][1] += late
                if late:
                    counts[j][0] += survivors(cols,table)
        for a,b in product((-1,1),repeat=2):
            cols = columns(rows,mode,a,b)
            dist = [[exceptions(col,table) for col in cols] for table in tables]
            signed.append([[sum(v),sum(v[66:])] for v in dist])
        data[mode] = [counts,signed]
        print(mode,counts,signed,perf_counter()-start,flush=True)
    (t.DEST/'columns.json').write_text(json.dumps(dict(metrics=data,seconds=perf_counter()-start))+'\n')


if __name__=='__main__':
    main()
