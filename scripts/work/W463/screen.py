"""Run from repository root with python3 -B."""
import csv
from collections import Counter, defaultdict, deque
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys
import time

sys.path.insert(0, 'scripts')
from fx2041_geometry import census

OUT = Path('results/work/W463')
STAGE = Path('results/fixsize_2041_20261128/STAGE0.json')
stage = json.loads(STAGE.read_bytes())
parent = Path('results/windowimply_2013_20261128/STAGE0.json')
assert sha256(parent.read_bytes()).hexdigest() == stage['source_sha256'][str(parent)]
layout = json.loads(parent.read_bytes())['layout']
assert all(stage[k] == v for k,v in json.loads(json.dumps(census(layout,246))).items())
windows = defaultdict(list)
for w in stage['windows']:
    i,j = w['bodies']
    s,t = w['starts']
    for k in range(w['width']):
        windows[(i,s+k),(j,t+k)].append(w['window'])
pairs = sorted(windows)
sites = sorted({p for e in pairs for p in e})
training = {k for k,e in enumerate(pairs) if any(w%2 for w in windows[e])}
used = {p for k in training for p in pairs[k]}
testing = {k for k,e in enumerate(pairs) if not used.intersection(e)}
names = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
arms = ['swap','parity','preserve','R1']


def equations(labels,arm):
    for k,(p,q) in enumerate(pairs):
        a,b = labels[p],labels[q]
        if arm=='R1' and a==b:
            continue
        d = (q[1]-p[1])%2 if arm=='parity' else int(arm!='preserve')
        yield a,b,d,k


def eliminate(edges):
    # Coefficient in bit i+1, RHS in bit 0. Keep dependent equations.
    basis = {}
    bad = False
    for a,b,d,_ in edges:
        r = (2<<a) ^ (2<<b) ^ d
        while r>1:
            h = r.bit_length()-1
            if h not in basis:
                basis[h] = r
                break
            r ^= basis[h]
        bad |= r==1
    return len(basis),bad


def solve(edges,n=83):
    parent = list(range(n))
    link = [0]*n
    forest = defaultdict(list)
    witness = []
    def find(a):
        s = 0
        while a!=parent[a]:
            s ^= link[a]
            a = parent[a]
        return a,s
    for a,b,d,k in edges:
        u,x = find(a)
        v,y = find(b)
        r = x^y^d
        if u!=v:
            parent[u],link[u] = v,r
            forest[a].append((b,k))
            forest[b].append((a,k))
        elif r and not witness:
            todo = deque([(a,[])])
            seen = {a}
            while todo:
                node,path = todo.popleft()
                if node==b:
                    witness = path+[(b,a,k)]
                    break
                for other,key in forest[node]:
                    if other not in seen:
                        seen.add(other)
                        todo.append((other,path+[(node,other,key)]))
            assert witness
    colors = [find(i) for i in range(n)]
    assert eliminate(edges)==(n-len(set(u for u,_ in colors)),bool(witness))
    if witness:
        lookup = {k:(a,b,d) for a,b,d,k in edges}
        for j,(a,b,k) in enumerate(witness):
            assert a==witness[j-1][1] and {a,b}==set(lookup[k][:2])
        assert sum(lookup[k][2] for a,b,k in witness)%2
    else:
        assert all(colors[a][1]^colors[b][1]==d for a,b,d,_ in edges)
    return colors,witness


def polynomial(colors):
    sizes = defaultdict(lambda:[0,0])
    for u,x in colors:
        sizes[u][x]+=1
    poly = Counter({0:1})
    for side in sizes.values():
        new = Counter()
        for i,count in poly.items():
            for j in side:
                new[i+j]+=count
        poly = new
    return dict(sorted(poly.items()))


