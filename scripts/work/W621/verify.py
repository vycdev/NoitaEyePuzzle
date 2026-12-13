"""Small receipt checks. Run with python3 -B from the repository root."""
import csv
import json
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path

OUT = Path('results/work/W621')


def get(name):
    return json.loads((OUT/(name+'.json')).read_text())


def main():
    panels = {}
    with open('data/derived/trigrams.csv') as f:
        for record in csv.DictReader(f):
            p = record['message']
            if int(record['index']) >= 2:
                panels.setdefault(p, []).append(int(record['digits_base5'],5))
    rows = list(panels.values())
    link = get('link')
    assert list(map(len,rows)) == link['lengths'] and len(rows) == 9
    assert sum(map(len,rows)) == 1018
    for i,arm in enumerate(link['arms']):
        a,b = arm['tokens']
        n = sum((len(x)-len(a)+1)*(len(y)-len(b)+1) for x,y in permutations(rows,2))
        assert n == arm['n'] == sum(get('replay')['arms'][i]['fulfilled'][0].values())
        assert len(arm['tests']) == 24 and not arm['hits']
        cert = get('cert')['arms'][i]
        for s,d in zip([a,b],cert):
            edges = d['certificate']
            assert all(s[j] == s[k] for j,k in edges)
            assert all(any(row[j+offset]!=row[k+offset] for j,k in edges)
                       for row in rows for offset in range(len(row)+1-len(s)))
        # Every outside cross edge is individually possible. All allowed
        # two-edge subsets have nonempty support in distinct panels.
        edges = arm['ab']['clean']
        def supports(e):
            idx = []
            for side,t in enumerate((a,b)):
                idx.append([Counter(tuple(x[h+pair[side]] for pair in e)
                                    for h in range(len(x)-len(t)+1)) for x in rows])
            return sum(m*right[key] for p,left in enumerate(idx[0]) for q,right in enumerate(idx[1])
                       if p!=q for key,m in left.items())
        # Check the displayed shortest certificate and each deletion.
        witness = cert[2]['certificate']
        assert len(witness)==3 and all(pair in edges for pair in witness)
        assert not supports(witness)
        assert [supports(witness[:k]+witness[k+1:]) for k in range(3)] == cert[2]['dropped']
        # A nonempty support is enough for minimality. Compare panel sets
        # using only one possible exception when the left occurs in one panel.
        count = 0
        for e,f in combinations(edges,2):
            if a[e[0]] == a[f[0]]:continue
            u,v=e[0],f[0]
            key={}
            for p,x in enumerate(rows):
                for h in range(len(x)+1-len(a)):
                    z=x[h+u],x[h+v]
                    if z not in key:key[z]=p
                    elif key[z]!=p:key[z]=-1
            r,s=e[1],f[1]
            assert any(key.get((x[h+r],x[h+s]),q)!=q for q,x in enumerate(rows)
                       for h in range(len(x)+1-len(b)))
            count+=1
        assert count==cert[2]['tried']['2']
        print('arm',i+1,'placements',n,'shortest cross edges',witness,'two-edge checks',count)
    for name in ['N','text','order']:
        d=get('null_'+name)
        tests=get('paths')[name]
        assert len(d['records'])==999 and tests['hits']==d['hits']
        assert sum(1 if hit>=0 else 72*m for m,hit,_,_ in d['records'])==tests['tests']
        if name!='order':assert link[name]=={'hist':{'0':999},'p':1.0}
    assert {k:v['gap'] for k,v in get('exact')['results'].items() if v}==get('gaps')['gaps']
    assert [s['total'] for s in get('transfer')['stats']]==[get('tile')['joint'][0]['pairs'],get('lines')['0']['pairs']]
    stats=get('borders')
    assert get('packed')['counts']==get('divide')['counts']==[0]*5
    assert stats['pairs']==sum(n*m for p,n in stats['local'][0]['by_panel'].items()
                               for q,m in stats['local'][1]['by_panel'].items() if p!=q)
    files=list(OUT.glob('*.json'))
    sizes=[p.stat().st_size for p in files]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print('receipts',len(files),'bytes',sum(sizes),'max',max(sizes))


if __name__=='__main__':main()
