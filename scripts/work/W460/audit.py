"""Standalone verification of W460 finite certificates from the published triangles."""
from pathlib import Path
from collections import Counter
import json
from itertools import permutations,product
from time import perf_counter

out = Path('results/work/W460')
def read(name):
    return json.loads((out/(name+'.json')).read_text())


def transitions(v):
    return Counter(zip(v,v[1:]))


def verify(x,y):
    # Previous-equivalence relations expressed as index sets.
    def partition(v):
        return {tuple(k for k,a in enumerate(v) if a==label) for label in set(v)}
    assert partition(x)==partition(y)
    m = len(x)//2
    return sum(len([k for k in group if k>=m]) for group in partition(x) if group[0]<m)


def main():
    start = perf_counter()
    raw = json.loads(Path('data/derived/messages.json').read_text())['messages']
    atlas = json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    names = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
    mask = {name:set() for name in names}
    for r in atlas['rows']:
        for name,interval in zip(r['bodies'],r['coordinates']):
            mask[name].update(range(*interval))
    packet = []
    endpoints = read('endpoints')
    for i,name in enumerate(names):
        record = raw[('east' if name[0]=='E' else 'west')+name[1]]
        body = []
        for k,r in enumerate(record['trigrams'][1:]):
            value = 0
            for y,x in r['coordinates']:
                value = value*5+record['rows'][y][x]
            assert value==r['value'] and k+1==r['index']
            if str(k) in endpoints[i]:
                assert endpoints[i][str(k)]==r['coordinates']
            body.append(value)
        packet.append(body)
    menu = {(i,j,w,s) for i,j in permutations(range(9),2) for w,s in product(range(12,35),(0,2))}
    for i,j,w,s,a,b in read('conflicts'):
        menu.remove((i,j,w,s))
        x,y = packet[i][-w:],packet[j][s:s+w]
        assert (x[a]==x[b])!=(y[a]==y[b])
    primary = read('primary')
    exact = [[],[]]
    for i,j,w,s,h,t in read('compatibility')['passes']:
        menu.remove((i,j,w,s))
        n = len(packet[i])
        assert t==bool(mask[names[i]].intersection(range(n-w,n)) or mask[names[j]].intersection(range(s,s+w)))
        assert h==verify(packet[i][-w:],packet[j][s:s+w])<4
        exact[t].append([i,j,w,s,h])
    assert not menu and primary['exact']==exact
    positive = read('controls')
    replay = read('alignment')['original']['rows']
    for case,rec in zip(positive,replay):
        assert case['arms']==rec['truth'] and case['success']==(rec['pos']['exact']==2)
        assert case['negative']==(rec['broken'] if 'broken' in rec else rec['ragged']['count'])
    joint = read('joint')
    for i,j,n in joint['joint']:
        assert j-i>=2 and n>=2
        for k in (i,j):
            row = joint['rows'][str(k)]
            x,y = row['donor'],row['recipient']
            w,s = row['width'],row['start']
            for original,v in zip(packet[k:k+2],(x,y)):
                assert original[0]==v[0] and original[-1]==v[-1] and transitions(original)==transitions(v)
            assert verify(x[-w:],y[s:s+w])>=4
            assert not mask[names[k]].intersection(range(len(x)-w,len(x)))
            assert not mask[names[k+1]].intersection(range(s,s+w))
    for mode in ('half','any'):
        for r in read('displace')[mode]['selected']:
            i,j,a,b,w = [r[k] for k in ('i','j','a','b','width')]
            x,y = packet[i][a:a+w],packet[j][b:b+w]
            verify(x,y)
            assert sum(v in x[:r['split']] for v in x[r['split']:])==r['hits']>=4
            assert len(packet[i])-a-w+b==r['cost']
    # Independent clean inventory, including nonwinning windows.
    index = {}
    locations = []
    for i,body in enumerate(packet):
        for a in range(len(body)):
            for b in range(a+7,len(body)+1):
                if mask[names[i]].intersection(range(a,b)):
                    break
                word = body[a:b]
                m = len(word)//2
                if sum(z in word[:m] for z in word[m:])<4:
                    continue
                sig = tuple(word.index(z) for z in word)
                for j,c in index.get(sig,[]):
                    if i!=j:
                        locations.append((i,a,j,c,b-a))
                index.setdefault(sig,[]).append((i,a))
    assert 2*len(locations)==read('displace')['half']['counts'][0]
    print('Clean unordered intervals',locations)
    print('All certificates verified',perf_counter()-start)


if __name__=='__main__':
    main()
