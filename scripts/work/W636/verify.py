"""Standalone proof check for W636 minima. Requires only CSV and four receipts."""
import csv
from collections import Counter
from itertools import combinations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RESULT = ROOT/'results/work/W636'


def load(name):
    return json.loads((RESULT/(name+'.json')).read_text())


def panels():
    rows = {side+str(i): [] for i in range(1,6) for side in ['east','west']
            if i<5 or side=='east'}
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        for record in csv.DictReader(f):
            panel = rows[record['message']]
            assert int(record['index']) == len(panel)
            panel.append(int(record['digits_base5'],5))
    order = sorted({v for r in rows.values() for v in r[1:]})
    assert len(order)==83
    return [[order.index(x) for x in r[1:]] for r in rows.values()]


def check(frame, trim):
    packet = panels()
    words = load(frame)
    certs = load('cliques'+str(trim))
    assert len(words)==len(certs)==83
    dsum = total = failed = 0
    for x,entry in enumerate(words):
        w = entry['word']
        n = len(w)
        exits = [[i for i in range(trim,len(p)-1) if p[i]==x] for p in packet]
        observed = {packet[p][i+1] for p,indices in enumerate(exits) for i in indices}
        d = len(observed)
        assert set(w)==observed and n==entry['minimum'] and d==entry['support']
        assert sum(map(len,exits))==entry['exits'] and entry['extra']==n-d
        assert len(entry['starts'])==9
        columns = [set() for _ in range(max(map(len,exits)))]
        for p,indices in enumerate(exits):
            offset = entry['starts'][p]
            assert 0<=offset<n
            for j,i in enumerate(indices):
                columns[j].add(packet[p][i+1])
                assert w[(j+offset)%n]==packet[p][i+1]
        assert any(len(c)>1 for c in columns) and entry['zero'] is None
        # The upper witness consumes exactly the independently forced
        # number of copies of each symbol. No optimization is trusted.
        cert = certs[x]
        assert set(map(int,cert))==observed
        for y,copies in Counter(w).items():
            vertices = cert[str(y)]['positions']
            assert len(vertices)==copies
            for p,i in vertices:
                assert 0<=p<9 and i in exits[p] and packet[p][i+1]==y
            for (p,i),(q,j) in combinations(vertices,2):
                u,v = exits[p].index(i), exits[q].index(j)
                if p==q and 0<abs(u-v)<d:
                    continue
                assert any(packet[p][exits[p][u+h]+1]!=packet[q][exits[q][v+h]+1]
                           for h in range(max(-u,-v),min(len(exits[p])-u,len(exits[q])-v)))
        total += n
        dsum += d
        failed += n>d
    print(frame,dsum,total,total-dsum,failed)


if __name__=='__main__':
    check('body',0)
    check('payload',1)
