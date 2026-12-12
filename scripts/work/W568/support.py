"""Geometry audit and existence certificates for legal multiset permutations."""
import csv
import json
import re
from collections import Counter
from itertools import combinations, product, takewhile
from pathlib import Path
from time import perf_counter
from screen import OUT, REG, SHORT, CSV_CARRIER, seed, write
from exact import joint

def independent():
    reg = json.loads(REG.read_text())
    w = [[] for _ in SHORT]
    for r in csv.DictReader(CSV_CARRIER.open()):
        if int(r['index']):
            w[reg['panel_order'].index(r['message'])].append(int(r['value']))
    components = [[{i} for i in range(9)] for _ in range(24)]
    for (a,t),(b,u) in reg['aligned']:
        assert t==u
        block = components[t][a]|components[t][b]
        for k in block:
            components[t][k] = block
    depth = {g:sum(set(g)<=z[g[0]] for z in components) for g in combinations(range(9),3)}
    score,g,h = min((-depth[g]-depth[h],g,h) for g in depth
                    for h in combinations(sorted(set(range(9))-set(g)),3))
    assert score==-44
    atlas = Path('notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md').read_text()
    masks = [set() for _ in w]
    matches = re.findall(r'^\| P\d\d \| ([EW]\d \[.*?\)) \|',atlas,re.M)
    assert len(matches)==18
    for line in matches:
        legs = re.findall(r'([EW]\d) \[(\d+),(\d+)\)',line)
        assert len(legs)==2
        for name,s,e in legs:
            masks[SHORT.index(name)].update(range(int(s),int(e)))
    free = [sorted(set(range(24,len(a)))-m) for a,m in zip(w,masks)]
    z = json.loads((OUT/'law.json').read_text())['info']
    assert [list(g),list(h)]==z['groups'] and list(map(len,free))==z['free']
    return w,(g,h),masks,free


def recount(w,g,ts):
    by_name = [{x:{u for u in ts if w[i][u]==x} for x in range(83)} for i in g]
    def common(cols):
        return sorted(set.union(*(set.intersection(*(d[x] for d in cols)) for x in range(83))))
    pairs = [common(cols) for cols in combinations(by_name,2)]
    triples = common(by_name)
    return dict(pairs=pairs,triples=triples,P=sum(map(len,pairs)),T=len(triples))


def condition(runs):
    laws = [joint(83,r) for r in runs]
    out = {}
    for split in (False,True):
        counts = Counter()
        for ((p,t),n),((r,u),m) in product(*(a.items() for a in laws)):
            if p+r==8 and (not split or (p,r)==(1,7)):
                counts[t,u]+=n*m
        norm = sum(counts.values())
        out['split' if split else 'pooled'] = dict(
            paths=[[t,u,n] for (t,u),n in sorted(counts.items())],
            probabilities=[sum(n for (t,u),n in counts.items() if t+u==k)/norm for k in range(3)],
            both=counts[1,1]/norm)
    return out


def witness(w,free,g,ts,bag,p,t):
    # Force ties on sampled locations, then attach pair-only pins and shuffle the rest.
    rng = seed('support'+str(g[0]),p*10+t)
    for trial in range(10000):
        slots = rng.sample(ts,p-2*t)
        b = [v.copy() for v in bag]
        pins = [{} for _ in b]
        for k,s in enumerate(slots):
            legs = [0,1,2] if k<t else rng.sample(range(3),2)
            shared = sorted(set.intersection(*(set(b[i].elements()) for i in legs)))
            if not shared:
                break
            x = rng.choice(shared)
            for i in legs:
                pins[i][s] = x
                b[i][x]-=1
        else:
            packet = [a.copy() for a in w]
            for i,j in enumerate(g):
                vals = list(b[i].elements())
                rng.shuffle(vals)
                for s in free[j]:
                    packet[j][s] = pins[i][s] if s in pins[i] else vals.pop()
            if any(a==b for row in packet for a,b in zip(row,row[1:])):
                continue
            if (sum((x==y)+(x==z)+(y==z) for x,y,z in
                    (tuple(packet[i][s] for i in g) for s in ts)),
                sum(len({packet[i][s] for i in g})==1 for s in ts))!=(p,t):
                continue
            return dict(trial=trial,free_values=[[packet[i][s] for s in free[i]] for i in g],
                        P=p,T=t)
    raise RuntimeError('No witness found within budget')


def verify(w,g,free,ts,cert):
    packet = [a.copy() for a in w]
    for j,vals in zip(g,cert['free_values']):
        assert len(vals)==len(free[j])
        for s,x in zip(free[j],vals):
            packet[j][s] = x
    for i,(a,b) in enumerate(zip(w,packet)):
        assert sorted(a)==sorted(b)
        assert all(a[u]==b[u] for u in set(range(len(a)))-set(free[i]))
        assert all(b[u-1]!=b[u] for u in range(1,len(a)))
    d = recount(packet,g,ts)
    assert (d['P'],d['T'])==(cert['P'],cert['T'])


def main():
    start = perf_counter()
    w,groups,masks,free = independent()
    info = json.loads((OUT/'law.json').read_text())['info']
    eye = json.loads((OUT/'eye.json').read_text())
    out = dict(condition=condition(info['runs']),groups=[])
    for j,g in enumerate(groups):
        common = list(range(24,min(len(w[i]) for i in g)))
        buckets = [[u for u in common if sum(u in masks[i] for i in g)==k] for k in range(4)]
        ts = buckets[0]
        assert ts==info['clocks'][j] and recount(w,g,ts)==eye['details'][j]
        lead = list(takewhile(lambda u:u in ts, common))
        census = [dict(n=len(a),**recount(w,g,a)) for a in buckets]
        later = [dict(n=len(set(a)-set(lead)),**recount(w,g,set(a)-set(lead))) for a in buckets]
        bag = [Counter(w[i][s] for s in free[i]) for i in g]
        a,b,c = bag
        shared = list((a&b&c).elements())
        bound = len(shared)
        targets = [(bound*3,bound),(4,1),[(1,0),(7,1)][j]]
        certs = [witness(w,free,g,ts,bag,p,t) for p,t in targets]
        for cert in certs:
            verify(w,g,free,ts,cert)
        out['groups'].append(dict(census=census,later=later,shared=shared,witnesses=certs))
        print(g,shared,census,[c['trial'] for c in certs])
    print(out['condition'])
    out['seconds'] = perf_counter()-start
    write('support',out)

if __name__=='__main__':
    main()
