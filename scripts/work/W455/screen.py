"""W455, registered directed edges, counting and conditional randomization."""
import csv
import json
import sys
import time
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from random import Random
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts'))
from fx2041_geometry import census
from corpus import NAMES

OUT = ROOT / 'results/work/W455'
FIX = ROOT / 'results/fixsize_2041_20261128/STAGE0.json'
WIN = ROOT / 'results/windowimply_2013_20261128/STAGE0.json'
OLD = ROOT / 'results/windowlegal_2011_20261128/EYE_LAYOUT.json'


def save(name, report, start):
    report['elapsed_s'] = round(time.perf_counter()-start, 5)
    (OUT / name).write_text(json.dumps(report, indent=2)+'\n')
    print(name, report['elapsed_s'])


class Row(NamedTuple):
    w: int
    k: int
    last: bool
    a: tuple
    b: tuple
    x: int
    y: int

    @property
    def edge(self):
        return self.a, self.b


def inputs():
    old, proof, fixed = [json.loads(p.read_text()) for p in (OLD, WIN, FIX)]
    new = proof['layout']
    assert old['lengths'] == new['lengths']
    assert [w[-1] for w in old['windows']] == [v['width'] for v in proof['original_audit']['windows']]
    for key, v in census(new, proof['unique_aligned_pairs']).items():
        assert json.loads(json.dumps(v)) == fixed[key]
    panels = [[] for _ in NAMES]
    with (ROOT / 'data/derived/trigrams.csv').open() as f:
        for record in csv.DictReader(f):
            v = panels[NAMES.index(record['message'])]
            assert len(v) == int(record['index'])
            v.append(int(record['value']))
    values = {(i, k): x for i, v in enumerate(panels) for k, x in enumerate(v[1:])}
    assert [len(v)-1 for v in panels] == new['lengths']
    assert set(values.values()) == set(range(83))
    for (i,s,j,t,n), (a,u,b,v,m) in zip(old['windows'], new['windows']):
        assert (i,j)==(a,b) and u-s==v-t and 0 <= u-s <= n-m
    return values, dict(repaired=new['windows'], original=old['windows'])


def rows(values, windows):
    out = []
    for w, (i,s,j,t,n) in enumerate(windows, 1):
        for k in range(n):
            a,b = (i,s+k),(j,t+k)
            out.append(Row(w,k,k>=3*n//4,a,b,values[a],values[b]))
    return out


def unique(rr):
    return sorted(
        {r.edge:r for r in reversed(rr)}.values(), key=lambda r:(r.w,r.k))


def split(rr, dedup):
    train = [r for r in rr if r.w%2]
    used = {p for r in train for p in r.edge}
    test = [r for r in rr if not r.w%2 and used.isdisjoint(r.edge)]
    return (unique(train),unique(test)) if dedup else (train,test)


def bins(values):
    freq = Counter(values.values())
    g = [[] for _ in range(4)]
    for rank,x in enumerate(sorted(range(83),key=lambda x:(freq[x],x))):
        g[4*rank//83].append(x)
    return g


def changes(rr):
    c = Counter((r.x,r.y) for r in rr if r.x != r.y)
    top = sorted(c,key=lambda p:(-c[p],p))[:3]
    n = sum(c.values())
    return dict(n=len(rr), diff=n, types=len(c), top=[[x,y,c[x,y]] for x,y in top],
                top_share=sum(c[p] for p in top)/n if n else None,
                exposures=sum(r.x==top[0][0] for r in rr) if top else 0,
                multiplicities=dict(sorted(Counter(c.values()).items())))


def position(rr):
    return [[sum(r.x!=r.y for r in rr if r.last==last),sum(r.last==last for r in rr)]
            for last in (False,True)]


def blocks(rr):
    return [position([r for r in rr if r.w==w]) for w in range(1,19)]


def mc(hist, obs):
    tail = sum(c for n,c in hist.items() if n>=obs)
    p = (tail+1)/(sum(hist.values())+1)
    return dict(observed=obs, histogram=dict(sorted(hist.items())), exceed=tail, p=p,
                adjusted=min(1,2*p), mean=sum(n*c for n,c in hist.items())/sum(hist.values()))


def concentration(rr, rng):
    scores = [0]*999
    for (d,a),(e,b) in blocks(rr):
        n = a+b
        mask = [1]*(d+e)+[0]*(n-d-e)
        if 0 < d+e < n and b:
            for i in range(999):
                rng.shuffle(mask)
                scores[i] += sum(mask[a:])
        else:
            scores = [s+e for s in scores]
    return mc(Counter(scores),position(rr)[1][0])


def witness(hits):
    for triple in combinations(hits,3):
        if len({r.w for r in triple})>=2 and len({p for r in triple for p in r.edge})==6:
            return [(r.w,r.k) for r in triple]
    return []


def null_hits(exposed,y,groups,rng,shared):
    # Only the preimage of y in its own quartile is needed from each permutation.
    pool = next(g for g in groups if y in g)
    dest = defaultdict(Counter)
    for r in exposed:
        dest[0 if shared else r.b[0]][r.y] += 1
    h = Counter(sum(c[rng.choice(pool)] for c in dest.values()) for _ in range(999))
    return mc(h,sum(r.y==y for r in exposed))


def forecast(rr, dedup, groups, seed):
    train,test = split(rr,dedup)
    learning = changes(train)
    if not learning['top']:
        return dict(train=learning, test_n=len(test), undefined=True)
    x,y,_ = learning['top'][0]
    exposed = [r for r in test if r.x==x]
    hits = [r for r in exposed if r.y==y]
    proof = witness(hits)
    panel = null_hits(exposed,y,groups,Random(seed+1),False)
    global_map = null_hits(exposed,y,groups,Random(seed+2),True)
    return dict(train=learning,test_n=len(test),destinations=dict(Counter(r.y for r in exposed)),
                unchanged=sum(r.y==x for r in exposed), wrong=sum(r.y!=y for r in exposed),
                forecasts=exposed,witness=proof,panel=panel,shared=global_map,
                detected=bool(proof and panel['adjusted']<=.05 and panel['observed']>panel['mean']))


def analyze(rr,dedup,groups,seed):
    data = unique(rr) if dedup else rr
    pos = concentration(data,Random(seed))
    first,last = position(data)
    pos['detected'] = pos['adjusted']<=.05 and last[0]*first[1]>first[0]*last[1] and pos['observed']>pos['mean']
    return dict(summary=changes(data),positions=[first,last],by_window=blocks(data),
                end=pos,transfer=forecast(rr,dedup,groups,seed))


def main():
    start = time.perf_counter()
    values, layouts = inputs()
    groups = bins(values)
    result = dict(quartiles=groups)
    for i,(tag,layout) in enumerate(layouts.items()):
        rr = rows(values,layout)
        assert len(unique(rr))==[246,365][i]
        for w in range(1,19):
            v = [r for r in rr if r.w==w]
            assert len({r.x for r in v})==len({r.y for r in v})==len({(r.x,r.y) for r in v})
        result[tag] = dict(windows=layout, per_window=[changes([r for r in rr if r.w==w]) for w in range(1,19)])
        for j,key in enumerate(['dedup','occurrence']):
            d = analyze(rr,j==0,groups,455000+100*i+10*j)
            result[tag][key] = d
            print(tag,key,d['summary'],d['positions'],d['end'],d['transfer'])
    save('screen.json',result,start)


if __name__=='__main__':
    main()
