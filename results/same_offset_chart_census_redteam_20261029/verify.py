#!/usr/bin/env python3
"""Certificate checker independent of any coloring search."""
from itertools import combinations

def verify(maps,edges,clique,classes,permutations,n=83):
    assert len(classes)==len(permutations) and classes
    assert sorted(v for c in classes for v in c)==list(range(len(maps)))
    actual=set()
    for i,j in combinations(range(len(maps)),2):
        union=set(maps[i])|set(maps[j])
        if len({x for x,y in union})!=len(union) or len({y for x,y in union})!=len(union): actual.add((i,j))
    assert actual==set(map(tuple,edges))
    assert len(set(clique))==len(clique) and all((min(i,j),max(i,j)) in actual for i,j in combinations(clique,2))
    for c,p in zip(classes,permutations):
        assert sorted(p)==list(range(n))
        assert all(p[x]==y for v in c for x,y in maps[v])
    return len(clique),len(classes)

def tests():
    m=[[(0,1),(1,2)],[(0,2),(2,0)]]
    good=(m,[(0,1)],[0,1],[[0],[1]],[[1,2,0],[2,1,0]],3)
    assert verify(*good)==(2,2)
    bad=[(m,[],[0,1],[[0],[1]],good[4],3),
         (m,[(0,1)],[0,1],[[0,1]],[[1,2,0]],3),
         (m,[(0,1)],[0,1],[[0],[1]],[[1,2,0],[0,1,2]],3),
         (m,[(0,1)],[0,1,1],[[0],[1]],good[4],3),
         ([[(0,0),(1,2)],m[1]],[(0,1)],[0,1],[[0],[1]],good[4],3)]
    for args in bad:
        try: verify(*args)
        except AssertionError: continue
        raise AssertionError('corruption accepted')
    return len(bad)
if __name__=='__main__':print('corruptions rejected:',tests())
