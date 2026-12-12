"""Supplied witnesses only. No imports from the selector."""
from collections import Counter
import math

LENGTHS = [98,102,117,101,136,123,118,119,113]


def contract(wire):
    assert list(map(len,wire)) == LENGTHS
    assert set(sum(wire,[])) == set(range(83))
    for b in wire:
        assert b[0] == 66 and all(type(x) is int for x in b)
        assert all(x != y for x,y in zip(b,b[1:]))


def coefficients():
    # Advance M^i over the integers, acting on column (v,u).
    m = ((1,1),(1,0))
    p = ((1,0),(0,1))
    for _ in range(135):
        yield p[1]
        p = tuple(tuple(a*x+b*y for x,y in zip(*m)) for a,b in p)


def shifts(key):
    u,v,h = key
    assert u in range(82) and v in range(82) and h in range(29)
    return [(x*v+y*u)%82 for x,y in coefficients()]


def emit(text,key):
    assert list(map(len,text)) == LENGTHS
    clock = shifts(key)
    wire = []
    for row in text:
        assert row[0] == key[2] and all(x in range(82) for x in row)
        b = [66]
        for x,t in zip(row[1:],clock):
            labels = list(range(83))
            labels.remove(b[-1])
            b.append(labels[(x+t)%82])
        wire.append(b)
    contract(wire)
    return wire


def invert(wire,key):
    clock = shifts(key)
    text = []
    for b in wire:
        row = [key[2]]
        for a,c,t in zip(b,b[1:],clock):
            ring = [i for i in range(83) if i != a]
            row.append((ring[t:]+ring[:t]).index(c))
        text.append(row)
    return text


def score(text,counts):
    scores,invalid = {},{}
    for lang,width in [('EN',26),('FI',29)]:
        freq = Counter({tuple(row[:4]):row[4] for row in counts[lang]})
        ctx = Counter()
        for q,n in freq.items():
            ctx[q[:3]] += n
        terms = []
        bad = 0
        for row in text:
            for i in range(len(row)-3):
                q = tuple(row[i:i+4])
                if max(q) < width:
                    terms.append(math.log((1+freq[q])/(width+ctx[q[:3]])))
                else:
                    bad += 1
                    terms.append(math.log(1e-9))
        assert len(terms) == 1000
        scores[lang] = math.fsum(terms)/1000
        invalid[lang] = bad
    return scores,invalid


def verify(wire,out,counts):
    contract(wire)
    assert not out.get('cap') and out['cpu'] < 180 and out['searched']==194996
    hist = dict(out['histogram'])
    assert sum(hist.values()) == 82**2 and min(hist)==out['minimum']
    assert 29*hist[min(hist)] == out['shortlisted']
    keys = out['winners']
    assert len(set(map(tuple,keys))) == len(keys) >= 1
    assert (out['offer'] is None) == (len(keys)>1)
    records = []
    for key in keys:
        text = invert(wire,key)
        assert emit(text,key) == wire
        bad = [sum(x>=29 for x in b[1:]) for b in text]
        assert sum(bad)==out['minimum']
        scores,invalid = score(text,counts)
        assert max(scores.values())==out['best']
        if out['offer']:
            assert out['offer']==dict(text=text,key=key,scores=scores,
                                      language=max(scores,key=scores.get))
        records.append(dict(key=key,nonletters=bad,scores=scores,invalid=invalid))
    return records
