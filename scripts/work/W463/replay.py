"""Independent CSV replay. Does not import the primary screen."""
import csv
import json
from collections import Counter, defaultdict, deque
from itertools import product
from pathlib import Path
from random import Random

out = Path('results/work/W463')
data = json.loads((out/'screen.json').read_text())
rows = list(csv.DictReader((out/'edges.csv').open()))
names = [side+str(i) for i in range(1,6) for side in ('east','west')][:9]
glyph = {}
for r in csv.DictReader(open('data/derived/trigrams.csv')):
    u,v,w = map(int,r['digits_base5'])
    val = 25*u+5*v+w
    assert val==int(r['value'])
    glyph[names.index(r['message']),int(r['index'])-1] = val
ws = json.load(open('results/fixsize_2041_20261128/STAGE0.json'))['windows']
events = defaultdict(set)
for w in ws:
    i,j = w['bodies']
    f = next(z for z in range(150) if glyph[i,z]!=glyph[j,z])
    assert f==w['fork']
    for t in range(w['width']):
        s = f+w['clocks_since_fork'][0]+t
        u = s+w['clock_offset']
        assert u==f+w['clocks_since_fork'][1]+t
        events[(i,s),(j,u)].add(w['window'])
coords = []
for k,r in enumerate(rows):
    p = names.index(r['left']),int(r['raw'])-1
    q = names.index(r['right']),int(r['raw2'])-1
    assert (int(r['id']),int(r['clock']),int(r['clock2']),int(r['offset']))==(k,p[1],q[1],q[1]-p[1])
    assert (glyph[p],glyph[q])==(int(r['a']),int(r['b']))
    assert events[p,q]==set(map(int,r['windows'].split('+')))
    coords.append((p,q))
assert set(coords)==set(events) and len(events)==len(coords)==246
sites = sorted(set(sum(coords,())))
odd = {k for k,e in enumerate(coords) if events[e]&set(range(1,19,2))}
blocked = {p for k in odd for p in coords[k]}
hold = {k for k,e in enumerate(coords) if set(e).isdisjoint(blocked)}
assert all(r['fold']==('train' if k in odd else 'test' if k in hold else 'shared') for k,r in enumerate(rows))
arms = ('preserve','swap','parity','R1')


def edges_for(g,arm):
    return {k:(g[p],g[q],(p[1]^q[1])&1 if arm=='parity' else int(arm!='preserve'))
            for k,(p,q) in enumerate(coords) if arm!='R1' or g[p]!=g[q]}


def bfs(edges):
    adj = [[] for _ in range(83)]
    for a,b,d in edges.values():
        adj[a].append((b,d))
        adj[b].append((a,d))
    color = {}
    groups = []
    ok = True
    for v in range(83):
        if v in color:
            continue
        nodes = [v]
        color[v] = (v,0)
        for u in nodes:
            for z,d in adj[u]:
                target = (v,color[u][1]^d)
                if z not in color:
                    color[z] = target
                    nodes.append(z)
                ok &= color[z]==target
        groups.append(sorted(nodes))
    return ok,groups,color


def verify_walk(walk,edges):
    parity = 0
    for i,(a,b,k) in enumerate(walk):
        u,v,d = edges[k]
        assert walk[i-1][1]==a and (a,b) in ((u,v),(v,u))
        parity ^= d
    assert parity==1


def measure(g,check=False):
    base = edges_for(g,'swap')
    touched = {g[p] for p in sites}
    result = dict(loops=sum(a==b for a,b,d in base.values()),incident=len(touched),
                  distinct=len({tuple(sorted((a,b))) for a,b,d in base.values()}))
    for arm in arms:
        edges = edges_for(g,arm)
        ok,groups,c = bfs(edges)
        if arm=='swap':
            result.update(components=len(groups),largest=max(map(len,groups)),
                          active=len({c[a][0] for a in touched}))
        possible = 1
        sides = []
        for group in groups:
            n = sum(c[z][1] for z in group)
            m = len(group)-n
            possible = (possible<<m)|(possible<<n)
            sides.append((m,n))
        split = ok and len({c[a] for a,b,d in edges.values()}|{c[b] for a,b,d in edges.values()})>1
        train = {k:v for k,v in edges.items() if k in odd}
        good,_,t = bfs(train)
        forecasts = [[k,t[a][1]^t[b][1],d,a==b] for k,(a,b,d) in edges.items()
                     if good and k in hold and t[a][0]==t[b][0]]
        wrong = sum(x!=y for k,x,y,l in forecasts)
        forced = sum(not l for k,x,y,l in forecasts)
        result[arm] = dict(sat=ok,train=good,split=split,balanced=bool(ok and possible>>41&1),
                           forced=forced,trivial=len(forecasts)-forced,wrong=wrong,
                           score=forced if split and not wrong else 0)
        if check:
            rec = data['observed'][arm]
            assert sorted(rec['components'])==groups and rec['basis_rank']==83-len(groups)
            assert rec['forecasts']==forecasts
            if ok:
                assert Counter(map(str,map(sum,product(*sides))))==rec['sizes']
            else:
                verify_walk(rec['walk'],edges)
            if not good:
                verify_walk(rec['train_walk'],train)
            assert all(rec[k]==v for k,v in result[arm].items())
    result['max_score'] = max(result[a]['score'] for a in arms)
    return result


def forced_repeats(g):
    return len({(i,j,g[i,s],g[j,t]) for (i,s),(j,t) in coords})


def simulate(seed):
    rng = Random(seed)
    bag = [glyph[p] for p in sites]
    g = glyph.copy()
    strata = defaultdict(list)
    for (i,v),n in sorted(Counter((p[0],glyph[p]) for p in sites).items()):
        strata[i,n].append(v)
    attempts = 0
    tally = defaultdict(Counter)
    accepted = 0
    while accepted<399:
        attempts+=1
        if seed==46304:
            remap = {}
            for (i,n),labels in strata.items():
                dest = rng.sample(labels,len(labels))
                remap.update({(i,x):y for x,y in zip(labels,dest)})
            for p in sites:
                g[p] = remap[p[0],glyph[p]]
        else:
            rng.shuffle(bag)
            for p,v in zip(sites,bag):
                g[p] = v
        if seed!=46302 and any(g[i,t] in (g.get((i,t-1)),g.get((i,t+1))) for i,t in sites):
            continue
        accepted+=1
        stats = measure(g)
        if seed==46304:
            assert forced_repeats(g)==forced_repeats(glyph)
            assert Counter((p[0],g[p]) for p in sites)==Counter((p[0],glyph[p]) for p in sites)
        for a,v in stats.items():
            if a in arms:
                for k,x in v.items():
                    tally[a+'_'+k][x]+=1
            else:
                tally[a][v]+=1
    if seed!=46304:
        ref = data['null'][str(seed)]
        assert ref['attempts']==attempts
        for key,hist in tally.items():
            obj = ref[key] if key in ref else ref[key.split('_')[0]][key.split('_')[1]]
            assert json.loads(json.dumps(hist))==obj['hist']
    return dict(attempts=attempts,hist=tally)


if __name__=='__main__':
    obs = measure(glyph,True)
    assert all(data['observed'][k]==v for k,v in obs.items() if k not in arms)
    for seed in range(46302,46305):
        report = simulate(seed)
        print(seed,report['attempts'])
    report['distinct_body_arrows'] = forced_repeats(glyph)
    (out/'conditional.json').write_text(json.dumps(report,indent=2)+'\n')
