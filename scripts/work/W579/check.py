"""Small standard-library certificate checker. Needs no optimizer or compiled code."""
from collections import Counter
import csv
from itertools import accumulate, cycle, islice, permutations
import json
from pathlib import Path
import re
from time import monotonic

ROOT = Path('results/work/W579')


def read(name):
    return json.loads((ROOT/(name+'.json')).read_text())


def payloads():
    v = {}
    with open('data/derived/trigrams.csv') as f:
        for x in csv.DictReader(f):
            if int(x['index'])>=1:
                name = x['message'][0].upper()+x['message'][-1]
                v.setdefault(name,[]).append(int(x['value']))
    chart = sorted({x for row in v.values() for x in row})
    assert len(chart)==83 and chart[66]==66
    return {name:[chart.index(x) for x in row[1:]] for name,row in v.items()}


def demands(rows):
    a = json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    out = set()
    for rec in a['rows']:
        (i,j),(s,t) = rec['coordinates']
        p,q = rec['bodies']
        for k in range(j-i):
            x,y = i+k-1,s+k-1
            r = (x,rows[p][x],y,rows[q][y])
            out.add(r if x<y else r[2:]+r[:2])
    return out


def prove_forest(edges,cap,budget):
    # Removing leaves recognizes a forest, including rejecting parallel edges.
    lo = min(e[0] for e in edges)
    hi = max(e[2] for e in edges)
    assert cap>=(hi-lo)*budget
    pairs = [(x,y) for t,x,u,y in edges]
    while pairs:
        freq = Counter(c for p in pairs for c in p)
        reduced = [(x,y) for x,y in pairs if min(freq[x],freq[y])>1]
        assert len(reduced)<len(pairs)
        pairs = reduced


def prove_path(edges):
    # Test each putative target against the other unit-step constraints.
    for t,x,u,y in edges:
        c = y
        for j in range(u-1,t-1,-1):
            moves = {tuple(sorted((p,q))) for a,p,z,q in edges
                     if a==j and z==a+1 and p!=q and (a,p,z,q)!=(t,x,u,y)}
            if not moves:
                break
            if len(moves)>1:
                return
            p,q = next(iter(moves))
            if c in (p,q):
                c = p+q-c
        else:
            if x!=c:
                return
    raise AssertionError(edges)


