"""Full-inventory synthetic controls and compact receipt verification."""
import csv
import hashlib
import itertools
import json
import math
import random
import time
from collections import Counter, defaultdict
from affine import replay
from circle import check, jump, names, out, positions, sizes
from sharp import verify_cut, substitution
from wrap import route


def load(key):
    return json.loads((out/f'{key}.json').read_text())


def clean(t):
    return all(a!=b for a,b in zip([66]+t,t))


def packets():
    m = math.lcm(*sizes)
    settings = []
    for rep in range(1,25):
        rng = random.Random(int.from_bytes(hashlib.sha256(f'W598|full|{rep}'.encode()).digest(),'big'))
        d = rng.randrange(m)
        while math.gcd(d,m)!=1 or any(3*d%n in (1,n-1) for n in sizes):
            d = rng.randrange(m)
        for _ in range(1000):
            edges = [(0,1),(1,2),(2,0)]
            edges += rng.sample([e for e in itertools.product(range(10),repeat=2) if e not in edges],80)
            rng.shuffle(edges)
            chart = {e:i for i,e in enumerate(edges)}
            if chart[0,1]==66:
                continue
            adj = [[b for b in range(10) if (a,b) in chart] for a in range(10)]
            if not all(adj):
                continue
            packet,errors = [],[]
            for n in sizes:
                for _ in range(1000):
                    x = [0,1,2,0,1,2,0]
                    while len(x)<n:
                        x.append(rng.choice(adj[x[-1]]))
                    if (x[-1],0) not in chart:
                        continue
                    t = [None]*n
                    for i,pair in enumerate(zip(x,x[1:]+[0])):
                        t[i*d%n] = chart[pair]
                    if not clean(t):
                        continue
                    u = 4*d%n
                    for j in range(6,n):
                        v = j*d%n
                        bad = t.copy()
                        bad[u],bad[v] = bad[v],bad[u]
                        if bad!=t and clean(bad):
                            assert Counter(bad)==Counter(t)
                            packet.append((t,jump(n,d)))
                            errors.append((bad,jump(n,d)))
                            break
                    else:
                        continue
                    break
                else:
                    break
            if len(packet)==9 and len(set(a for t,_ in packet for a in t))==83:
                assert check(packet)[1] is None
                for good,bad in zip(packet,errors):
                    assert check([good])[1] is None and check([bad])[1] is not None
                settings.append(d)
                break
        else:
            raise RuntimeError('packet cap')
    return settings


def tables_check(rows,joint,field=0,combine=sum):
    # Equivalence classes of possible common jumps, enumerated directly.
    overlap = math.lcm(*(math.gcd(a,b) for a,b in itertools.combinations(sizes,2)))
    assert overlap==180
    values = []
    for x in range(overlap):
        if math.gcd(x,overlap)!=1:
            continue
        minima = []
        for n,row in zip(sizes,rows):
            allowed = [v[field] for d,v in row.items() if math.gcd(int(d),n)==1
                       and (int(d)-x)%math.gcd(n,overlap)==0]
            minima.append(min(allowed,default=math.inf))
        values.append(combine(minima))
    assert min(values)==joint['bound']
    d = joint['jump']
    assert math.gcd(d,math.lcm(*sizes))==1 and joint['residues']==[d%n for n in sizes]
    assert joint['bound']==combine([row[str(d%n)][field] for n,row in zip(sizes,rows)])


