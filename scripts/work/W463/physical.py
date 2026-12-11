"""Separate basic site geometry, within-body repetitions and global label effects."""
from replay import *
from screen import solve,polynomial,evaluate,sample,check_body
from itertools import combinations

def components(nodes,edges):
    adj = defaultdict(set)
    for k in edges:
        p,q = coords[k]
        adj[p].add(q)
        adj[q].add(p)
    seen = set()
    for v in nodes:
        if v in seen:
            continue
        members = [v]
        seen.add(v)
        for u in members:
            for w in sorted(adj[u]-seen):
                members.append(w)
                seen.add(w)
        yield sorted(members)


def geometric():
    catalogue = []
    for group in components(sites,range(246)):
        ids = [k for k,(p,q) in enumerate(coords) if p in group]
        cand = []
        for assignment in product((0,1),repeat=len(group)-1):
            c = dict(zip(group,(0,)+assignment))
            drop = tuple(k for k in ids if c[coords[k][0]]==c[coords[k][1]])
            cand.append((drop,c))
        best = min(len(d) for d,c in cand)
        optimal = [(d,c) for d,c in cand if len(d)==best]
        # Independent deletion test (ordinary two-colouring from each root).
        def ok(removed):
            adj = defaultdict(set)
            for k in set(ids)-set(removed):
                a,b = coords[k]
                adj[a].add(b)
                adj[b].add(a)
            col = {}
            for v in group:
                if v in col:
                    continue
                q = [v]
                col[v] = 0
                for a in q:
                    for b in adj[a]:
                        if b not in col:
                            q.append(b)
                            col[b] = 1-col[a]
                        if col[b]==col[a]:
                            return False
            return True
        assert {d for d,c in optimal}=={d for d in combinations(ids,best) if ok(d)}
        assert all(not ok(d) for j in range(best) for d in combinations(ids,j))
        catalogue.append((group,ids,optimal))
    return catalogue


def exclusions():
    diff = defaultdict(set)
    for w in ws:
        for i,s in zip(w['bodies'],w['starts']):
            for a,b in combinations(range(s,s+w['width']),2):
                diff[i,a].add((i,b))
                diff[i,b].add((i,a))
    for p in sites:
        i,t = p
        diff[p].update([(i,t-1),(i,t+1)])
    return diff


def plant(rng,groups,arm):
    diff = exclusions()
    palette = [0]*41+[1]*42
    rng.shuffle(palette)
    faces = {}
    merged = []
    drop = set()
    for group,ids,options in groups:
        if arm=='swap':
            viable = []
            for deleted,bit in options:
                chunks = list(components(group,deleted))
                if all(all(diff[p].isdisjoint(chunk) for p in chunk) for chunk in chunks):
                    viable.append((deleted,bit,chunks))
            d,c,chunks = rng.choice(viable)
            merged.extend(chunks)
            drop.update(d)
        else:
            c = {p:p[1]%2 if arm=='parity' else 0 for p in group}
            merged.extend([[p] for p in group])
        flip = rng.randrange(2)
        faces.update({p:x^flip for p,x in c.items()})
    labels = sample(rng,palette,faces)
    assigned = set(labels)-set(sites)
    rng.shuffle(merged)
    for chunk in merged:
        ban = {labels[q] for p in chunk for q in diff[p] if q in assigned}
        choice = [i for i,x in enumerate(palette) if x==faces[chunk[0]] and i not in ban]
        v = rng.choice(choice)
        for p in chunk:
            labels[p] = v
            assigned.add(p)
    check_body(labels)
    assert all(labels[p]!=labels[q] for p in sites for q in diff[p] if q in labels)
    # Unique symbols on each side imply a window bijection.
    sub = evaluate(labels,True)
    key = 'R1' if arm=='swap' else arm
    assert sub[key]['sat'] and sub[key]['balanced']
    if arm=='swap':
        assert not sub['swap']['sat']
        assert drop=={k for k,(p,q) in enumerate(coords) if labels[p]==labels[q]}
    for k,(a,b,d) in edges_for(labels,key).items():
        assert palette[a]^palette[b]==d
    # Second implementation, including forecasts and attainable sizes.
    again = measure(labels)
    assert all(sub[key][k]==v for k,v in again[key].items())
    ok,gs,col = bfs(edges_for(labels,key))
    assert ok and all(len({palette[j]^col[j][1] for j in g})==1 for g in gs)
    possible = {0:1}
    for g in gs:
        nxt = Counter()
        n = sum(palette[j] for j in g)
        for i,count in possible.items():
            nxt[i+n]+=count
            nxt[i+len(g)-n]+=count
        possible = nxt
    assert possible==sub[key]['sizes']
    return sub[key]['forced']


def separate(index,arm):
    vertices = sorted(set(index.values()))
    ids = {v:k for k,v in enumerate(vertices)}
    edges = [(ids[index[p]],ids[index[q]],1 if arm=='swap' else (p[1]-q[1])%2,k)
             for k,(p,q) in enumerate(coords)]
    color,path = solve(edges,len(ids))
    # Verify a negative cycle or every edge of a feasible colouring.
    if path:
        verify_walk(path,{k:(a,b,d) for a,b,d,k in edges})
    else:
        assert all(color[a][1]^color[b][1]==d for a,b,d,k in edges)
    return dict(vertices=len(ids),components=len({u for u,x in color}),
                walk=[(vertices[a],vertices[b],k) for a,b,k in path])


if __name__=='__main__':
    groups = geometric()
    profile = Counter(str((len(g),len(ids),len(opts[0][0]))) for g,ids,opts in groups)
    report = dict(profile=profile,minimum=sum(len(opts[0][0]) for g,ids,opts in groups),
                  example=sorted(k for g,ids,opts in groups for k in opts[0][0]))
    print(profile,report['minimum'])
    rng = Random(46310)
    for arm in ('swap','parity','preserve'):
        report[arm] = Counter(plant(rng,groups,arm) for _ in range(24))
        print(arm,report[arm])
    for arm in ('swap','parity'):
        for name,index in [('physical',{p:p for p in sites}),('body',{p:(p[0],glyph[p]) for p in sites}),
                           ('global',{p:glyph[p] for p in sites})]:
            r = separate(index,arm)
            report[name+'_'+arm] = r
            print(name,arm,r)
    (out/'physical.json').write_text(json.dumps(report,indent=1)+'\n')
