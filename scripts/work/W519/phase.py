"""Simultaneous necessary support bounds. No key search or text output."""
from time import perf_counter
from itertools import product
from struct import unpack
import json
from trial import OUT, ABC, CLOCK, read, book, SIZES, route
from projection import local, SETS
from replay import SHIFTS


MODES = list(product([1,-1],[1,-1],range(30)))
N = len(MODES)
UNIT = sum(1<<(16*i) for i in range(N))
TOP = UNIT<<15
GOOD = SETS[-1]


def lanes(x):
    return unpack('<120H',x.to_bytes(N*2,'little'))


def low(x,y):
    # All digits are below 2^15, so each subtraction is borrow-free.
    keep_y = (((x|TOP)-y)&TOP)>>15
    mask = keep_y*65535
    return x ^ ((x^y)&mask)


def table():
    values = []
    for r in range(30):
        row = []
        for y in range(83):
            packed = sum(1<<(16*k) for k,(sign,d,t) in enumerate(MODES)
                         if (y-sign*SHIFTS[(t+d*r)%30])%83 not in GOOD)
            expected = []
            for sign,d,t in MODES:
                v = ABC[(y-sign*ABC.index(CLOCK[(t+d*r)%30]))%83]
                expected.append(not (v.isalpha() or v in ' ,.!?:;\'"-'))
            assert lanes(packed)==tuple(expected)
            row.append(packed)
        values.append(row)
    return values


def summarize(rows,w,v,tab,audit):
    n = sum(map(len,rows))
    assert n<32767
    lens = list(map(len,rows))
    flat = sum(rows,[])
    residues = [i%30 for length in lens for i in range(length)]
    cols = [i%v for length in lens for i in range(length)]
    wire = sum(tab[r][y] for r,y in zip(residues,flat))
    mid = 0
    seconds = []
    for b in range(v):
        states = []
        scores = []
        for links in local(v,b,lens,False):
            state = {j:flat[i] for j,i in links}
            states.append(state)
            scores.append(sum(tab[residues[j]][y] for j,y in state.items()))
        best = minvec(scores,n,audit)
        mid += best
        seconds.append(states)
    source = 0
    for a in range(w):
        buckets = [[] for _ in range(v)]
        for links in local(w,a,lens,True):
            parts = [[] for _ in range(v)]
            for j,i in links:
                parts[cols[j]].append((j,tab[residues[i]]))
            for b,entries in enumerate(parts):
                buckets[b].append(entries)
        for b,options in enumerate(buckets):
            values = (sum(t[state[j]] for j,t in links)
                      for links in options for state in seconds[b])
            source += minvec(values,n,audit)
    return [lanes(packed) for packed in (source,mid,wire)]


def minvec(seq,n,audit):
    result = n*UNIT
    if audit:
        direct = [n]*N
    for x in seq:
        result = low(result,x)
        if audit:
            direct = list(map(min,direct,lanes(x)))
    if audit:
        assert lanes(result)==tuple(direct)
    return result


def test(tab):
    rows = [[(n+23*i)%83 for i in range(n)] for n in (6,8,11)]
    for w,v in [(3,2),(2,3)]:
        src,mid,wire = summarize(rows,w,v,tab,True)
        for k,(sign,d,t) in enumerate(MODES):
            # One supplied first and last order at each phase.
            for j,limit in enumerate([src,mid,wire]):
                total = 0
                for row in rows:
                    idx = list(range(len(row)))
                    for width in [w,v][j:]:
                        idx = [x for c in reversed(range(width)) for x in idx[c::width][::-1]]
                    total += sum((y-sign*SHIFTS[(t+d*i)%30])%83 not in GOOD for y,i in zip(row,idx))
                assert total>=limit[k]
    # Use two deliberately different shifts for full-size clean controls.
    for lang,w,v,a,k in [('EN',4,10,'BDLZ',37),('FI',10,4,'LZBD',94)]:
        stream = book(lang)
        rows = []
        sign,d,t = MODES[k]
        for n in SIZES:
            p,stream = stream[:n],stream[n:]
            rows.append([(p[i]+sign*SHIFTS[(t+d*i)%30])%83 for i in route(n,a)])
        assert summarize(rows,w,v,tab,False)[0][k]==0


def main():
    start = perf_counter()
    tab = table()
    test(tab)
    reference = json.loads((OUT/'projection.json').read_text())
    out = {}
    for w,v in [(4,10),(10,4)]:
        sets = summarize(read()[2],w,v,tab,True)
        assert sets[0][0]==reference[str(w)]['pair'][-1]
        out[str(w)] = [dict(minimum=min(x),maximum=max(x),positive=sum(y>0 for y in x),
                            literal=x[0]) for x in sets]
        print(w,out[str(w)],flush=True)
    out['seconds'] = perf_counter()-start
    print(out['seconds'])
    (OUT/'phase.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
