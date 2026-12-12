"""Run from repo root with python -B scripts/work/W480/screen.py."""
from collections import defaultdict, Counter
from itertools import permutations, product
from pathlib import Path
from time import perf_counter
import csv
import json
import sys
import numpy as np

sys.path.insert(0, 'scripts')
import corpus

OUT = Path('results/work/W480')
NAMES = [s[0].upper()+s[-1] for s in corpus.NAMES]
SEED = 20261203480
RULES = ['strict+', 'one+', 'two+', 'strict-', 'one-', 'two-']


def read():
    data = corpus.load()
    tapes = {}
    for short, name in zip(NAMES, corpus.NAMES):
        m = data[name]
        cells = corpus.triangles(m['rows'])
        assert cells == m['trigrams']
        assert m['values'] == [c['value'] for c in cells]
        for c in cells:
            x = [2*j+i%2 for i,j in c['coordinates']]
            assert tuple(np.argsort(x)) == ((0,2,1) if c['type']=='up' else (1,2,0))
        tapes[short] = [(c['value'], int(c['type']=='down')) for c in cells[1:]]
    assert sum(map(len,tapes.values())) == 1027
    assert {v for t in tapes.values() for v,_ in t} == set(range(83))
    assert all(t[0][0]==66 for t in tapes.values())
    return tapes


def trie(tapes):
    def visit(names, d):
        if len(names)<2:
            return
        groups = defaultdict(list)
        for n in names:
            groups[tapes[n][d][0]].append(n)
        if len(groups)>1:
            yield d, dict(groups)
        for g in groups.values():
            yield from visit(g, d+1)
    return sorted(visit(list(tapes),0), key=lambda x:x[0])


def windows(tapes, nodes):
    for d,groups in nodes:
        names = [n for n in tapes if any(n in g for g in groups.values())]
        for start in (0,1):
            rows = {n:tapes[n][start:d] for n in names}
            assert len(set(map(tuple, rows.values())))==1
            yield f'H{d}.{start}', {names[0]:rows[names[0]]}
        for a,b in permutations(groups.values(),2):
            rows = {}
            for i,j in product(a,b):
                w = [tapes[n][k] for k in range(d,d+12) for n in (i,j)]
                rows[i+'-'+j] = w
            yield f'F{d}.{a[0]}-{b[0]}',rows


def charts():
    a,b,c = np.unravel_index(np.arange(83),(5,5,5))
    return np.array([[np.arange(83)]*2,
                     [(25*a+5*c+b).argsort().argsort(),
                      (25*b+5*c+a).argsort().argsort()]])


def lengths(r, limit):
    # r has axes draw, chart, cell
    if r.shape[-1]==1:
        return np.ones(r.shape[:2]+(6,),dtype=int)
    diff = np.diff(r,axis=-1)
    scores = []
    for x in (diff,-diff):
        for bad in (x<=0,x!=1,x!=2):
            scores.append(np.minimum(np.where(bad.any(-1),bad.argmax(-1)+1,
                                              r.shape[-1]),limit))
    return np.stack(scores,-1)


def evaluate(rows, subs):
    out = {}
    table = charts()
    for label,w in rows.items():
        v,o = np.array(w).T
        limit = next((i for i,x in enumerate(v) if x in v[:i]),len(w))
        ranks = table[:,o,subs[:,v]].transpose(1,0,2)
        out[label] = (lengths(ranks,limit),ranks[0].tolist(),limit)
    return out


