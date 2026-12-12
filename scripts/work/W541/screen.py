"""W541. Run from repository root with python3 -B."""
import csv, hashlib, json, random, sys, time
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean
from sample import sampler

sys.path.insert(0, 'scripts/work/W346')
from controls import (PANELS, NAMES, load_corpus, load_atlas, protected_positions,
                      no_doubles)

OUT = Path('results/work/W541')
E = load_corpus()
A = protected_positions(E, load_atlas()[0])
alphabet = sorted(set().union(*E))


def reconcile():
    messages = json.loads(Path('data/derived/messages.json').read_text())['messages']
    native = json.loads(Path('results/rowlayout_1824_20261126/LAYOUT.json').read_text())['messages']
    with open('data/derived/trigrams.csv') as f:
        rows = list(csv.DictReader(f))
    out = []
    for p, name in enumerate(NAMES):
        m, layout = messages[name], native[name]
        assert list(map(len, m['rows'])) == layout['row_widths']
        labels = []
        for r, pair in enumerate(layout['pairs']):
            u,v = m['rows'][2*r:2*r+2]
            assert pair['rows'] == [2*r, 2*r+1]
            start = len(labels)
            assert (len(u)+len(v)) % 3 == 0
            for k in range((len(u)+len(v))//3):
                j = 3*(k//2)
                a,b,c = (v[j+2],v[j+1],u[j+2]) if k%2 else (u[j],u[j+1],v[j])
                row = rows.pop(0)
                assert row['message'] == name and int(row['row_pair']) == r
                assert int(row['value']) == a*25+b*5+c == m['values'][len(labels)]
                assert row['type'] == ('down' if k%2 else 'up')
                labels.append(r)
            assert [start,len(labels)] == pair['full_interval']
            assert [max(0,start-1),len(labels)-1] == pair['body_interval']
        assert len(labels) == len(E[p])+1
        out.append(labels[1:])
    assert not rows
    return out


R = reconcile()


def geometry(w=12):
    starts, pairs = [], []
    for p, b in enumerate(E):
        s = [i for i in range(len(b)-w+1) if A[p].isdisjoint(range(i,i+w))]
        starts.append(s)
        pairs.append({(i,j): R[p][j]-R[p][i] for i,j in combinations(s,2)
                      if j-i>=w and R[p][j]!=R[p][i]})
    return starts, pairs


S,G = geometry()
near,far = [sum((d>3)==k for g in G for d in g.values()) for k in (0,1)]


def packing(g,w=12):
    # Every feasible set fits in floor(free cells/(2*w)) pairs.
    def search(edges, n):
        if not n:
            return []
        for t,(a,b) in enumerate(edges):
            rest = [(i,j) for i,j in edges[t+1:] if i>=a+w and
                    abs(i-b)>=w and abs(j-b)>=w]
            z = search(rest,n-1)
            if z is not None:
                return [(a,b)]+z
    edges = [e for e,d in g.items() if d<=3]
    cells = {i+k for e in edges for i in e for k in range(w)}
    for n in range(len(cells)//(2*w),-1,-1):
        z = search(edges,n)
        if z is not None:
            return z


packs = [packing(g) for g in G]


def rng(arm,case):
    return random.Random(int.from_bytes(hashlib.sha256(
        f'W541|{arm}|{case}'.encode()).digest(),'big'))


def groups(p,row):
    free = defaultdict(list)
    for i,r in enumerate(R[p]):
        if i not in A[p]:
            free[r if row else 0].append(i)
    return list(free.values())


blocks = [[groups(p,row) for p in range(9)] for row in (0,1)]


def shuffle(packet,row,rand):
    result = []
    for x,gs in zip(packet,blocks[row]):
        y = list(x)
        while True:
            for g in gs:
                vals = [x[i] for i in g]
                rand.shuffle(vals)
                for i,v in zip(g,vals):
                    y[i] = v
            if no_doubles(y):
                break
        result.append(tuple(y))
    return result


def canon(x):
    book = {}
    return tuple(book.setdefault(a,len(book)) for a in x)


def plant(base,offset,rand,placements=packs):
    result = []
    for p,x in enumerate(base):
        y = list(x)
        for i,j in placements[p]:
            while True:
                labels = rand.sample(alphabet,8)
                core = rand.choices(labels[:6],k=9)
                if not no_doubles(core):
                    continue
                z = y.copy()
                for s in (i,j):
                    f = rand.choices(labels,k=3)
                    z[s:s+12] = f[:offset]+core+f[offset:]
                if no_doubles(z) and canon(z[i:i+12])!=canon(z[j:j+12]):
                    y = z
                    break
        result.append(tuple(y))
    return result


def matrix(packet, offsets=(0,1,3), w=12, length=9, links=3, starts=S, geom=G):
    # Sparse bitmask of all eligible qualifying slices, 8 marks equal full.
    out = {}
    for p,(x,s,g) in enumerate(zip(packet,starts,geom)):
        index = defaultdict(list)
        for k in sorted({i+h for i in s for h in offsets}):
            a = x[k:k+length]
            if len(set(a))<=length-links:
                index[canon(a)].append(k)
        for group in index.values():
            for a,b in combinations(group,2):
                for t,h in enumerate(offsets):
                    i,j = a-h,b-h
                    if (i,j) in g:
                        key = (p,i,j)
                        out[key] = out.get(key,0) | (1<<t)
    for key in out:
        p,i,j = key
        x = packet[p]
        if canon(x[i:i+w])==canon(x[j:j+w]):
            out[key] |= 8
    return out


def replay(packet, offsets=(0,1,3),w=12,length=9,links=3):
    out = {}
    for p,x in enumerate(packet):
        def equalities(i,n):
            return frozenset((a,b) for b in range(n) for a in range(b)
                             if x[i+a]==x[i+b])
        slices = [equalities(i,length) for i in range(len(x)-length+1)]
        windows = {i:equalities(i,w) for i in range(24,len(x)-w+1)
                   if all(k not in A[p] for k in range(i,i+w))}
        seen = {}
        for i in windows:
            for j in windows:
                d = R[p][j]-R[p][i]
                if j<i+w or d<=0:
                    continue
                seen[i,j] = d
                m = sum(1<<t for t,h in enumerate(offsets)
                        if slices[i+h]==slices[j+h] and
                        len({b for a,b in slices[i+h]})>=links)
                if m:
                    out[p,i,j] = m+8*(windows[i]==windows[j])
        assert seen==geometry(w)[1][p]
    return out


weights = {1:1,2:-2,4:1}


def score(mat):
    a,b = 0,0
    for (p,i,j),m in mat.items():
        if G[p][i,j]<=3:
            a += weights.get(m,0)
        else:
            b += weights.get(m,0)
    return [a,b,a*far-b*near]


def tail(x,ys):
    return (1+sum(y>=x for y in ys))/(1+len(ys))


def trial(packet,arm,n):
    m = matrix(packet)
    assert m==replay(packet)
    obs = score(m)
    tails, hist = [], []
    for row,name in enumerate(('N','R')):
        vals = []
        generate = sampler(packet,blocks[row]) if arm else None
        for c in range(n):
            x = generate(rng(arm+name,c)) if arm else shuffle(packet,row,rng(arm+name,c))
            a = matrix(x)
            if c==0 or (not arm and a):
                assert a==replay(x)
            vals.append(tuple(score(a)))
        tails.append(tail(obs[2],[v[2] for v in vals]))
        hist.append([[*v,k] for v,k in sorted(Counter(vals).items())])
    return dict(matrix=[[*k,v] for k,v in sorted(m.items())],score=obs,tails=tails,
                call=obs[0]>0 and min(tails)<=.025 and max(tails)<=.05,hist=hist)


def main():
    start = time.monotonic()
    info = {name:[len(s),dict(Counter(g.values())),z]
            for name,s,g,z in zip(PANELS,S,G,packs)}
    print(info,near,far,flush=True)
    assert near and far
    data = dict(geometry=info,denominators=[near,far],eyes=trial(E,'',999))
    print(data['eyes'],flush=True)
    for arm,h in [('tail',3),('center',1)]:
        data[arm] = []
        for c in range(24):
            rand = rng(arm,c)
            packet = plant(shuffle(E,0,rand),h,rand)
            res = trial(packet,arm+str(c),199)
            assert all(next(m for q,a,b,m in res['matrix'] if (q,a,b)==(p,i,j))
                       in (range(4,8) if h==3 else (2,3,6,7))
                       for p,z in enumerate(packs) for i,j in z)
            data[arm].append(res)
        print(arm,sum(r['call'] for r in data[arm]),flush=True)
    data['seconds'] = time.monotonic()-start
    print(data['seconds'])
    (OUT/'screen.json').write_text(json.dumps(data,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
