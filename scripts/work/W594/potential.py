"""Check 210 short-stream certificates via a sum of label positions."""
from draws import *
from collections import defaultdict,deque


def verify(i,j,n):
    maps=[{x:(a*x+b)%82 for x in range(n)} for a,b in (running.PAIRS[i],running.PAIRS[j])]
    nodes={}
    home={}
    for side,f in enumerate(maps):
        # Label each site by its terminal site (or minimum cycle site).
        groups=defaultdict(set)
        for x in range(82):
            t=x
            path=[]
            while t in f and t not in path:
                path.append(t)
                t=f[t]
            node=(side,min(path[path.index(t):]) if t in path else t)
            home[side,x]=node
            groups[node].add(x)
        nodes.update(groups)
    left=set(nodes)
    slopes={}
    max_gain=0
    while left:
        component=[min(left)]
        left.remove(component[0])
        for node in component:
            for z in nodes[node]:
                other=home[1-node[0],z]
                if other in left:
                    component.append(other)
                    left.remove(other)
        cyclic=[node for node in component if node[1] in maps[node[0]]]
        best=None
        for root in cyclic or component:
            local={root:(0,None)}
            q=deque([root])
            span=0
            while q:
                u=q.popleft()
                for z in sorted(nodes[u]):
                    v=home[1-u[0],z]
                    if v not in local:
                        height=local[u][0]+1
                        local[v]=(height,z)
                        q.append(v)
                        t=z
                        assert v[1] not in maps[v[0]]
                        while t!=v[1]:
                            t=maps[v[0]][t]
                            span+=height
            assert len(local)==len(component)
            if best is None or span<best[0]: best=span,local
        slopes.update(best[1])
    # Minimum possible gain in potential for emitting each label on each side.
    gain=[0]*82
    for node,(height,z) in slopes.items():
        side,terminal=node
        f=maps[side]
        if not height: continue
        assert terminal not in f
        pos={}
        for x in nodes[node]:
            d=0
            t=x
            while t!=terminal:
                t=f[t];d+=1
                assert d<=82
            pos[x]=-d*height
        max_gain-=pos[z]
        for label in nodes[node]:
            # Bound even across all permutations of this component.
            changes=[]
            for x in nodes[node]:
                if x not in f: continue
                y=f[x]
                if label==z:
                    changes.append(pos[y]-pos[x])
                else:
                    changes.append(pos[x]-pos[y])
                    if len(nodes[node])>2: changes.append(0)
            gain[label]+=min(changes,default=10**6)
    assert min(gain)>=1
    return max_gain


def main():
    rows=[]
    for i,j,n,a,b in read(OUT/'counts.json')['rows']:
        if max(a,b)>=135: continue
        m=verify(i,j,n)
        assert m==b and m<135
        rows.append([i,j,n,m])
    print(len(rows),max(r[3] for r in rows))
    write(OUT/'potential.json',rows)

if __name__=='__main__':
    main()