def copies(rows):
    required = demands(rows)
    assert len(required)==365
    for b,item in enumerate(read('forest')['bounds'],1):
        used = set()
        total = 0
        for a,z,m,tree in item['blocks']:
            links = set(map(tuple,tree))
            assert links<=required and len(links)==len(tree) and not links&used
            prove_forest(links,len(links)-m,b)
            total += m
            used.update(links)
        assert total==item['loss']
    data = read('dual')
    assert set(map(tuple,data['edges']))==required
    assert set(data['results'])=={'1','1+','2','3'}
    for key,item in data['results'].items():
        U = data['unit']
        counts = Counter()
        cost = 0
        for ids,limit,w,kind in item['certificate']:
            assert isinstance(w,int) and w>0
            edges = set(tuple(data['edges'][i]) for i in ids)
            assert len(edges)==len(ids)
            if kind=='forest':
                prove_forest(edges,limit,int(key[0]))
            else:
                assert key=='1+' and limit==len(ids)-1
                prove_path(edges)
            cost += w*limit
            for e in edges:
                counts[e] += w
        # The total weight of satisfied links is <= sum of weighted limits.
        num = sum(min(U,v) for v in counts.values())-cost
        assert item['integer']==num and item['lower']==-(-num//U)
        print(key,item['lower'])


def prices(rows):
    key = 'PAHASILMÄFUNGALALTARRAINBOWMUSHROOMTRIPPINGBOOK'
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'
    trial = read('trial')
    words = 'PAHASILMÄ FUNGALALTAR RAINBOWMUSHROOM TRIPPING BOOK'.split()
    assert trial['orders'][0].replace(' ','')==key
    assert set(trial['orders'])=={' '.join(w) for w in permutations(words)}
    certs = [(arm,read(f'price{arm}')) for arm in (0,1)]
    for name in ('small','exclusive'):
        data = read(name)
        assert len(data['ceilings'])==240
        for i,c in data['selected'].items():
            assert c['bound']==data['ceilings'][int(i)]
            certs.append((int(i),c))
    for index,c in certs:
        arm = index%2
        letters = trial['orders'][index//2].replace(' ','')
        steps = list(islice(accumulate(cycle([1+alphabet.index(x) for x in letters])),135))
        a = {(j,r):v for j,r,v in c['A']}
        b = {(r,y):v for r,y,v in c['B']}
        rankcost = Counter()
        for j,r,v in c['A']:
            assert v>=0
            rankcost[r] += v
        for r,y,v in c['B']:
            assert v>=0
            rankcost[r] += v
        costs = c['u']+c['v']
        assert len(costs)==166 and min(costs)>=0
        for j in range(83):
            r = j
            demand = Counter()
            for t,step in enumerate(steps):
                p,q = t%83,step%83
                dest = p+q-r if r in (p,q) else r
                for row in rows.values():
                    if t<len(row):
                        demand[r if arm else dest,row[t]] += c['unit']
                r = dest
            residual = Counter()
            for (r,label),d in demand.items():
                residual[label] += max(0,d-a.get((j,r),0)-b.get((r,label),0))
            assert all(residual[y]<=c['u'][j]+c['v'][y] for y in range(83))
        total = sum(costs)+sum(sorted(rankcost.values(),reverse=True)[:30])
        assert total==c['numerator'] and total//c['unit']==c['bound']
        print('dual ceiling',index,c['bound'])


def cell_bound(rows):
    a = json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    pairs = set()
    for rec in a['rows']:
        (i,j),(s,t) = rec['coordinates']
        p,q = rec['bodies']
        for k in range(j-i):
            x,y = i+k-1,s+k-1
            r = (x,rows[p][x],y,rows[q][y])
            p1,p2 = sorted([(p,x),(q,y)])
            pairs.add((r if x<y else r[2:]+r[:2],p1,p2))
    records = sorted(pairs)
    proof = read('cells')['proof']
    total = Counter()
    budget = 0
    for ids,b,kind,w in proof['witnesses']:
        assert w>0 and len(set(ids))==len(ids)
        links = [records[i][0] for i in ids]
        if kind=='forest':
            prove_forest(links,b,1)
        else:
            assert b==len(links)-1
            prove_path(links)
        budget += w*b
        for i in ids:
            total[i] += w
    load = Counter()
    for i,(_,a,b) in enumerate(records):
        v = min(total[i],proof['prices'][i])
        assert v>=0
        load[a] += v
        load[b] += v
        budget -= v
    unit = proof['unit']
    budget += sum(max(0,x-unit) for x in load.values())
    assert -budget==proof['integer'] and -(budget//unit)==proof['lower']
    print('cell lower',proof['lower'])


def subsets(rows):
    data = read('threshold')['subsets']
    assert len(data)==511
    for names,levels in data.items():
        panels = [rows[name] for name in names.split()]
        for b,(k,i,j) in enumerate(levels,1):
            required = {x for p in panels for x in p[i:j+1]}
            assert len(required)-b*(j-i)==k
    print('threshold intervals',sum(map(len,data.values())))


def summaries():
    data = read('trial')
    e = data['eye']
    s = max(e['orders'][0])
    alt = e['orders'][1:]
    assert len(set(data['orders']))==120 and len(e['N1'])==199
    assert [sum(max(x)>=s for x in v)/len(v) for v in
            (e['orders'],e['N1']+[[s]])]==e['p']
    scores = [max(len(z) for y in txt for z in re.findall('[A-ZÅÄÖ ]+',y))
              for txt in e['texts']]
    assert scores==e['orders'][0]+[max(map(max,v)) for v in (alt,e['N1'])]
    assert len(e['texts'])==4 and all(sum(map(len,t))==1018 for t in e['texts'])
    for name in ('positive','negative'):
        for rec in data[name]:
            p,q = sorted(rec['p'])
            assert rec['pass_both']==(p<=.025 and q<=.05)
    for cell in read('power')['partial'].values():
        assert len(cell)==24
        for x in cell:
            assert x['p'][0]==(1+x['better']+x['ties'])/120
    size = [x.stat().st_size for x in ROOT.iterdir() if x.is_file()]
    assert max(size)<2**20 and sum(size)<5*2**20
    print(len(size),sum(size),max(size))


if __name__=='__main__':
    start = monotonic()
    v = payloads()
    summaries()
    prices(v)
    copies(v)
    subsets(v)
    cell_bound(v)
    print(monotonic()-start)
