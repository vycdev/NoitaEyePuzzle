"""Rebuild from CSV, no imports from the constructor."""
from collections import Counter
import csv
from itertools import permutations
import json
from pathlib import Path
from time import process_time

root = Path('results/work/W656')


def read(name):
    return json.loads((root/(name+'.json')).read_text())


def input_pairs():
    wires = {name:[] for name in 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()}
    with open('data/derived/trigrams.csv') as f:
        for record in csv.DictReader(f):
            w = wires[record['message']]
            assert int(record['index'])==len(w)
            w.append(int(record['digits_base5'],5))
    assert all(w[1]==66 for w in wires.values())
    return [Counter((w[i-1],w[i]) for w in wires.values() for i in range(2+t,len(w))) for t in (0,1)]


def expand(groups,fill=False):
    bank = []
    for group in groups:
        seq = sum(group,[])
        assert len(seq)==len(set(seq))
        if fill:
            seq += sorted(set(range(83))-set(seq))
        row = list(range(83))
        for i in range(len(seq)//3*3):
            row[seq[i]] = seq[i+1 if i%3!=2 else i-2]
        bank.append(row)
    return bank


def audit(bank,pairs,full,unique):
    lookup = Counter()
    triangles = []
    for r in bank:
        assert set(r)==set(range(83))
        seen = set()
        fixed = 0
        for x,y in enumerate(r):
            assert r[r[y]]==x
            lookup[x,y]+=1
            if x==y:
                fixed+=1
            elif x not in seen:
                orbit = {x,y,r[y]}
                assert len(orbit)==3 and not seen&orbit
                seen |= orbit
                triangles.append({(u,r[u]) for u in orbit})
        assert fixed>=2 and (not full or fixed==2)
    if unique:
        assert max(lookup.values())==1
    assert all(lookup[e] for e in pairs.elements())
    return Counter(len(c.intersection(pairs)) for c in triangles)


def limit(pairs,k):
    degree = [sum(i in a for a in pairs) for i in range(83)]
    hi = [i for i,d in enumerate(degree) if d>k]
    discount = sum(x==min(x,y,z) and (x,y) in pairs and (y,z) in pairs and (z,x) in pairs
                   for x,y,z in permutations(hi,3))
    return max(0,27*k-len(pairs)+sum(degree[i]-k for i in hi)-discount)


def main():
    start = process_time()
    frames = input_pairs()
    result = []
    for pairs in frames:
        incoming = [{x for x,y in pairs if y==i} for i in range(83)]
        outgoing = [{y for x,y in pairs if x==i} for i in range(83)]
        assert len(outgoing[26])==max(map(len,outgoing))==19
        assert max(map(len,incoming))==18
        m = read('main')
        for k in (27,30):
            for f in (False,True):
                p = expand(m['triples']+[[]]*(k-27),f)
                assert len(p)==k
                audit(p,pairs,f,False)
        b = read('minimum')
        for f in (False,True):
            assert len(b['basic'])==19
            audit(expand(b['basic'],f),pairs,f,False)
        p = b['strict']+read('extend')['extra']
        assert len(p)==41
        for k in range(19,42):
            audit(p[:k],pairs,True,True)
        assert len({x for row in p for x,y in enumerate(row) if x==y})==82
        for bad in (p[:18],p+p[:1],[list(range(83))]+p[1:19]):
            try:
                audit(bad,pairs,True,True)
            except AssertionError:
                continue
            raise AssertionError
        hist = {}
        for k in range(19,42):
            path = ('support' if 20<=k<=30 else 'refine')+str(k)
            groups = read(path)['triples']
            assert len(groups)==k
            h = audit(expand(groups),pairs,True,True)
            assert h[0]==(0 if k<=30 else limit(pairs,k))
            hist[k] = [h[j] for j in range(4)]
        print(sum(pairs.values()),len(pairs),hist)
        result.append(dict(exits=sorted(outgoing[26]),hist=hist))
    (root/'audit.json').write_text(json.dumps(dict(records=result,cpu=process_time()-start))+'\n')


if __name__=='__main__':
    main()