def budgets(tapes,filename):
    data = load(filename)
    lower,upper = [],[]
    assert data['joint_upper']['bound']==data['joint_lower']['bound']
    for name,t in zip(names,tapes):
        n = len(t)
        h = math.lcm(*(math.gcd(n,m) for m in sizes if m!=n))
        low,high = {},{}
        def cover(key,ds,k):
            expected = {d for d in range(1,n//2+1) if math.gcd(n,d)==1 and min(d%h,-d%h)==key}
            assert expected==set(map(int,ds))
            for r in expected:
                assert str(r) not in low
                low[str(r)] = low[str(n-r)] = [k]
        for key,row in data['panels'][name].items():
            d,k = row['d'],row['cost']
            assert str(d) in row['verified']
            cover(int(key),row['verified'],k)
            for r in [d,n-d]:
                high[str(r)] = [k]
                omit = set(row['erase'])
                assert len(omit)==k
                if filename=='breaks':
                    # Inverting a path replaces the source of each cut by its target.
                    if r!=d:
                        omit = {(i+d)%n for i in omit}
                    assert positions([(t,route(n,r,set(range(n))-omit))])[1]
        for label,key,ds in data['open_groups']:
            if name==label:
                cover(key,ds,data['completed_budget']+1)
        assert set(map(int,low))=={i for i in range(n) if math.gcd(i,n)==1}
        lower.append(low)
        upper.append(high)
    tables_check(lower,data['joint_lower'])
    tables_check(upper,data['joint_upper'])


def main():
    start = time.perf_counter()
    plants = packets()
    replay()
    raw = defaultdict(list)
    with open('data/derived/trigrams.csv') as f:
        for row in csv.DictReader(f):
            if int(row['index']):
                raw[row['message']].append(int(row['value']))
    alphabet = sorted(set(itertools.chain(*raw.values())))
    assert alphabet.index(66)==66 and len(alphabet)==83
    tapes = [[alphabet.index(a) for a in t[1:]] for t in raw.values()]
    assert list(map(len,tapes))==sizes and all(map(clean,tapes))
    units = load('units')
    translations = load('translations')
    hom = load('homophones')
    wrap = load('wrap')
    for name,t in zip(names,tapes):
        n = len(t)
        u = units['panels'][name]
        assert set(map(int,u['collisions']))=={d for d in range(n) if math.gcd(n,d)==1}
        for d in range(1,n):
            labels,ok = positions([(t,jump(n,d))])
            pairs = dict(zip(sorted(set(t)),zip(labels[::2],labels[1::2])))
            a,b = translations['panels'][name]['collisions'][str(d)]
            assert not ok and a!=b and pairs[a]==pairs[b]
            if str(d) in u['collisions']:
                assert u['collisions'][str(d)]==[a,b]
            hist = Counter(pairs.values())
            assert hom['panels'][name][str(d)]==[len(pairs)-len(hist),max(hist.values())]
        for mode,record in wrap['circular'].items():
            for d,(cost,i) in record['tables'][name].items():
                d = int(d)
                s = 1 if mode=='physical' else d
                kept = {(i+s*j)%n for j in range(n-cost)}
                assert positions([(t,route(n,d,kept))])[1]
                kept.add((i+s*(n-cost))%n)
                assert not positions([(t,route(n,d,kept))])[1]
    for field in range(2):
        tables_check(list(hom['panels'].values()),hom['joint'][field],field,[sum,max][field])
    for record in wrap['circular'].values():
        tables_check(list(record['tables'].values()),record['joint'])
    for f in ('branch','breaks'):
        budgets(tapes,f)
    assert substitution(tapes)==load('sharp')['substitutions']
    for a,r in load('sharp')['partial'].items():
        assert all(verify_cut(tapes,int(a),d)==(2,-81) for d in r['jumps'])
    for a,r in load('partial')['cases'].items():
        assert r['forced_duplicate']
        if r['counterexample']:
            ids = itertools.count(83)
            test = [([next(ids) if v==int(a) else v for v in t],jump(len(t),d))
                    for t,d in zip(tapes,r['counterexample'])]
            labels = positions(test)[0][:164]
            assert max(labels)>0 and len(set(zip(labels[::2],labels[1::2])))<82
        else:
            assert r['open_branches']==0
    (out/'audit.json').write_text(json.dumps(dict(jumps=plants,broken_panels=9*len(plants)))+'\n')
    print(len(plants),time.perf_counter()-start)


if __name__=='__main__':
    main()
