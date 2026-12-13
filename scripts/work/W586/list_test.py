"""W586, conditional equality screen. Run from repository root with python3 -B."""
import hashlib
import itertools as it
import json
from collections import Counter, defaultdict
from pathlib import Path
import random
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'scripts/work/W117'))
from screen import read_eyes, PANELS

OUT = ROOT/'results/work/W586'
NOUNS = ('POND','TREE','LEDGE','SUN')
ORDERS = list(it.permutations(range(4)))
MODES = list(it.product(range(2),repeat=2))


def rng(arm,i):
    b = hashlib.sha256(f'W586|{arm}|{i}'.encode()).digest()
    return random.Random(int.from_bytes(b,'big'))


def legal(x):
    return all(a!=b for a,b in zip(x,x[1:]))


def data():
    x,y,h = read_eyes()
    assert x==y and tuple(x)==PANELS
    assert list(map(len,x.values()))==[98,102,117,101,136,123,118,119,113]
    ranks = sorted(set(it.chain(*x.values())))
    assert len(ranks)==83 and all(z[0]==66 and legal(z) for z in x.values())
    return tuple(bytes(map(ranks.index,z)) for z in x.values()),h


def shuffle(packet,g):
    ans = []
    for p in packet:
        tail = list(p[1:])
        while True:
            g.shuffle(tail)
            z = p[:1]+bytes(tail)
            if legal(z):
                ans.append(z)
                break
    return tuple(ans)


def words(i):
    pool = list(''.join(NOUNS))
    rng('text',i).shuffle(pool)
    return tuple(''.join(pool[a:b]) for a,b in [(0,4),(4,8),(8,13),(13,16)])


def lines(nouns,mode,order):
    keep,contract = mode
    parts = []
    for j,k in enumerate(order):
        s = str(j)+'ONE'*keep+('IN','IN','ON','UNDER')[k]+('#' if contract else 'THE')+nouns[k]
        part = ''
        for c in s:
            part += c.lower() if part.endswith(c) else c
        parts.append(part)
    return parts


def code(x):
    ids = {}
    return bytes(ids.setdefault(v,len(ids)) for v in x)


def scan(packet,nouns):
    # Index once per distinct full length. Split layouts are indexed by
    # their first entry, then checked jointly to retain all cross-bindings.
    hits = []
    concat = {}
    split = {}
    for m in MODES:
        for i,o in enumerate(ORDERS):
            parts = lines(nouns,m,o)
            t = ''.join(parts)
            n = len(t)
            c = code(t)
            if n not in concat:
                idx = defaultdict(list)
                for j,p in enumerate(packet):
                    for a in range(1,len(p)-n+1):
                        idx[code(p[a:a+n])].append((j,a))
                concat[n] = idx
            for j,a in concat[n].get(c,()):
                hits.append((m,i,0,j,a))
            l = len(parts[0])
            if l not in split:
                idx = defaultdict(list)
                for j,p in enumerate(packet[:6]):
                    for a in range(1,14):
                        idx[code(p[a:a+l])].append((j,a))
                split[l] = idx
            for j,a in split[l].get(code(parts[0]),()):
                obs = b''.join(p[a:a+len(s)] for p,s in zip(packet[j:],parts))
                if code(obs)==c:
                    hits.append((m,i,1,j,a))
    return sorted(hits)


def plant(packet,i):
    g = rng('plant',i)
    m = MODES[i%4]
    # Groups of four alternate layouts. Alternate left/right by eight.
    d = (i//4)%2
    j = g.randrange(6 if d else 9)
    parts = lines(NOUNS,m,ORDERS[i])
    t = ''.join(parts)
    a = (13 if d else len(packet[j])-len(t)) if (i//8)%2 else 1
    pos = [(j+k,a+b) for k,s in enumerate(parts if d else [t]) for b in range(len(s))]
    base = shuffle(packet,g)
    def write(seq):
        z = list(map(bytearray,base))
        for (u,v),x in zip(pos,seq):
            z[u][v] = x
        return tuple(map(bytes,z))
    while True:
        names = sorted(set(t))
        lut = dict(zip(names,g.sample(range(83),len(names))))
        x = list(map(lut.get,t))
        y = x.copy()
        if i%3==0:
            y[0] = lut['1']
        elif i%3==1:
            y[0] = lut['N']
        else:
            y[t.index('N')] = g.choice(sorted(set(range(83))-set(x)))
        p,q = write(x),write(y)
        if all(map(legal,p+q)):
            return p,q,(m,i,d,j,a)


def main():
    from replay import independent,raw,diagnose
    start = time.perf_counter()
    p,h = data()
    assert p==raw()
    controls = []
    for i in range(24):
        x,y,key = plant(p,i)
        a,b = scan(x,NOUNS),scan(y,NOUNS)
        assert a==independent(x,NOUNS) and b==independent(y,NOUNS)
        assert key in a and key not in b
        controls.append([key,len(a),len(b)])
    print('plants OK',flush=True)
    hits = scan(p,NOUNS)
    assert hits==independent(p,NOUNS)
    diag = diagnose(p)
    assert sum(r['hits'] for r in diag)==len(hits)
    print('eye',hits,flush=True)
    null = {}
    for arm in ['N1','text']:
        counts = []
        for i in range(999):
            q,w = (shuffle(p,rng(arm,i)),NOUNS) if arm=='N1' else (p,words(i))
            a = scan(q,w)
            assert a==independent(q,w)
            counts.append(len(a))
        null[arm] = dict(hist=Counter(counts),tail=(1+sum(v>=len(hits) for v in counts))/1000)
        print(arm,null[arm],flush=True)
    out = dict(hashes=h,plants=controls,hits=hits,null=null,rows=diag,seconds=time.perf_counter()-start)
    (OUT/'screen.json').write_text(json.dumps(out,indent=1)+'\n')
    print(out['seconds'])


if __name__=='__main__':
    main()
