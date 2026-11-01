"""Separate exhaustive relation test, position BFS and reporting validator."""
import itertools

def scan(bodies,L=24,R=3):
    cuts=[]
    for j,b in enumerate(bodies):
        prefix_lengths=[]
        for old in bodies[:j]:
            diffs=[p for p,(x,y) in enumerate(zip(old,b)) if x!=y]
            prefix_lengths.append(diffs[0] if diffs else min(len(old),len(b)))
        cuts.append(max(prefix_lengths,default=0))
    out=[]
    for i,j in itertools.combinations(range(len(bodies)),2):
        a,b=bodies[i],bodies[j]
        for d in range(-len(a),len(b)+1):
            domain=list(range(max(cuts[i],cuts[j]-d),min(len(a),len(b)-d)))
            valid=set()
            for x in range(len(domain)):
                for y in range(x+1,len(domain)+1):
                    s,t=domain[x],domain[y-1]+1
                    pairs=set(zip(a[s:t],b[s+d:t+d]))
                    if len(pairs)==len({u for u,v in pairs})==len({v for u,v in pairs}): valid.add((s,t))
            for s,t in sorted(valid):
                if (s-1,t) in valid or (s,t+1) in valid: continue
                if t-s<L or t-s-len(set(a[s:t]))<R: continue
                if 4*sum(a[p]==b[p+d] for p in range(s,t))>t-s: continue
                out.append([i,j,d,s,t,[list(x) for x in sorted(set(zip(a[s:t],b[s+d:t+d]))) ]])
    return cuts,sorted(out)

def rebuild_graph(lengths,cuts,windows):
    # Interval components by strict intersection, independent of the sweep merger.
    pools={}
    for w in windows: pools.setdefault(tuple(w[:3]),set()).add(tuple(w[3:5]))
    unions=[]
    for key,spans in sorted(pools.items()):
        pending=set(spans)
        while pending:
            component={pending.pop()}
            while True:
                add={x for x in pending if any(max(x[0],y[0])<min(x[1],y[1]) for y in component)}
                if not add: break
                component|=add; pending-=add
            unions.append([*key,min(x[0] for x in component),max(x[1] for x in component)])
    edges=sorted({((w[0],p),(w[1],p+w[2])) for w in windows for p in range(w[3],w[4])})
    # Connected components by repeated edge saturation rather than adjacency DFS.
    remaining={v for e in edges for v in e}; comps=[]
    while remaining:
        comp={min(remaining)}
        while True:
            grown=comp|{v for e in edges if any(x in comp for x in e) for v in e}
            if grown==comp: break
            comp=grown
        remaining-=comp; comps.append([list(x) for x in sorted(comp)])
    return dict(lengths=lengths,cuts=cuts,unions=sorted(unions),
                edges=[[list(a),list(b)] for a,b in edges],components=sorted(comps))

def closed_walks(windows):
    walks=[]
    # Enumerate orientations, quotient by explicit reversal identifier.
    seen=set()
    for i,a in enumerate(windows):
        for j,b in enumerate(windows):
            if i==j or a[:3]!=b[:3]: continue
            points=set(range(a[3],a[4])) & set(range(b[3],b[4]))
            if not points: continue
            key=tuple(sorted((i,j)))
            if key in seen: continue
            seen.add(key)
            u,v=windows[key[0]],windows[key[1]]
            walks.append([u[:5],v[:5],[min(points),max(points)+1]])
    return sorted(walks)

def validate(packet,rendered_counts,L=24,R=3,algebraic=False):
    if packet.get('status')!='EXACT':
        expected={'status':'AT_LEAST' if packet.get('status')=='AT_LEAST' else 'UNKNOWN'}
        assert rendered_counts==expected
        return expected
    if not all(k in packet for k in ('windows','G','raw_closures','merged_closures')):
        assert rendered_counts=={'status':'UNKNOWN'}
        return rendered_counts
    w=packet['windows']; G=packet['G']
    if not algebraic:
        c,ind=scan(packet['bodies'],L,R)
        assert w==ind, 'raw windows/maps do not match strings'
        assert G['cuts']==c
    assert G==rebuild_graph(G['lengths'],G['cuts'],w), 'named graph mismatch'
    assert sorted(packet['raw_closures'])==closed_walks(w), 'raw closure mismatch'
    assert sorted(packet['merged_closures'])==closed_walks(G['unions']), 'merged closure mismatch'
    expected=dict(status='EXACT',raw=len(w),merged=len(G['unions']),raw_closure=len(closed_walks(w)),
                  merged_closure=len(closed_walks(G['unions'])),edges=len(G['edges']),components=len(G['components']))
    assert rendered_counts==expected, 'rendered counts mismatch'
    return expected
