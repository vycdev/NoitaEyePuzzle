"""Independent clock, rank, training, census, winner and round-trip checks."""
from collections import Counter
import math

LENS = (98,102,117,101,136,123,118,119,113)
CHART = [list(range(p))+list(range(p+1,83)) for p in range(83)]


MULT = tuple(range(8,0,-1))


def ancestry(leaves,depth=0):
    if len(leaves)==1:
        return {leaves[0]:[]}
    i=len(leaves)//2
    left,right=leaves[:i],leaves[i:]
    paths={**ancestry(left,depth+1),**ancestry(right,depth+1)}
    for path in paths.values():
        path.append((depth,frozenset(leaves),frozenset(left)))
    return paths


PATHS=ancestry(list(range(82)))


def scan(row,a,b,inverse,trace=None):
    deck=list(range(82))
    out=[]
    for tick,v in enumerate(row,1):
        x=deck[v] if inverse else v
        out.append(x if inverse else deck.index(x))
        # Work from deepest split up. Find the two live blocks by membership.
        for depth,whole,left in PATHS[x]:
            if (x+tick+depth*a)%(1+b):
                continue
            start=next(i for i,y in enumerate(deck) if y in whole)
            stop=start+len(whole)
            cut=start+(len(left) if deck[start] in left else len(whole)-len(left))
            deck[start:stop]=deck[cut:stop]+deck[start:cut]
        if trace is not None:
            trace.append(bytes(deck))
    return out


def invert(wire,key):
    a,b,h = key
    out = []
    for body in wire:
        assert body[0]==66
        row = []
        shift = 0
        for prev,z in zip(body,body[1:]):
            shift = (shift+17)%82
            row.append((CHART[prev].index(z)-shift)%82)
        out.append([h]+scan(row,a,b,True))
    return out


def forward(text,key):
    a,b,h = key
    assert a in MULT and 1<=b<=8 and h in range(29)
    out = []
    for body in text:
        assert body[0]==h and all(x in range(82) for x in body)
        r = [66]
        shift = 0
        for z in scan(body[1:],a,b,False):
            shift = (shift+17)%82
            r.append(CHART[r[-1]][(z+shift)%82])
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
    for p in [(i,j) for j in range(8,0,-1) for i in MULT]:
        rows = invert(wire,(*p,0))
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
                results.setdefault((*p,h),{})[lang] = math.fsum(points+suffix)/1000
    assert minimum==out["minimum"]
    values = {k:max(v.values()) for k,v in results.items()}
    top = max(values.values())
    keys = sorted(k for k in results if values[k]==top)
    assert len(values)==out['searched']==out['shortlisted']==1856
    assert top==out['best'] and list(map(list,keys))==out['winners']
    assert max(v for k,v in values.items() if k[:2]!=keys[0][:2])==out['runner_pair']
    texts = {tuple(map(bytes,invert(wire,k))) for k in keys}
    assert len(texts)==out['distinct']
    o = out['offer']
    if len(texts)>1:
        assert o is None
    else:
        key = keys[0]
        assert o['key']==list(key) and o['text']==list(map(list,texts.pop()))
        assert forward(o['text'],o['key'])==wire
        assert o['scores']==results[key]=={l:score(o['text'],t) for l,t in replay.items()}
        assert o['language']==('EN' if o['scores']['EN']==top else 'FI')
    return len(values)
