"""Separate certificate route. Does not import the graph/optimizer implementation."""
def independent(bodies):
    positions={};edge_refs={};verts=set()
    for i in range(len(bodies)):
        for t in range(len(bodies[i])):
            a=bodies[i][t];verts.add(a);positions.setdefault(a,[]).append((i,t))
            if t+1<len(bodies[i]):edge_refs.setdefault(frozenset((a,bodies[i][t+1])),[]).append((i,t))
    u=sum({t%2 for i,t in p}=={0,1} for p in positions.values())
    return verts,edge_refs,u

def check_cycle(cycle,edge_set):
    assert len(cycle)>0 and len(cycle)%2==1,'not odd'
    assert len(set(cycle))==len(cycle),'repeated vertex'
    assert all(frozenset((a,b)) in edge_set for a,b in zip(cycle,cycle[1:]+cycle[:1])),'missing edge'

def certify(bodies,result):
    vertices,edges,u=independent(bodies)
    assert u==result['U'] and len(edges)==result['edges'] and len(vertices)==result['vertices']
    used=set()
    for cycle,refs in zip(result['packing'],result['packing_references']):
        check_cycle(cycle,edges)
        assert not used.intersection(cycle),'overlapping cycles'
        used.update(cycle)
        assert len(refs)==len(cycle)
        for k,(b,t) in enumerate(refs):assert frozenset(bodies[b][t:t+2])==frozenset((cycle[k],cycle[(k+1)%len(cycle)]))
    assert result['packing_lower']==len(result['packing'])<=result['lower']<=result['upper']==len(result['deleted'])
    d=set(result['deleted']);c={int(k):v for k,v in result['colouring'].items()}
    assert set(c)==vertices-d and set(c.values())<={0,1}
    assert all(len(e)==2 and len({c[v] for v in e})==2 for e in edges if not e.intersection(d))
    return True
