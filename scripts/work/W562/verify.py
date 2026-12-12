"""Small direct certificates and consistency checks on regenerated receipts."""
import csv,json
from collections import Counter
from itertools import combinations
from pathlib import Path

OUT = Path('results/work/W562')
def get(name):
    return json.loads((OUT/(name+'.json')).read_text())

def main():
    wire = {n:[] for n in 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()}
    with open('data/derived/trigrams.csv') as f:
        for row in csv.DictReader(f):
            if int(row['index'])>=2:
                wire[row['message']].append(int(row['value']))
    longest = 0
    survivors = []
    for ps in combinations(wire,4):
        for d in range(25):
            for j in range(11):
                if len({wire[p][d+j] for p in ps})>1:
                    break
            else:
                raise AssertionError('four literal stems')
            if j>longest:
                longest,survivors = j,[]
            if j==longest:
                survivors.append([ps,d,[wire[p][d+j] for p in ps]])
    # Under even the two-sign relaxation each of these triples must repeat.
    hist = []
    for sep in (0,1):
        counts = Counter()
        for v in wire.values():
            for d in range(len(v)-15-sep):
                triples = [(4,6,12+sep),(2,7,13+sep),(3,8,14+sep)]
                broken = ''.join(c for c,ix in zip('ILM',triples) if len({v[d+j] for j in ix})==3)
                assert broken
                counts[broken]+=1
        hist.append(counts)
    s,r = get('screen'),get('replay')
    assert all(x[-1]==[1,0] for x in s['checks']) and len(s['checks'])==24
    for b in (0,1):
        f = r['primary']['first'][f'{b}/4']
        assert sum(f.values())==75600 and max(map(int,f))==longest
    assert sum(r['primary']['singles'].values())==s['totals'][0]
    assert all(n['hist']=={'0':999} for n in s['tails'].values())
    assert get('capacity')['summary']['two'].get('4',0)==get('disjoint')['local'][2][1]==0
    assert get('disjoint')['counts']['0123']==0
    assert get('orbit')['hash']==get('confirm')['digest']
    assert get('jumps')['returns_below']==[0,0]
    for b in (0,1):
        for mode,hit in [('total',get('exact')['stats'][b]['best']),('run',get('jumps')['results'][b])]:
            tags,values = [],[]
            scores = []
            for p,z,end in zip(hit['panels'],hit['paths'],['APURI','KOIPI','SILMÄ','SYDÄN']):
                s = 'KOLMISILMÄN'+' '*b+end
                assert len(z)==len(s) and z==sorted(set(z))
                tags.extend((c,s[:j].count(c)%2) for j,c in enumerate(s))
                values.extend(list(wire.values())[p][j] for j in z)
                skips = [j-i-1 for i,j in zip(z,z[1:])]
                scores.append(sum(skips) if mode=='total' else max(skips))
            assert all((tags[i]==tags[j])==(values[i]==values[j]) for i,j in combinations(range(len(tags)),2))
            assert max(scores)==(min(map(int,get('exact')['stats'][b]['cost'])) if mode=='total' else hit['minimum'])
    evidence = dict(longest=longest,witnesses=survivors,SILMÄ=hist)
    print(evidence)
    (OUT/'verify.json').write_text(json.dumps(evidence)+'\n')

if __name__=='__main__':
    main()
