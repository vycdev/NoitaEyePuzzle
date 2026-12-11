"""Small independent proof reader. No solver imports or writes. Use python3 -B."""
import csv
import json
from pathlib import Path
from collections import Counter

root = Path('results/work/W463')
def read(name):
    return json.loads((root/(name+'.json')).read_text())

names = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
labels = {}
for r in csv.DictReader(open('data/derived/trigrams.csv')):
    labels[r['message'],int(r['index'])] = int(r['digits_base5'],5)
windows = json.load(open('results/fixsize_2041_20261128/STAGE0.json'))['windows']
edge = {}
sites = {}
members = {}
for k,r in enumerate(csv.DictReader((root/'edges.csv').open())):
    a = r['left'],int(r['raw'])
    b = r['right'],int(r['raw2'])
    u,v,d = labels[a],labels[b],b[1]-a[1]
    assert (k,u,v,d)==tuple(int(r[key]) for key in ('id','a','b','offset'))
    edge[k] = u,v,d
    sites[k] = a,b
    members[k] = set(map(int,r['windows'].split('+')))
    for w in members[k]:
        frame = windows[w-1]
        assert [names[i] for i in frame['bodies']]==[a[0],b[0]]
        s,t = frame['starts']
        assert 0<=a[1]-1-s==b[1]-1-t<frame['width']
assert len(set(sites.values()))==len(edge)==246 and sum(map(len,members.values()))==281
observed = read('screen')['observed']


def walk(arm,steps):
    parity = 0
    for i,(a,b,k) in enumerate(steps):
        u,v,d = edge[k]
        assert (u,v) in ((a,b),(b,a)) and a==steps[i-1][1]
        if arm=='R1':
            assert u!=v
        parity ^= (d%2 if arm=='parity' else 1)
    assert parity==1


for arm in ('R1','parity','swap'):
    for key in ('walk','train_walk'):
        path = observed[arm][key]
        walk(arm,path)
        if key=='train_walk':
            assert all(any(w%2 for w in members[k]) for a,b,k in path)
for tag,paths in read('walks').items():
    arm,unit = tag.split('_')
    seen = set()
    for path in paths:
        walk(arm,path)
        items = {k for a,b,k in path} if unit=='edge' else {p for a,b,k in path for p in sites[k]}
        assert items.isdisjoint(seen)
        seen |= items

# XOR certificates expressed as sets with symmetric difference.
proofs = read('signs')['proofs']
assert set(proofs)==set(map(str,range(1,19)))
for key,proof in proofs.items():
    terms = set()
    for k,w in proof:
        assert w in members[k]
        for x in edge[k][:2]:
            terms ^= {x}
        terms ^= {83+w}
    assert terms=={83+int(key)}

chains = read('chains')
support = {v for a,b,d in edge.values() for v in (a,b)}
assert set(map(int,chains['proofs']))|{chains['root']}==support
for key,proof in chains['proofs'].items():
    terms = set()
    for k,w in proof:
        assert w in members[k]
        for v in edge[k][:2]:
            terms ^= {('label',v)}
        for name,raw in sites[k]:
            terms ^= {('time',raw-1)}
        pos = sites[k][0][1]-1-windows[w-1]['starts'][0]
        terms ^= {('sign',w,pos%2)}
    assert terms=={('label',chains['root']),('label',int(key))}
assert len(support)==78
# All such colourings therefore have one shared incident bit.
missing = set(range(83))-support
expected = Counter(str(78*x+bin(rest).count('1')) for x in range(2) for rest in range(1<<len(missing)))
assert expected==observed['preserve']['sizes']
print('Verified all negative walks, 18 sign proofs, 77 clock proofs and class sizes.')
