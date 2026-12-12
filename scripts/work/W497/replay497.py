"""Independent clock, rank, training, census, winner and round-trip checks."""
from collections import Counter
import math

LENS = (98,102,117,101,136,123,118,119,113)
CHART = [list(range(p))+list(range(p+1,83)) for p in range(83)]


def mul(a,b):
    return tuple(sum(a[2*i+k]*b[j+2*k] for k in (0,1)) % 82
                 for i in (0,1) for j in (0,1))


def power(n):
    x,y = (1,0,0,1),(0,1,1,1)
    while n:
        if n & 1:
            x = mul(x,y)
        n //= 2
        y = mul(y,y)
    return x[:2]


COEF = [power(n) for n in range(135)]


def shift(key):
    u,v = key[:2]
    return [(u*a+v*b)%82 for a,b in COEF]


def invert(wire,key):
    s = shift(key)
    return [[key[2]]+[(CHART[b[i-1]].index(b[i])-s[i-1])%82 for i in range(1,len(b))]
            for b in wire]


def forward(text,key):
    u,v,h = key
    assert u in range(82) and v in range(82) and h in range(29)
    s = shift(key)
    packet = []
    for b in text:
        assert b[0] == h
        row = [66]
        for i,x in enumerate(b[1:]):
            assert x in range(82)
            row.append(CHART[row[-1]][(x+s[i])%82])
        packet.append(row)
    return packet


def recount(books, counts):
    tables = {}
    for lang,size in [('FI',29),('EN',26)]:
        freq,ctx = Counter(),Counter()
        for n in range(1,17):
            t = books[lang][n]
            for i in range(3,len(t)):
                freq[t[i-3:i+1]] += 1
                ctx[t[i-3:i]] += 1
        assert [[*k,v] for k,v in sorted(freq.items())] == counts[lang]
        tables[lang] = (size,freq,ctx)
    return tables


def score(text, table):
    size,freq,ctx = table
    terms = []
    for row in text:
        b = bytes(row)
        for i in range(len(b)-3):
            q = b[i:i+4]
            terms.append(math.log((freq[q]+1)/(ctx[q[:3]]+size) if max(q)<size else 1e-9))
    assert len(terms) == 1000
    return math.fsum(terms)/1000


def other_counts(wire):
    # For each observed transition mark the 29 terms that would give a letter.
    allowed = [[0]*82 for _ in COEF]
    for b in wire:
        for i in range(1,len(b)):
            r = CHART[b[i-1]].index(b[i])
            for x in range(29):
                allowed[i-1][r-x] += 1
    return [1018-sum(a[t] for a,t in zip(allowed,shift((u,v))))
            for u in range(82) for v in range(82)]


def verify(wire,out,tables):
    assert tuple(map(len,wire)) == LENS
    assert all(b[0]==66 for b in wire) and set(sum(wire,[]))==set(range(83))
    assert out['cpu'] < 180 and out['searched']==194996
    costs = other_counts(wire)
    low = min(costs)
    assert low == out['minimum'] and costs.count(low)*29 == out['shortlisted']
    assert [tuple(x) for x in out['histogram']] == sorted(Counter(costs).items())
    results = {}
    for i,c in enumerate(costs):
        if c != low:
            continue
        for h in range(29):
            k = (*divmod(i,82),h)
            text = invert(wire,k)
            assert forward(text,k) == wire
            assert sum(x>=29 for b in text for x in b[1:]) == low
            results[k] = {l:score(text,t) for l,t in tables.items()}
    best = max(max(s.values()) for s in results.values())
    top = sorted(k for k,s in results.items() if max(s.values())==best)
    assert out['best']==best and out['winners']==list(map(list,top))
    if len(top)>1:
        assert out['offer'] is None
    else:
        k = top[0]
        o = out['offer']
        assert tuple(o['key'])==k and o['text']==invert(wire,k)
        assert o['scores']==results[k] and o['language']==min(l for l,s in results[k].items() if s==best)
    return len(results)
