"""Step147 specification-first exhaustive cross-body windows and equality graphs."""
from itertools import combinations

def detect(bodies):
    cuts=[]
    for i,a in enumerate(bodies):
        lengths=[]
        for b in bodies[:i]:
            k=0
            while k<min(len(a),len(b)) and a[k]==b[k]: k+=1
            lengths.append(k)
        cuts.append(max(lengths,default=0))
    windows=[]
    for i,j in combinations(range(len(bodies)),2):
        a,b=bodies[i],bodies[j]
        for x in range(cuts[i],len(a)):
            for y in range(cuts[j],len(b)):
                f={}; r={}; k=0
                while x+k<len(a) and y+k<len(b):
                    u,v=a[x+k],b[y+k]
                    if (u in f and f[u]!=v) or (v in r and r[v]!=u): break
                    f[u]=v; r[v]=u; k+=1
                if k<24 or k-len(f)<3: continue
                if sum(a[x+t]==b[y+t] for t in range(k))*4>k: continue
                if x>cuts[i] and y>cuts[j]:
                    u,v=a[x-1],b[y-1]
                    if (u not in f or f[u]==v) and (v not in r or r[v]==u): continue
                windows.append((i,j,x,y,k,tuple(sorted(f.items()))))
    return windows

def graph(lengths,windows):
    nodes=[(i,j) for i,n in enumerate(lengths) for j in range(n)]
    p={x:x for x in nodes}; direct=set(); adj={x:set() for x in nodes}
    def find(x):
        while p[x]!=x: x=p[x]
        return x
    for i,j,x,y,k,_ in windows:
        for t in range(k):
            a,b=(i,x+t),(j,y+t); a,b=sorted((a,b)); direct.add((a,b))
            p[find(a)]=find(b); adj[a].add(b); adj[b].add(a)
    groups={}
    for n in nodes: groups.setdefault(find(n),[]).append(n)
    uf=sorted(tuple(sorted(g)) for g in groups.values())
    unseen=set(nodes); bfs=[]
    while unseen:
        start=min(unseen); unseen.remove(start); stack=[start]; comp=[]
        while stack:
            u=stack.pop(); comp.append(u)
            for v in adj[u]:
                if v in unseen: unseen.remove(v); stack.append(v)
        bfs.append(tuple(sorted(comp)))
    assert uf==sorted(bfs)
    closure=set(pair for g in uf for pair in combinations(g,2))
    return {'direct':sorted(direct),'closure':sorted(closure),'same_body':sorted((a,b) for a,b in closure if a[0]==b[0]),'components':uf,'rank':sum(len(g)-1 for g in uf)}
