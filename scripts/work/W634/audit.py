"""Read-only final audit with no solver imports. Run from repository root."""
import csv
import hashlib
import json
import random
import time
from collections import Counter
from pathlib import Path

OUT = Path('results/work/W634')
names = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
raw = {s:[] for s in names}
for r in csv.DictReader(open('data/derived/trigrams.csv')):
    b = raw[r['message'][0].upper()+r['message'][-1]]
    assert len(b)==int(r['index'])
    b.append(int(r['digits_base5'],5))
packet = [b[1:] for b in raw.values()]
assert all(b[0]==66 for b in packet)


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def transitions(q,t):
    return [(b[i-1],b[i]) for b in q for i in range(t+1,len(b))]


def signature(pairs):
    return Counter(frozenset(e) for e in pairs)


def check_classes(rows,arcs):
    assert all(len(set(sum(r,[])))==2*len(r) for r in rows)
    assert signature(sum(rows,[]))==Counter(set(signature(arcs)))


def bound(pairs):
    return max(Counter(v for e in signature(pairs) for v in e).values())


def check_rows(rows,arcs):
    perms = []
    for row in rows:
        assert sorted(row)==list(range(83))
        perms.append(set(enumerate(row)))
    assert set(arcs)<=set.union(*perms)
    return sum(bool(p-{(v,u) for u,v in p}) for p in perms)


def shuffle_check(arm,count):
    fixed = [{0} if arm=='N' else set(range(24)) for b in packet]
    if arm=='M':
        atlas = json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
        for item in atlas['rows']:
            for name,span in zip(item['bodies'],item['coordinates']):
                fixed[names.index(name)].update(range(*span))
    result = read(arm)
    assert len(result['samples'])==count
    ranks = [1,1]
    for rep,(bounds,tries) in enumerate(result['samples']):
        seed = int(hashlib.sha256(f'W634|{arm}|{rep}'.encode()).hexdigest(),16)
        gen = random.Random(seed)
        q = []
        for b,protected,n in zip(packet,fixed,tries):
            x = [v for i,v in enumerate(b) if i not in protected]
            for trial in range(1,n+1):
                for i in range(len(x)-1,0,-1):
                    j = gen.randrange(i+1)
                    x[j],x[i] = x[i],x[j]
                it = iter(x)
                rebuilt = [v if i in protected else next(it) for i,v in enumerate(b)]
                assert any(a==c for a,c in zip(rebuilt,rebuilt[1:])) == (trial<n)
            q.append(rebuilt)
        for t in (0,1):
            d = bound(transitions(q,t))
            assert d==bounds[t]
            ranks[t] += (d<=32)
    assert result['lower']==ranks
    assert result['holm']==[min(count+1,max(v,2*min(ranks))) for v in ranks]
    print(arm,ranks)


def verify(t):
    arcs = transitions(packet,t)
    both = arcs+[(y,x) for x,y in arcs]
    assert bound(arcs)==32
    print(t,len(arcs),len(set(arcs)),len(signature(arcs)))
    for path in ('eye','independent'):
        p = read(path)[t]
        assert p['minimum']==len(p['classes'])==32
        check_classes(p['classes'],arcs)
        for name in ('paired','free'):
            assert len(p[name])==32 and check_rows(p[name],both)==0
            for row,matching in zip(p[name],p['classes']):
                assert all(row[u]==v for u,v in matching)
                assert sum(i==x for i,x in enumerate(row))==(1 if name=='paired' else 83-2*len(matching))
    star = read('independent')[t]['stars']['26']
    assert len(star)==32
    for v,(name,i,x,y) in star.items():
        assert {26,int(v)}=={x,y} and packet[names.index(name)][i:i+2]==[x,y] and i>=t
    strict = read('strict')[t]
    check_classes(strict['classes'],arcs)
    latin = read('latin')[t]['bank']
    assert latin[:32]==strict['bank'] and len(latin)==83
    assert check_rows(latin[:32],both)==check_rows(latin,both)==0
    assert all(len(set(col))==83 for col in zip(*latin))
    assert all(sum(x==y for x,y in enumerate(row))==1 for row in latin)
    for k,item in enumerate(read('mixed')[t],19):
        assert len(item['bank'])==k and check_rows(item['bank'],arcs)==32-k
    for entry in read('margins')[t]:
        for name in ('types','occurrences'):
            p = entry[name]
            drop = set(signature(p['drops']))
            keep = [e for e in arcs if frozenset(e) not in drop]
            assert p['cost']==(len(drop) if name=='types' else len(arcs)-len(keep))
            assert len(p['classes'])==entry['k']
            check_classes(p['classes'],keep)
    for p in read('edit')['proofs'][t]:
        q = [b.copy() for b in packet]
        for j,i,x in p['edits']:
            assert i>0 and q[j][i]!=x
            q[j][i]=x
        assert sum(u!=v for u,v in zip(sum(packet,[]),sum(q,[])))==p['minimum']
        assert len(p['classes'])==p['k']
        check_classes(p['classes'],transitions(q,t))
    seen = set()
    for mask,n,d,centers,m,attempt in read('subsets')[t]:
        q = [b for i,b in enumerate(packet) if mask & (1<<i)]
        assert len(q)==n and bound(transitions(q,t))==d
        seen.add(mask)
    assert seen==set(range(1,512))


if __name__ == '__main__':
    start = time.perf_counter()
    for t in (0,1):
        verify(t)
    h = read('header')
    assert h['bounds']==[bound(transitions(packet,t)) for t in range(98)]
    for k,p in h['proofs'].items():
        t = p['start']
        assert len(p['classes'])==int(k)<h['bounds'][t-1]
        check_classes(p['classes'],transitions(packet,t))
    for arm in ('N','O','M'):
        shuffle_check(arm,99 if arm=='N' else 999)
    print('verified',time.perf_counter()-start)
