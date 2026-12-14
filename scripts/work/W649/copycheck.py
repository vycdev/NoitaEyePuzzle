"""Conditional exact-copy contradictions, including an arbitrary drift test."""
from collections import defaultdict, Counter
from capacity import rng_for
from literalchart import schedule
from screen import R,KEYS,NAMES,OUT,Path,eyes,it,json,tables,time


def geometry():
    pairs={}
    for row in json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())['rows']:
        sides=[[(NAMES.index(name),t-1) for t in range(a,b)]
               for name,(a,b) in zip(row['bodies'],row['coordinates'])]
        assert len(sides[0])==len(sides[1])
        pairs[row['id']]=list(zip(*sides))
    return pairs


def components(edges):
    nbr=defaultdict(set)
    for a,b,*_ in edges:
        nbr[a].add(b)
        nbr[b].add(a)
    todo=set(nbr)
    while todo:
        comp={min(todo)}
        stack=list(comp)
        while stack:
            a=stack.pop()
            stack.extend(nbr[a]-comp)
            comp.update(nbr[a])
        todo-=comp
        yield sorted(comp)


def planted(packet,pairs,rng):
    plant=[[rng.randrange(83) for x in row] for row in packet]
    for comp in components(pairs):
        value=rng.randrange(83)
        for i,t in comp:
            plant[i][t]=value
    return plant


def support(edges,n=83,tiny=False):
    # Transport maps as arrays of possible images indexed by the root.
    links=defaultdict(list)
    for a,b,f,g in edges:
        links[a].append((b,f))
        links[b].append((a,g))
    answer=[]
    for nodes in components(edges):
        root=nodes[0]
        paths={root:list(range(n))}
        queue=[root]
        for a in queue:
            for b,f in links[a]:
                if b not in paths:
                    paths[b]=[f[x] for x in paths[a]]
                    queue.append(b)
        group=[e for e in edges if e[0] in paths]
        keep=[x for x in range(n) if len({v[x] for v in paths.values()})==len(nodes)
              and all(f[paths[a][x]]==paths[b][x] for a,b,f,g in group)]
        # Separate scalar expansion in reverse edge order, both directions.
        valid=[]
        for x in range(n):
            seen={root:x}
            while len(seen)<len(nodes):
                for a,b,f,g in reversed(group):
                    if b in seen:
                        seen.setdefault(a,g[seen[b]])
                    elif a in seen:
                        seen[b]=f[seen[a]]
            if all(g[seen[b]]==seen[a] for a,b,f,g in group) and len(set(seen.values()))==len(nodes):
                valid.append(x)
        assert keep==valid
        if tiny:
            brute=set()
            for values in it.permutations(range(n),len(nodes)):
                m=dict(zip(nodes,values))
                if all(m[b]==f[m[a]] for a,b,f,g in group):
                    brute.add(values[0])
            assert set(valid)==brute
        answer.append(len(valid))
    return answer


def weighted(pairs,packet,d):
    adj=defaultdict(list)
    edges=[]
    for (i,t),(j,u) in pairs:
        assert (u-t)%10==0
        delta=(u-t)//10*d
        a,b=packet[i][t],packet[j][u]
        adj[a].append((b,delta))
        adj[b].append((a,-delta))
        edges.append((a,b,[(x+delta)%83 for x in R],[(x-delta)%83 for x in R]))
    totals=[]
    witness=None
    for comp in components(edges):
        root=comp[0]
        steps={root:0}
        path={root:[root]}
        q=[root]
        ok=True
        for a in q:
            for b,w in adj[a]:
                z=(steps[a]+w)%83
                if b in steps:
                    if steps[b]!=z:
                        ok=False
                        if witness is None:
                            witness=['inconsistent',path[a]+[b],path[b],z,steps[b]]
                else:
                    if z in steps.values():
                        ok=False
                        c=next(k for k in steps if steps[k]==z)
                        if witness is None:
                            witness=['collision',path[a]+[b],path[c],z]
                    q.append(b)
                    steps[b]=z
                    path[b]=path[a]+[b]
        totals.append(83*int(ok))
    assert support(edges)==totals
    return dict(sizes=totals,witness=witness)


def link(packet,pair,enc,dec):
    (i,t),(j,u)=pair
    return (packet[i][t],packet[j][u],[enc[u][x] for x in dec[t]],[enc[t][x] for x in dec[u]])


def main():
    start=time.perf_counter()
    rng=rng_for('copy')
    for rep in range(120):
        n=2+rep%6
        edges=[]
        for i in range(1+rep%10):
            f=rng.sample(range(n),n)
            edges.append((rng.randrange(n),rng.randrange(n),f,[f.index(x) for x in range(n)]))
        support(edges,n,True)
    packet,_,_=eyes()
    rows=geometry()
    pooled=sorted(set(it.chain.from_iterable(rows.values())))
    selected={k:v for k,v in rows.items() if (v[0][1][1]-v[0][0][1])%10==0}
    selected['union']=sorted(set(it.chain.from_iterable(selected.values())))
    drift={}
    for k,pairs in selected.items():
        seen=Counter((packet[j][u]-packet[i][t])*pow((u-t)//10,-1,83)%83
                     for (i,t),(j,u) in pairs)
        scores=[sum((packet[j][u]-packet[i][t]-(u-t)//10*d)%83==0 for (i,t),(j,u) in pairs)
                for d in R]
        assert scores==[seen[d] for d in R]
        drift[k]=[len(pairs),max(scores),[d for d in R if scores[d]==max(scores)],
                  weighted(pairs,packet,0),weighted(pairs,packet,1)]
        print(k,drift[k][:3],drift[k][3]['witness'],drift[k][4]['witness'],flush=True)
    jobs=list(rows.values())
    jobs.extend([sorted(set(it.chain.from_iterable(jobs[:5]))),
                 sorted(set(it.chain.from_iterable(jobs[5:]))),pooled])
    out={}
    for key in KEYS:
        base=tables(key)[0]
        for start_at in range(10):
            enc,dec=schedule(key,start_at,base)
            chart=rng.sample(R,83)
            plant=planted(packet,pooled,rng)
            fake=[[chart[enc[t][x]] for t,x in enumerate(line)] for line in plant]
            assert min(support([link(fake,p,enc,dec) for p in pooled]))>0
            edges={pair:link(packet,pair,enc,dec) for pair in pooled}
            out[key+str(start_at)]=[min(support([edges[p] for p in job])) for job in jobs]
    for kind in 'CS':
        print(kind,[series.count(0) for series in zip(*(v for k,v in out.items() if k[3]==kind))])
    elapsed=time.perf_counter()-start
    print(len(pooled),elapsed)
    (OUT/'copy.json').write_text(json.dumps(dict(drift=drift,minimum=out,seconds=elapsed))+'\n')

if __name__=='__main__':
    main()
