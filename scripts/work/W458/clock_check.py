"""Necessary parity conditions. No reconstruction of a wheel, key or sign tape."""
from collections import defaultdict,deque
from itertools import combinations,product
from pathlib import Path
import json

OUT=Path('results/work/W458')
A=('east1','west1','east2')
B=('east4','west4','east5')


def linked(relations):
    adj=defaultdict(list)
    for k,(i,j,flip,*_) in enumerate(relations):
        adj[i].append((j,flip,k))
        adj[j].append((i,flip,k))
    return adj


def inconsistent(rels):
    # Union-find with relative parity, transient representative IDs only.
    parent={}
    def root(n):
        node=n
        dist=0
        while node in parent:
            node,d=parent[node]
            dist^=d
        return node,dist
    for i,j,flip,*_ in rels:
        x,u=root(i)
        y,v=root(j)
        if x==y:
            if flip!=u^v:
                return True
        else:
            parent[x]=(y,u^v^flip)
    return False


def shortest(rels):
    graph=linked(rels)
    best=[]
    for start in graph:
        q=deque([(start,0,[])])
        seen={(start,0)}
        while q:
            i,f,path=q.popleft()
            if i==start and f:
                if not best or len(path)<len(best): best=path
                break
            for j,d,k in graph[i]:
                if (j,d^f) not in seen:
                    seen.add((j,d^f))
                    q.append((j,d^f,path+[k]))
    assert bool(best)==inconsistent(rels)
    return [rels[k] for k in best]


def controls():
    # Exhaust all absent/equal/opposite relation combinations on three clock slots including loops.
    for states in product([None,0,1],repeat=6):
        rels=[(i,j,f) for (i,j),f in zip([(0,0),(1,1),(2,2),(0,1),(0,2),(1,2)],states) if f!=None]
        assert bool(shortest(rels))==all(any(bits[i]^bits[j]!=f for i,j,f in rels)
                                          for bits in product(range(2),repeat=3))
    assert len(shortest([(1,2,1),(2,3,1),(1,3,1)]))==3
    assert len(shortest([(0,2,1),(0,2,0)]))==2


def copy(n,j):
    return 1<=j<=(23 if n in A else 19 if n in B else 0)


def relations(rows):
    groups=defaultdict(list)
    for n,w in rows.items():
        for j,(a,b) in enumerate(zip(w,w[1:])):
            assert a!=b
            groups[tuple(sorted((a,b)))].append((n,j,a,b))
    return [(u[1],v[1],int(u[2]!=v[2]),u,v) for entries in groups.values()
            for u,v in combinations(entries,2)]


def check(rels):
    no_loops=[r for r in rels if r[0]!=r[1]]
    return dict(pairs=len(rels),reverse=sum(r[2] for r in rels),
                distinct_constraints=len({(min(i,j),max(i,j),d) for i,j,d,*_ in no_loops}),
                shortest=shortest(rels),without_self=shortest(no_loops))


def main():
    controls()
    raw={n:m['values'] for n,m in json.loads(Path('data/derived/messages.json').read_text())['messages'].items()}
    output={}
    for o in ('123456','125346','152346'):
        ids=[j for b in o for j in range((int(b)-1)*26,min(137,int(b)*26))]
        rows=dict(raw,east3=[raw['east3'][i] for i in ids])
        rel=relations(rows)
        incident=[r for r in rel if any(copy(n,j) for n,j,*_ in r[3:])]
        scopes={k:check([r for r in rel if all(t[0] in names for t in r[3:])])
                for k,names in [('A',A),('B',B),('union',A+B),('all',rows)]}
        scopes['incident']=check(incident)
        scopes['external_reverses']=[r for r in incident if r[2]]
        scopes['physical_replay']=[[ids[j:j+2] if n=='east3' else [j,j+1] for n,j,*_ in r[3:]]
                                   for r in scopes['external_reverses']]
        scopes['reciprocal_types']=len({tuple(sorted(r[3][2:])) for r in rel if r[2]})
        print(o,scopes['reciprocal_types'])
        for k in ['A','B','union','incident','all']:
            s=scopes[k]
            print(k,s['pairs'],s['reverse'],s['distinct_constraints'],len(s['shortest']),len(s['without_self']))
        print(scopes['all']['without_self'],scopes['external_reverses'][::3])
        output[o]=scopes
    (OUT/'clock.json').write_text(json.dumps(output,indent=1)+'\n')


if __name__=='__main__': main()