def sample(rng,arm,slot):
    # Representative for each shared opening position. Enforce inequality
    # at each fork and against both sides of each adjacent pair.
    rep = {(i,t):(i,t) for i,L in enumerate(layout['lengths']) for t in range(L)}
    avoid = defaultdict(set)
    for i,j,f in layout['opening_pairs']:
        for t in range(f):
            rep[j,t] = min(rep[i,t],rep[j,t])
        avoid[i,f].add((j,f))
        avoid[j,f].add((i,f))
    for p in rep:
        i,t = p
        for other in [(i,t-1),(i,t+1)]:
            if other in rep:
                avoid[p].add(other)
    graph = defaultdict(set)
    for p in avoid:
        for q in avoid[p]:
            graph[rep[p]].add(rep[q])
    choose = {}
    for p in sorted(set(rep.values()),key=lambda z:z[::-1]):
        face = slot.get(p,rng.randrange(2))
        ban = {choose.get(q) for q in graph[p]}
        choose[p] = rng.choice([i for i,x in enumerate(arm) if x==face and i not in ban])
    labels = {p:choose[q] for p,q in rep.items()}
    check_body(labels)
    return labels


def check_body(labels):
    assert set(labels.values())==set(range(83))
    assert all(labels[i,t]!=labels[i,t+1] for i,L in enumerate(layout['lengths']) for t in range(L-1))
    for i,j,f in layout['opening_pairs']:
        assert next(t for t in range(f+1) if labels[i,t]!=labels[j,t])==f


def pilot():
    rng = Random(46301)
    index = {p:i for i,p in enumerate(sites)}
    results = {}
    for arm in arms[:3]:
        geo,bad = solve(list(equations(index,arm)),len(sites))
        counts = Counter()
        for case in range(24):
            colors = [0]*41+[1]*42
            rng.shuffle(colors)
            if bad:
                assert arm=='swap'
                pools = [[i for i,v in enumerate(colors) if v==x] for x in range(2)]
                rng.shuffle(pools)
                edges = [(rng.choice(pools[0]),rng.choice(pools[1]),1,k) for k in range(246)]
                bag = [v for a,b,_,_ in edges for v in (a,b)]
                rng.shuffle(bag)
                null = [(bag[2*k],bag[2*k+1],1,k) for k in range(246)]
            else:
                flips = [rng.randrange(2) for _ in sites]
                slot = {p:x^flips[u] for p,(u,x) in zip(sites,geo)}
                labels = sample(rng,colors,slot)
                edges = list(equations(labels,arm))
                bag = [labels[p] for p in sites]
                rng.shuffle(bag)
                null = list(equations(dict(zip(sites,bag)),arm))
            found,fail = solve(edges)
            assert not fail and len({(u,x^colors[i]) for i,(u,x) in enumerate(found)})==len(set(u for u,x in found))
            counts['pass']+=1
            perm = list(range(83))
            rng.shuffle(perm)
            a,b,d,_ = rng.choice(edges)
            broken = edges+([(a,a,1,246)] if case%2 else [(a,b,1-d,246)])
            assert solve(broken)[1]
            counts['rejected']+=1
            for rows in (edges,broken,null):
                col,path = solve(rows)
                alt,walk = solve([(perm[a],perm[b],s,k) for a,b,s,k in rows])
                assert [(perm[a],perm[b],k) for a,b,k in path]==walk
                assert all(alt[perm[i]]==(perm[u],x) for i,(u,x) in enumerate(col))
            counts['invariant']+=1
            counts['null_bad']+=int(bool(solve(null)[1]))
        assert arm=='preserve' or counts['null_bad']>=23
        results[arm] = dict(counts,physical_conflict=[(sites[a],sites[b],k) for a,b,k in bad])
    return results

if __name__=='__main__':
    pilot_result = pilot()
    print(pilot_result)


