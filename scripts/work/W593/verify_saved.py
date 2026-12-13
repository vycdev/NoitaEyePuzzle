"""Portable verifier for W593's eight exclusions and four matrix implications.

Only needs trigrams.csv, certificates.json and registers.json. No compiler,
control generator or solver. Run from repository root with assertions on.
"""
import csv
import json
from pathlib import Path
from itertools import combinations

ROOT = Path('results/work/W593')


def poly(seq):
    return {i:c%83 for i,c in enumerate(seq) if c%83}


def add(a,b,k=1):
    out=a.copy()
    for i,c in b.items():
        out[i]=(out.get(i,0)+k*c)%83
        if not out[i]:
            del out[i]
    return out


def times(a,b):
    # Kronecker substitution. Each coefficient of a product is <2^32,
    # hence the ordinary integer product has no carry between these lanes.
    def pack(v):
        assert all(0<c<83 for c in v.values())
        return sum(c<<(32*i) for i,c in v.items())
    assert min(len(a),len(b))*82**2 < 2**32
    z=pack(a)*pack(b)
    return poly((z>>(32*i))&0xffffffff for i in range((z.bit_length()+31)//32))


def check(eq,proof,g):
    v={}
    for i,c in proof['weights'].items():
        v=add(v,times(poly(c),eq[int(i)]))
    assert v==g
    # Expected g is x^k, possibly times (x-1). Check g divides every row.
    k=min(g)
    assert g in ({k:1},{k:82,k+1:1})
    for f in eq:
        assert not f or min(f)>=k
        if len(g)==2:
            assert sum(f.values())%83==0


def main():
    assert __debug__
    names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    raw={n:[] for n in names}
    with open('data/derived/trigrams.csv') as f:
        for t in csv.DictReader(f):
            v=raw[t['message']]
            assert int(t['index'])==len(v)
            v.append(int(t['digits_base5'],5))
    assert set(x for v in raw.values() for x in v[1:])==set(range(83))
    cert=json.loads((ROOT/'certificates.json').read_text())
    matrix=json.loads((ROOT/'registers.json').read_text())
    for arm in ['BF','BR','PF','PR']:
        rows=[raw[n][1+(arm[0]=='P'):][::-1 if arm[1]=='R' else 1] for n in names]
        P=[poly(reversed(t)) for t in rows]
        d=[add(t,P[0],-1) for t in P[1:]]
        b=[{len(t):1,len(rows[0]):82} for t in rows[1:]]
        minors=[add(times(d[i],b[j]),times(d[j],b[i]),-1)
                for i,j in combinations(range(8),2)]
        for eq,label in [(d,'0'),(minors,'S')]:
            proof=cert[arm+label]
            g=poly(proof['gcd'])
            check(eq,proof,g)
            # x is inadmissible. At 1, all B vanish and at least one A does not.
            if len(g)==2:
                assert all(sum(t.values())%83==0 for t in b)
                assert any(sum(t.values())%83 for t in d)
            assert proof['count']==0
        gaps=[len(t)-len(rows[0]) for t in rows[1:]]
        q=add(times({1:1},d[gaps.index(3)]),d[gaps.index(4)],-1)
        eq=[add(t,times(q,{i:1 for i in range(j)})) for j,t in zip(gaps,d)]
        proof=matrix[arm+'S']
        h=poly(proof['H'])
        check(eq,proof,h)
        k={'BF':0,'BR':2,'PF':0,'PR':1}[arm]
        assert h=={k:1}
        if k:
            assert len({tuple(t[-k:]) for t in rows})==1
        print(arm,'both starts excluded, input memory bound',k)


if __name__=='__main__':main()
