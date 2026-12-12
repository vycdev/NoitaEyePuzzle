"""Replay via the straight-tail formula and quantify route confounding."""
import csv
import hashlib
import json
import random
import time
from collections import Counter
from functools import lru_cache

import maze as m

ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '+''.join(chr(i) for i in range(33,112) if i not in range(65,91))
NAMES = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()


def order(h, r):
    assert h>=7
    if r=='DLLU':
        return [0,1,h-1,h-3,h-4,h-2]+list(range(2,h-4))
    if r=='ULLD':
        return [0,h-1,h-3,h-5,h-4,h-2]+list(range(1,h-5))
    assert r=='rows'
    return list(range(h))


@lru_cache(None)
def slots(n,r):
    a = [None]*n
    k = 0
    for j in [3,0,1,2]:
        for y in order(len(range(j,n,4)),r):
            a[j+4*y] = k
            k += 1
    assert sorted(a)==list(range(n))
    return a


def packet():
    by = {s:[] for s in NAMES}
    with open('data/derived/trigrams.csv') as f:
        for row in csv.DictReader(f):
            v = by[row['message']]
            assert len(v)==int(row['index'])
            v.append(int(row['digits_base5'],5))
    chart = sorted({x for row in by.values() for x in row[1:]})
    assert chart==list(range(83)) and all(row[1]==66 for row in by.values())
    return [[chart.index(x) for x in row[2:]] for row in by.values()]


def shuffled(data,tag,case,keep):
    rng = random.Random(int(hashlib.sha256(('W503|%s|%d'%(tag,case)).encode()).hexdigest(),16))
    for row in data:
        while True:
            tail = row[keep:]
            rng.shuffle(tail)
            z = row[:keep]+tail
            if all(x!=y for x,y in zip([66]+z,z)):
                yield z
                break


def read(c,a):
    shifts = (-12,-22,-24,0) if a[-1]=='+' else (12,22,24,0)
    z = [ABC[(x+shifts[i%4])%83] for i,x in enumerate(c)]
    return ''.join(z[i] for i in slots(len(c),a[:-1]))


def longest(s):
    k = best = 0
    start = None
    for i,c in enumerate(s):
        k = k+1 if c.isalpha() or c==' ' else 0
        if k>best:
            best,start = k,i+1-k
    return best,start


def trial(data,check=None):
    rows = list(data)
    best = [None,0,None,None]
    for a in m.MENU:
        ts = [read(c,a) for c in rows]
        if check:
            assert ts==check[a]['text']
        for j,s in enumerate(ts):
            n,k = longest(s)
            if n>best[1]:
                best = [a,n,j,k]
    return best


def shared(u,v):
    # Project each address in u to its plaintext index in v.
    where = {k:i for i,k in enumerate(v)}
    seq = [where[k] for k in u]
    hit = [0]*4
    longest_run = run = 1
    for j,(x,y) in enumerate(zip(seq,seq[1:])):
        if y==x+1:
            run += 1
            hit[j%4] += 1
            longest_run = max(longest_run,run)
        else:
            run = 1
    assert sum(hit)==len(set(zip(u,u[1:])) & set(zip(v,v[1:])))
    return hit,longest_run


def main():
    start = time.perf_counter()
    for h in range(7,257):
        for r in ['DLLU','ULLD','rows']:
            assert order(h,r)==[x//4 for x in m.path(4*h,r)[:h]]
    data = packet()
    rec = json.loads((m.OUT/'trial.json').read_text())
    w = trial(data,rec['actual'])
    assert w==rec['winner']
    for i,prev in enumerate(rec['null'],1):
        assert trial(shuffled(data,'N',i,0))==prev
    ref = [trial(shuffled(data,'H24',i,23)) for i in range(1,1000)]
    hist = Counter(x[1] for x in ref)
    tail = (1+sum(x[1]>=w[1] for x in ref))/1000
    print(hist,tail)
    joins = {}
    for a,b in [('DLLU','ULLD'),('DLLU','rows'),('ULLD','rows')]:
        j = [shared(slots(n,a),slots(n,b)) for n in m.SIZES]
        joins[a+' vs '+b] = j
        print(a,b,list(map(sum,zip(*(q[0] for q in j)))),[q[1] for q in j])
    plants = list(m.verse())
    controls = {}
    for a in m.MENU:
        z = [m.encode([ABC.index(c) for c in p],a) for p in plants]
        controls[a] = {}
        for b in m.MENU:
            texts = [read(row,b) for row in z]
            eq = sum(p==q for p,q in zip(plants,texts))
            assert eq==(18 if a==b else 0)
            controls[a][b] = [eq,[max(longest(s)[0] for s in texts[i:i+9]) for i in (0,9)]]
        print(a,controls[a])
    result = dict(joins=joins,H24=hist,p=tail,controls=controls,seconds=time.perf_counter()-start)
    print(result['seconds'])
    (m.OUT/'joins.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__=='__main__':
    main()
