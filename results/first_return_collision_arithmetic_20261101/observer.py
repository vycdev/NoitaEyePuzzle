"""Independent full raw-cycle deletion observer, including every state/pair."""
def build(p,n,visible=None):
    visible=set(range(n)) if visible is None else set(visible)
    maps=[]; hops=[]; runs=[]
    for b in range(1,p):
        cycle=[(j*b)%p for j in range(p)]
        positions=[j for j,z in enumerate(cycle) if z in visible]
        successors={}; lengths={}
        for index,j in enumerate(positions):
            k=positions[(index+1)%len(positions)]
            distance=(k-j)%p
            x=cycle[j]; y=cycle[k]
            successors[x]=y; lengths[x]=distance
            if distance>1:
                runs.append([b,(j+1)%p,distance-1,x,y])
        maps.append([successors[x] for x in sorted(visible)])
        hops.append([lengths[x] for x in sorted(visible)])
    pairs=[]
    for b in range(1,p):
        for d in range(b+1,p):
            witnesses=[]
            for index,x in enumerate(sorted(visible)):
                if maps[b-1][index]==maps[d-1][index]:
                    witnesses.append([x,maps[b-1][index],hops[b-1][index],hops[d-1][index]])
            pairs.append([b,d,witnesses])
    return dict(p=p,n=n,runs=sorted(runs),maps=maps,hops=hops,pairs=pairs)
