"""Run from repository root with python3 -B scripts/work/W483/screen.py."""
import csv
import hashlib
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, 'scripts')
import corpus

A, B = 'HAHMOVOISANOA', 'THISSEEMSDANGEROUS'
OUT = Path('results/work/W483')
MODES = ('plain', 'continuous', 'restart')


def rng(arm, case):
    return random.Random(int(hashlib.sha256(f'W483|{arm}|{case}'.encode()).hexdigest(), 16))


def inputs():
    data = corpus.load()
    with open('data/derived/trigrams.csv') as f:
        csv_rows = list(csv.DictReader(f))
    bodies, breaks = {}, {}
    for name in corpus.NAMES:
        m = data[name]
        tri = corpus.triangles(m['rows'])
        assert tri == m['trigrams'] and m['values'] == [x['value'] for x in tri]
        rows = [r for r in csv_rows if r['message'] == name]
        assert len(rows) == len(tri)
        for t, r in zip(tri, rows):
            assert [int(r[k]) for k in ('index','row_pair','value')] == [t[k] for k in ('index','row_pair','value')]
            assert r['type'] == t['type'] and r['digits_base5'] == ''.join(map(str,t['digits']))
        v = m['values']
        assert v[1] == 66 and all(a != b for a,b in zip(v,v[1:]))
        bodies[name] = v[1:]
        breaks[name] = [i-1 for i in range(1,len(tri)) if tri[i]['row_pair'] != tri[i-1]['row_pair']]
    assert len(csv_rows) == 1036 and sum(map(len,breaks.values())) == 34
    assert len(set(sum(bodies.values(),[]))) == 83
    return bodies, breaks


def placements(bodies, breaks):
    return [(n,s) for n,v in bodies.items() for s in [1]+[b-13 for b in breaks[n]]
            if 1 <= s <= len(v)-31]


def tags(a, mode):
    counts, t = Counter(), []
    for i, x in enumerate(a+B):
        if mode == 'restart' and i == 13:
            counts.clear()
        t.append((x, counts[x]%2 if mode != 'plain' else 0))
        counts[x] += 1
    return t


def pattern(seq):
    d = {}
    return tuple(d.setdefault(x,i) for i,x in enumerate(seq))


def reference(a, mode):
    # Independent class construction by slicing each letter's position list.
    groups = []
    for x in sorted(set(a+B)):
        left = [i for i,c in enumerate(a) if c == x]
        right = [i+13 for i,c in enumerate(B) if c == x]
        if mode == 'plain':
            groups.append(left+right)
        for k in range(2) if mode != 'plain' else ():
            groups.append(left[k::2]+right[k::2] if mode == 'restart' else (left+right)[k::2])
    return {(i,j) for g in groups for j in g for i in g if i < j}


def pairs(v):
    return {(i,j) for j,x in enumerate(v) for i in range(j) if v[i] == x}


def templates(a):
    table = {}
    for mode in MODES:
        t = tags(a,mode)
        ref = reference(a,mode)
        bound = [i for i,x in enumerate(t[13:]) if x in t[:13]]
        assert bound == sorted({j-13 for i,j in ref if i < 13 <= j})
        assert pairs(t) == ref and len(bound) >= 4
        table[mode] = pattern(t), ref, bound
    return table


def windows(bodies, sites):
    return {(n,s):(pattern(v),pairs(v)) for n,s in sites if (v:=bodies[n][s:s+31])}


def score(table, obs, log=None):
    scores = {}
    for mode,(p,ref,bound) in table.items():
        hits = []
        for site,(q,actual) in obs.items():
            ok = p == q
            assert ok == (ref == actual)
            if ok:
                hits.append(site)
            if log is not None:
                log.append(dict(mode=mode,site=site,missing=sorted(ref-actual),
                                extra=sorted(actual-ref),accepted=ok))
        count = len({n for n,s in hits})
        scores[mode] = (count,count*len(bound))
    return max(scores.values()),scores


def controls():
    table = templates(A)
    for mode,(p,ref,bound) in table.items():
        signs = rng(mode,0).sample(range(83),31)
        v = [signs[i] for i in p]
        obs = {(n,s):(pattern(v),pairs(v)) for n,s in [('x',1),('x',40),('y',1)]}
        assert score(table,obs)[0] == (2,2*len(bound))
        assert [m for m,(q,_,_) in table.items() if pattern(v)==q] == [mode]
        for x in set(v[:13]) & set(v[13:]):
            w = v[:13]+[83 if c==x else c for c in v[13:]]
            assert pattern(w[13:]) == pattern(v[13:]) and pairs(w) < ref
            assert score(table,{('x',1):(pattern(w),pairs(w))})[0] == (0,0)


def shuffle(bodies,r):
    out, trials = {}, 0
    for name,v in bodies.items():
        while True:
            z = v[1:]
            r.shuffle(z)
            trials += 1
            if z[0] != 66 and all(x!=y for x,y in zip(z,z[1:])):
                break
        out[name] = [66]+z
        assert sorted(out[name]) == sorted(v)
    return out, trials


def main():
    start = time.monotonic()
    controls()
    bodies, breaks = inputs()
    sites = placements(bodies,breaks)
    tab, obs = templates(A), windows(bodies,sites)
    audit = []
    best, by_mode = score(tab,obs,audit)
    result = dict(breaks=breaks, lengths={n:len(v) for n,v in bodies.items()}, sites=sites,
                  rules={m:dict(bound=b,partition=p,required=len(ref),score=by_mode[m])
                         for m,(p,ref,b) in tab.items()}, best=best)
    tails = {}
    for arm in ['N','cue']:
        hist = Counter()
        trials = 0
        for case in range(1,1000):
            r = rng(arm,case)
            if arm == 'N':
                packet, tries = shuffle(bodies,r)
                trials += tries
                value = score(tab,windows(packet,sites))[0]
            else:
                z = list(A)
                r.shuffle(z)
                value = score(templates(''.join(z)),obs)[0]
            hist[value] += 1
        tails[arm] = (1+sum(v for k,v in hist.items() if k>=best))/1000
        result[arm] = dict(histogram={str(k):v for k,v in hist.items()},p=tails[arm],panel_draws=trials)
    low,high = sorted(tails,key=tails.get)
    result[low]['holm'] = min(1,2*tails[low])
    result[high]['holm'] = max(result[low]['holm'],tails[high])
    result['seconds'] = time.monotonic()-start
    (OUT/'screen.json').write_text(json.dumps(result,indent=2)+'\n')
    (OUT/'conflicts.json').write_text(json.dumps(audit)+'\n')
    print(result)


if __name__ == '__main__':
    main()
