"""Check W643's rational-coefficient obstructions. Python standard library only."""
import csv
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
P = 257


def payloads():
    names = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
    raw = {name: [] for name in names}
    with (ROOT / 'data/derived/trigrams.csv').open() as f:
        for record in csv.DictReader(f):
            row = raw[record['message']]
            assert int(record['index']) == len(row)
            value = int(record['digits_base5'], 5)
            assert value == int(record['value'])
            row.append(value)
    chart = sorted({x for row in raw.values() for x in row[1:]})
    assert len(chart) == 83
    rows = [[chart.index(x) for x in row[1:]] for row in raw.values()]
    assert all(w[:2] == [66, 5] and all(x != y for x, y in zip(w, w[1:])) for w in rows)
    # Large-offset argument drops the extra common sign 5.
    assert len({len(w) for w in rows}) == 9
    assert [w[2] for w in rows] == [48]*3 + [49]*6
    assert [w[-1] for w in rows] == [48, 18, 34, 16, 24, 70, 19, 30, 41]
    return [w[1:] for w in rows]


def product(word, slope, offset, q):
    a,b,c,d = 1,0,0,1
    for x in word:
        z = (x*slope+offset) % q
        a,b,c,d = (a*z+c)%q, (b*z+d)%q, a,b
    return a,b,c,d


def integral(rows, a, b):
    # For residue zero the additive commutator is divisible by slope.
    factor = 1 if a else P
    q = factor*P
    slope = a or P
    u,v,w,z = product(rows[0], slope, b, q)
    relative = []
    for row in rows[1:]:
        r,s,t,h = product(row, slope, b, q)
        # adj(first) times current.
        A,B,C,D = (z*r-v*t)%q, (z*s-v*h)%q, (u*t-w*r)%q, (u*h-w*s)%q
        for e,f,g,k in relative:
            # Additive commutator is traceless.
            l = (B*g-f*C) % q
            m = (f*(A-D)+B*(k-e)) % q
            n = (C*(e-k)+g*(D-A)) % q
            assert l%factor == m%factor == n%factor == 0
            if ((l//factor)**2+(m//factor)*(n//factor)) % P:
                return len(relative)+2
        relative.append((A,B,C,D))
    return 0


def column(word, r, v, a, b):
    # Input variable is t/H. First transition is a translation.
    a = (a+(word[0]-r)*b) % P
    i = 1
    while i < len(word):
        x = word[i]-r
        if x == 0 and i+1 < len(word):
            y = word[i+1]-r
            if v is None:
                a,b = y*a%P, a
            else:
                h = (v*a+b)%P
                a,b = (a+y*h)%P, h
            i += 2
        else:
            a,b = a*x%P, a
            i += 1
    return a,b


def obstruct(words, r, v):
    constraints = []
    for word in words:
        a,c = column(word, r, v, 1, 0)
        b,d = column(word, r, v, 0, 1)
        if not (a or b or c or d) or (a*d-b*c)%P:
            continue
        kernel = (-b,a) if a or b else (-d,c)
        image = (a,c) if a or c else (b,d)
        constraints.append((kernel,image))
    # Enumerate kernel classes and discard their constraints. Two different
    # images among the others preclude that start. A different start has
    # to satisfy every image constraint and is therefore also impossible.
    if not constraints:
        return False
    for (a,b),_ in constraints:
        candidates = [(u,v) for (c,d),(u,v) in constraints if (a*d-b*c)%P]
        if len(candidates)<2:
            return False
        x,y = candidates[0]
        if all((x*v-y*u)%P == 0 for u,v in candidates):
            return False
    return True


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    start = time.monotonic()
    rows = payloads()
    counts = [[0]*10 for _ in range(2)]
    for a in range(P):
        for b in range(P):
            counts[int(a != 0)][integral(rows,a,b)] += 1
    print('Integral residues by last panel needed', counts, flush=True)
    groups = []
    for n,I in [(1,range(9)), (4,range(3,9)), (23,range(3)), (19,range(6,9))]:
        assert len({tuple(rows[i][:n]) for i in I}) == 1
        groups.append([rows[i][n:] for i in I])
    large = [0]*len(groups)
    for r in range(P):
        for v in ([None]+list(range(P)) if r < 83 else [None]):
            for j,words in enumerate(groups):
                if obstruct(words,r,v):
                    large[j] += 1
                    break
            else:
                raise ValueError((r,v))
    assert sum(large) == 21588
    assert not counts[0][0] and not counts[1][0]
    out = dict(integral=counts, large_slope=large, seconds=time.monotonic()-start)
    print(out)
    (ROOT / 'results/work/W643/certificate.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__ == '__main__':
    main()