def replay_data():
    t = {n:[] for n in NAMES}
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            if int(r['index']):
                n = r['message'][0].upper()+r['message'][-1]
                assert int(r['index']) == len(t[n])+1
                t[n].append((int(r['value']),int(r['type']=='down')))
    nodes = {}
    for i,j in permutations(t,2):
        d = next(k for k,(a,b) in enumerate(zip(t[i],t[j])) if a[0]!=b[0])
        key = tuple(v for v,o in t[i][:d])
        nodes[key] = {n for n in t if tuple(v for v,o in t[n][:d])==key}
    w = {}
    for key,names in nodes.items():
        d = len(key)
        first = min(names,key=NAMES.index)
        for start in (0,1):
            w[f'H{d}.{start}'] = {first:t[first][start:d]}
        for i,j in permutations(sorted(names,key=NAMES.index),2):
            if t[i][d][0]==t[j][d][0]:
                continue
            def rep(n):
                return next(x for x in t if x in names and t[x][d][0]==t[n][d][0])
            z = [t[(i,j)[k%2]][d+k//2] for k in range(24)]
            w.setdefault(f'F{d}.{rep(i)}-{rep(j)}',{})[i+'-'+j]=z
    return t,w


def inversion(w,subs):
    # Compare every earlier cell to each later one, including ties.
    raw = subs[:,[v for v,o in w]]
    physical = np.zeros_like(raw)
    for o,order in enumerate(((0,2,1),(1,2,0))):
        def word(x):
            return ''.join(np.base_repr(x,base=5).zfill(3)[i] for i in order)
        lookup = np.array(sorted(range(83),key=word)).argsort()
        mask = [u==o for v,u in w]
        physical[:,mask] = lookup[raw[:,mask]]
    n = len(w)
    r = np.stack([raw,physical],1)
    score = np.full((len(raw),2,6),n)
    for k in range(n-1,0,-1):
        repeat = (raw[:,k,None]==raw[:,:k]).any(-1)[:,None]
        for j,s in enumerate((1,-1)):
            inv = (s*(r[:,:,k,None]-r[:,:,:k])<=0).sum(-1)
            for step in (0,1,2):
                bad = repeat | (inv>0)
                if step:
                    bad |= (r[:,:,k]-r[:,:,0]!=s*k*step)
                score[:,:,3*j+step][bad]=k
    return score


def plants():
    for chart,sign,step in product(range(2),(1,-1),(1,2)):
        # 24 alternating positions, 12-cell common head and replicated children.
        inv = charts()[chart].argsort(-1)
        def encode(seq):
            return [(int(inv[0,x]),0) for x in seq]
        seq = list(range(10,10+24*step,step))[::sign]
        a,b = encode(seq[::2]),encode(seq[1::2])
        head = encode(seq[:12])
        t = {x:head+z+[(k,0)] for k,(x,z) in enumerate(zip('abcd',[a,a,b,b]))}
        node = trie(t)[0]
        assert node == (12,{a[0][0]:['a','b'], b[0][0]:['c','d']})
        sub = np.arange(83)[None,:]
        for name,rows in windows(t,[node]):
            if name not in ('H12.0','F12.a-c'):
                continue
            def check(rows,n):
                got = evaluate(rows,sub)
                j = 0 if sign==1 else 3
                for label,(s,_,_) in got.items():
                    assert np.array_equal(inversion(rows[label],sub),s)
                score = np.minimum.reduce([s for s,_,_ in got.values()])[0,chart]
                assert score[j]==n and score[j+step]==(6 if n==7 else n) and score[j+3-step]==1
            check(rows,len(next(iter(rows.values()))))
            for w in rows.values():
                w[6],w[7]=w[7],w[6]
            check(rows,7)
        t['b'][15],t['b'][16]=t['b'][16],t['b'][15]
        rows = dict(windows(t,[node]))['F12.a-c']
        check(rows,7)
        assert evaluate(rows,sub)['a-c'][0][0,chart].max()==24


def main():
    start = perf_counter()
    plants()
    tapes = read()
    nodes = trie(tapes)
    windows1 = dict(windows(tapes,nodes))
    t2,windows2 = replay_data()
    assert t2==tapes and windows1==windows2
    rng = np.random.default_rng(SEED)
    sub = np.vstack([np.arange(83)]+[rng.permutation(83) for _ in range(1999)])
    scores,first = [],[]
    records = {}
    for key,rows in windows1.items():
        data = evaluate(rows,sub)
        for name,(s,r,limit) in data.items():
            assert np.array_equal(s,inversion(windows2[key][name],sub))
        first.append(next(iter(data.values()))[0])
        worst = np.minimum.reduce([s for s,_,_ in data.values()])
        scores.append(worst)
        records[key] = dict(minimum=worst[0].tolist(),examples={
            n:dict(ranks=r, distinct=limit, lengths=s[0].tolist())
            for n,(s,r,limit) in data.items()})
    def summarize(x):
        m = np.max(x,axis=(0,2,3))
        return dict(maximum=int(m[0]),tail=int((m>=m[0]).sum()),
                    histogram=dict(sorted(Counter(m[1:].tolist()).items())))
    result = dict(nodes=nodes,rule_order=RULES,all=summarize(scores),
                  first=summarize(first),menu=len(scores)*12,
                  rows=sum(len(w) for w in windows1.values()),windows=records)
    (OUT/'screen.json').write_text(json.dumps(result,indent=None)+'\n')
    print({k:v for k,v in result.items() if k!='windows'})
    for k,v in records.items():
        w = next(iter(v['examples'].values()))
        print(k,w['distinct'],v['minimum'],w['ranks'][0][:5])
    print(perf_counter()-start)


if __name__=='__main__':
    main()