def evaluate(labels,detail=False):
    base = list(equations(labels,'swap'))
    freq = Counter(frozenset((a,b)) for a,b,_,_ in base)
    result = dict(loops=sum(a==b for a,b,_,_ in base),distinct=len(freq))
    for arm in arms:
        edges = list(equations(labels,arm))
        col,path = solve(edges)
        groups = Counter(u for u,x in col)
        touched = {v for a,b,d,k in edges for v in (a,b)}
        if arm=='swap':
            result.update(components=len(groups),largest=max(groups.values()),
                          incident=len(touched),active=len({col[v][0] for v in touched}))
        sat = not path
        split = sat and len({col[v] for v in touched})>=2
        train,fail = solve([e for e in edges if e[-1] in training])
        forced = []
        if not fail:
            for a,b,d,k in edges:
                if k in testing and train[a][0]==train[b][0]:
                    forced.append((k,train[a][1]^train[b][1],d,a==b))
        good = all(x==d for k,x,d,l in forced)
        count = sum(not l for k,x,d,l in forced)
        score = count if good and split else 0
        row = dict(sat=sat,split=split,train=not fail,forced=count,
                   trivial=len(forced)-count,wrong=sum(x!=d for k,x,d,l in forced),
                   score=score,balanced=sat and 41 in polynomial(col))
        if detail:
            row.update(walk=path,train_walk=fail,forecasts=forced,
                       components=[[i for i,(r,x) in enumerate(col) if r==u] for u in groups],
                       sizes=polynomial(col) if sat else {},basis_rank=83-len(groups))
        result[arm] = row
    result['max_score'] = max(result[a]['score'] for a in arms)
    return result


def nulls(labels,seed,observed):
    rng = Random(seed)
    bag = [labels[p] for p in sites]
    around = {(p,(p[0],p[1]+d)) for p in sites for d in (-1,1) if (p[0],p[1]+d) in labels}
    cand = labels.copy()
    rows = []
    attempts = 0
    while len(rows)<399:
        attempts+=1
        rng.shuffle(bag)
        cand.update(zip(sites,bag))
        if seed==46303 and any(cand[p]==cand[q] for p,q in around):
            continue
        rows.append(evaluate(cand))
    def distribution(seq):
        s = sorted(seq)
        return dict(hist=dict(sorted(Counter(s).items())),interval=[s[9],s[199],s[389]])
    summary = {k:distribution(r[k] for r in rows) for k in observed if k not in arms}
    for arm in arms:
        summary[arm] = {k:distribution(r[arm][k] for r in rows) for k in rows[0][arm]}
        summary[arm]['inclusive'] = (1+sum(r['max_score']>=observed[arm]['score'] for r in rows))/400
    summary['attempts'] = attempts
    return summary


def main():
    message_file = Path('data/derived/messages.json')
    assert sha256(message_file.read_bytes()).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    msg = json.loads(message_file.read_bytes())['messages']
    labels = {(i,t):v for i,n in enumerate(names) for t,v in enumerate(msg[n]['values'][1:])}
    assert [len(msg[n]['values'])-1 for n in names]==layout['lengths']
    check_body(labels)
    for w in stage['windows']:
        arrows = {(labels[p],labels[q]) for (p,q),ids in windows.items() if w['window'] in ids}
        assert len(arrows)==len(dict(arrows))==len({b for a,b in arrows})
    observed = evaluate(labels,True)
    packet = dict(pilot=pilot_result,sites=len(sites),train=len(training),test=len(testing),
                  observed=observed,null={s:nulls(labels,s,observed) for s in (46302,46303)})
    with (OUT/'edges.csv').open('w') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('id windows left clock raw a right clock2 raw2 b offset fold'.split())
        for k,(p,q) in enumerate(pairs):
            i,s = p
            j,t = q
            writer.writerow([k,'+'.join(map(str,windows[p,q])),names[i],s,s+1,labels[p],
                             names[j],t,t+1,labels[q],t-s,
                             'train' if k in training else 'test' if k in testing else 'shared'])
    (OUT/'screen.json').write_text(json.dumps(packet,indent=1)+'\n')

if __name__=='__main__':
    main()
