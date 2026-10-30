"""Independent graph, span and bounded closure recount from physical packets."""
from collections import defaultdict
from itertools import combinations

ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def recount(S,H,node_cap=20000000,corrupt_edge=None):
    edges=[]; adj=defaultdict(list); maps=[]; extras=[]; offsets=defaultdict(set)
    for h in H:
        i,j,x,y,n=(h[k] for k in ('i','j','start','other_start','length'))
        a,b=S[i][x:x+n],S[j][y:y+n]
        assert i<j and n>=24 and len(a)==len(b)==n and h['offset']==y-x
        assert h['end']==x+n and h['other_end']==y+n
        assert all((a[u]==a[v])==(b[u]==b[v]) for u in range(n) for v in range(u))
        pairs=sorted(set(zip(a,b))); assert [list(z) for z in pairs]==h['arrows']
        assert h['distinct']==len(pairs) and h['strength']==n-len(pairs)>=3
        assert h['literal_equalities']==sum(u==v for u,v in zip(a,b))<=n/4
        offsets[i,j].add(y-x); m=dict(pairs); maps.append(m); extras.append((i,j,x,y,n) not in ANCHORS)
        for fr,to,start,shift,mapping in ((i,j,x,y-x,m),(j,i,y,x-y,{v:k for k,v in m.items()})):

            if corrupt_edge==len(edges) and len(mapping)>1:
                mapping=dict(mapping); a,b=list(mapping)[:2]; mapping[a],mapping[b]=mapping[b],mapping[a]
            e=(fr,to,start,start+n,shift,mapping,len(edges)); edges.append(e); adj[fr].append(e)
    noncommuting=0
    for u,v in combinations(range(len(H)),2):
        if extras[u] or extras[v]:
            f,g=maps[u],maps[v]
            noncommuting+=sum(f[g[k]]!=g[f[k]] for k in f.keys() & g.keys() if g[k] in f and f[k] in g)
    support=conflicts=0
    for e in edges:
        for f in adj[e[1]]:
            if f[1]==e[0]: continue
            for g in adj[f[1]]:
                if g[1]!=e[0] or e[4]+f[4]+g[4]!=0: continue
                lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]); hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
                if lo>=hi: continue
                valid=[g[5][f[5][e[5][v]]]==v for v in set(S[e[0]][lo:hi])]
                conflicts+=valid.count(False)
                if all(valid): support=max(support,len(valid))
    closures=nodes=0; unknown=False
    def walk(root,at,visited,shift,lo,hi,first,last,depth):
        nonlocal closures,nodes,unknown
        nodes+=1
        if nodes>node_cap: unknown=True; return
        for e in adj[at]:
            if e[6]==(last^1):continue
            left=max(lo,e[2]-shift); right=min(hi,e[3]-shift)
            if left>=right:continue
            if e[1]==root:
                if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):closures+=1
            elif depth+1<8 and e[1]>root and e[1] not in visited:
                walk(root,e[1],visited|{e[1]},shift+e[4],left,right,first,e[6],depth+1)
            if unknown or closures>=70:return
    for root in range(len(S)):
        for e in adj[root]:
            if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
            if unknown or closures>=70:break
        if unknown or closures>=70:break
    return {'passages':len(H),'extras':sum(extras),'noncommuting':noncommuting,'triangle_agreements':support,'triangle_failures':conflicts,'closures':closures,'closure_status':'UNKNOWN' if unknown else 'AT_LEAST' if closures>=70 else 'EXACT','max_offsets':max((len(v) for v in offsets.values()),default=0),'pair_offsets':{f'{i},{j}':sorted(v) for (i,j),v in offsets.items()}}
