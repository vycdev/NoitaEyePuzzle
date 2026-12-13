"""Standard-library-only obstruction check. Run from root without -O."""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path


def replay():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    out = Path('results/work/W598')
    cert = json.loads((out/'paths.json').read_text())
    flags = json.loads((out/'flags.json').read_text())
    raw = defaultdict(list)
    with open('data/derived/trigrams.csv') as f:
        for row in csv.DictReader(f):
            v = int(row['digits_base5'],5)
            t = raw[row['message']]
            assert int(row['index'])==len(t) and int(row['value'])==v
            t.append(v)
    names = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
    assert set(cert)==set(names)
    total = units = 0
    for name in names:
        body = raw[('east' if name[0]=='E' else 'west')+name[1]]
        assert body[1]==66
        t = body[2:]
        n = len(t)
        assert sorted(map(int,cert[name]))==list(range(1,n))
        for key,(p,q) in cert[name].items():
            d = int(key)
            assert t[p[0]]!=t[p[-1]]
            assert q[0]==(p[0]+d)%n and q[-1]==(p[-1]+d)%n
            for path in (p,q):
                assert all(0<=i<n for i in path)
                for u,v in zip(path,path[1:]):
                    assert t[u]==t[v] or t[u-d]==t[v-d]
            total += 1
            if math.gcd(n,d)>1:
                continue
            units += 1
            # The flag witnesses need a collision between two specific signs.
            # Start with unique letter colors and relabel on every repeat.
            colors = list(range(n))
            initial = {}
            for i,a in enumerate(t):
                j = initial.setdefault(a,i)
                for h in (0,d):
                    x,y = colors[(i+h)%n],colors[(j+h)%n]
                    if x!=y:
                        colors = [x if c==y else c for c in colors]
            for arm,s in (('physical',1),('traversal',d)):
                i,j,k,l = [(v*s)%n for v in flags[arm][name]['proofs'][key]]
                assert t[i]==t[j]!=t[k]==t[l]
                assert t[i-s]!=t[j-s] and t[k-s]!=t[l-s]
                assert all(colors[(i+h)%n]==colors[(k+h)%n] for h in (0,d))
    assert (total,units)==(1009,602)
    return total,units


if __name__=='__main__':
    print('Verified nonzero and unit counts',replay())
