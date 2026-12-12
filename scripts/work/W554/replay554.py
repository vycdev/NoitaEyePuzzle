"""Independent clock, rank, training, census, winner and round-trip checks."""
from collections import Counter
import math

LENS = (98,102,117,101,136,123,118,119,113)
CHART = [list(range(p))+list(range(p+1,83)) for p in range(83)]


def linked(n,step):
    """Circular doubly linked nodes. Receive a symbol, return the removed tag."""
    after = list(range(1,n))+[0]
    before = [n-1]+list(range(n-1))
    p = 0
    prev = yield
    for left in range(n,0,-1):
        for _ in range((prev+step-1)%left):
            p = after[p]
        j = p
        p = after[j]
        after[before[j]] = p
        before[p] = before[j]
        prev = yield j


def invert(wire,key):
    step,h = key
    out = []
    for b in wire:
        assert b[0]==66
        row = [h]+[None]*(len(b)-1)
        ring = linked(len(b)-1,step)
        next(ring)
        shift = 0
        for a,z in zip(b,b[1:]):
            shift = (shift+17)%82
            row[1+ring.send(a)] = (CHART[a].index(z)-shift)%82
        out.append(row)
    return out


def forward(text,key):
    step,h = key
    assert 1<=step<=32 and h in range(29)
    out = []
    for b in text:
        assert b[0]==h and all(x in range(82) for x in b)
        ring = linked(len(b)-1,step)
        next(ring)
        r = [66]
        shift = 0
        for _ in b[1:]:
            shift = (shift+17)%82
            j = ring.send(r[-1])
            r.append(CHART[r[-1]][(b[j+1]+shift)%82])
        out.append(r)
    return out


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


def verify(wire,out,replay):
    assert tuple(map(len,wire))==LENS and all(b[0]==66 for b in wire)
    assert set(sum(wire,[]))==set(range(83))
    results = {}
    minimum = 1027
    for p in range(32,0,-1):
        rows = invert(wire,(p,0))
        minimum = min(minimum,sum(x>28 for b in rows for x in b))
        for lang,(size,freq,ctx) in replay.items():
            def logp(q):
                if max(q)>=size:
                    return math.log(1e-9)
                return math.log((1+freq[q])/(size+ctx[q[:-1]]))
            bodies = list(map(bytes,rows))
            suffix = [logp(b[i-3:i+1]) for b in bodies for i in range(4,len(b))]
            for h in range(29):
                points = [logp(bytes([h])+b[1:4]) for b in bodies]
                results.setdefault((p,h),{})[lang] = math.fsum(points+suffix)/1000
    assert minimum==out["minimum"]
    values = {k:max(v.values()) for k,v in results.items()}
    top = max(values.values())
    keys = sorted(k for k in results if values[k]==top)
    assert len(values)==out['searched']==out['shortlisted']==928
    assert top==out['best'] and [[p,h] for p,h in keys]==out['winners']
    assert max(v for k,v in values.items() if k[0]!=keys[0][0])==out['runner_order']
    texts = {tuple(map(bytes,invert(wire,k))) for k in keys}
    assert len(texts)==out['distinct']
    o = out['offer']
    if len(texts)>1:
        assert o is None
    else:
        p,h = keys[0]
        assert o['key']==[p,h] and o['text']==list(map(list,texts.pop()))
        assert forward(o['text'],o['key'])==wire
        assert o['scores']==results[p,h]=={l:score(o['text'],t) for l,t in replay.items()}
        assert o['language']==('EN' if o['scores']['EN']==top else 'FI')
    return len(values)
