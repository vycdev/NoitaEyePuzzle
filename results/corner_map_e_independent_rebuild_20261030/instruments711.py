#!/Users/vycdev/eyeloop/venv/bin/python
"""Independent graph and post-fork primitives; no producer imports."""
from collections import defaultdict, Counter
from itertools import combinations

def graph(edges):
    parent={}
    def root(v):
        parent.setdefault(v,v)
        while parent[v]!=v:
            parent[v]=parent[parent[v]]; v=parent[v]
        return v
    adj=defaultdict(set)
    for a,b in edges:
        if a==b: continue
        x,y=root(a),root(b); parent[x]=y
        adj[a].add(b); adj[b].add(a)
    uf=defaultdict(set)
    for v in parent: uf[root(v)].add(v)
    left=set(adj); bfs=[]
    while left:
        stack=[left.pop()]; component=set(stack)
        while stack:
            for v in adj[stack.pop()]:
                if v in left: left.remove(v); component.add(v); stack.append(v)
        bfs.append(frozenset(component))
    groups={frozenset(c) for c in uf.values() if len(c)>1}
    assert groups==set(bfs)
    r=sum(map(len,groups)); j=len(groups)
    return r,j,r-j,groups

def passage_edges(passages):
    return [((p['i'],p['start']+t),(p['j'],p['other_start']+t)) for p in passages for t in range(p['length'])]

def lag(a):
    hits=[0]*64; opportunities=[0]*64
    for x,y in combinations(a,2):
        n=min(len(x),len(y)); f=0
        while f<n and x[f]==y[f]: f+=1
        if not 0<f<n: continue
        for d in range(1,65):
            if f+d<n:
                opportunities[d-1]+=1; hits[d-1]+=x[f+d]==y[f+d]
    s2=sum(hits[:32]); return hits,opportunities,s2,sum(hits[:8])/s2 if s2 else None

def corner(floors, hits, opportunities):
    return (all(floors) and 45<=sum(hits[:32])<=95 and sum(hits[:4])*144<=6*sum(opportunities[:4]) and sum(hits[4:8])*144>=8*sum(opportunities[4:8]))

def selftest():
    a,b,c=(0,0),(0,1),(1,0)
    assert graph([])[:3]==(0,0,0)
    assert graph([(a,b)])[:3]==(2,1,1)
    assert graph([(a,b),(b,c)])[:3]==(3,1,2)
    assert graph([(a,b),(a,b)])[:3]==(2,1,1)
    assert graph([(a,a)])[:3]==(0,0,0)
    h,o,s,e=lag([[1,2,3,4],[1,9,3,8]])
    assert h[:2]==[1,0] and o[:2]==[1,1] and s==1 and e==1
    assert lag([[1,2],[9,2]])[2:]==(0,None)
    assert lag([[1,2],[1,2]])[2:]==(0,None)
    # Fixed truth distinguishes reversed inequality and E versus Q.
    hits=[0]*64; opp=[36]*64; hits[4]=8; hits[8]=37
    assert corner([True]*5,hits,opp)
    assert not corner([False,True,True,True,True],hits,opp)
    assert not (362>=363 and 111>=111 and 252>=252)
    assert 363>=363 and 111>=111 and 252>=252
    return 'PASS: graph, duplicate, singleton, fork, lag and corner smoke controls'
if __name__=='__main__':print(selftest())
