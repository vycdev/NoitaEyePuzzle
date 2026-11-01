"""Step814: explicit conflicts, suffix right bounds, then native predicates."""
from itertools import combinations

def previous(a):
    last={}; out=[]
    for p,x in enumerate(a): out.append(last.get(x,-1)); last[x]=p
    return out

def annotate(bodies):
    prefix=[]; cuts=[0]*len(bodies)
    for i,j in combinations(range(len(bodies)),2):
        mask=[int(x==y) for x,y in zip(bodies[i],bodies[j])]
        p=0
        while p<len(mask) and mask[p]: p+=1
        cuts[j]=max(cuts[j],p); prefix.append([i,j,mask])
    records=[]
    for i,a in enumerate(bodies):
        for j,b in enumerate(bodies):
            if i==j: continue
            for d in range(-len(a),len(b)+1):
                u=max(0,-d); h=min(len(a),len(b)-d)
                lo=max(u,cuts[i],cuts[j]-d)
                retained=[]; discarded=[]
                for p in range(u,h):
                    for q in range(p+1,h):
                        x=a[p]==a[q]; y=b[p+d]==b[q+d]
                        if x!=y:
                            c=[p,q,'F' if x else 'I']
                            (retained if lo<=p else discarded).append(c)
                records.append(dict(pair=[i,j],d=d,raw=[u,h],domain=[lo,h],
                    literals=[int(a[p]==b[p+d]) for p in range(u,h)],
                    conflicts=retained,discarded=discarded))
    return dict(lengths=list(map(len,bodies)),cuts=cuts,prefix=prefix,
                previous=[previous(a) for a in bodies],records=records)

def intervals(annotation,L,R,mutant=None):
    maximal=[]; filtered=[]
    for z in annotation['records']:
        i,j=z['pair']; d=z['d']; lo,hi=z['domain']; u=z['raw'][0]
        if lo>=hi: continue
        first=[hi]*(hi-lo+1)
        for p,q,_ in z['conflicts']: first[p-lo]=min(first[p-lo],q)
        for k in range(len(first)-2,-1,-1): first[k]=min(first[k],first[k+1])
        prev=annotation['previous'][i]
        def passed(s,t):
            rich=sum(prev[p]>=s for p in range(s,t))
            if mutant=='predecessor_outside': rich=sum(prev[p]>=0 for p in range(s,t))
            if mutant=='pair_count':
                rich=0
                for q in range(s,t):
                    p=prev[q]
                    while p>=s: rich+=1; p=prev[p]
            lit=sum(z['literals'][p-u] for p in range(s,t))
            return t-s>=L and rich>=R and 4*lit<=t-s
        for k,t in enumerate(first[:-1]):
            s=lo+k
            if k and t==first[k-1]: continue
            w=[i,j,d,s,t]; maximal.append(w)
            if passed(s,t): filtered.append(w)
        if mutant=='filter_first':
            candidates=[[i,j,d,s,t] for s in range(lo,hi) for t in range(s+1,first[s-lo]+1) if passed(s,t)]
            filtered=[w for w in filtered if w[:3]!=[i,j,d]]
            filtered.extend(w for w in candidates if not any(v[3]<=w[3] and w[4]<=v[4] and v!=w for v in candidates))
    return sorted(maximal),sorted(filtered)

def closures(windows):
    return [[a,b,[max(a[3],b[3]),min(a[4],b[4])]] for a,b in combinations(windows,2)
            if a[:3]==b[:3] and max(a[3],b[3])<min(a[4],b[4])]

def package(annotation,maximal,filtered):
    raw=[w for w in filtered if w[0]<w[1]]; groups={}; edges=set()
    for i,j,d,s,t in raw:
        groups.setdefault((i,j,d),[]).append((s,t))
        edges.update(((i,p),(j,p+d)) for p in range(s,t))
    unions=[]
    for key,spans in sorted(groups.items()):
        runs=[]
        for s,t in sorted(spans):
            if runs and s<runs[-1][1]: runs[-1][1]=max(t,runs[-1][1])
            else: runs.append([s,t])
        unions.extend([*key,s,t] for s,t in runs)
    adj={}
    for a,b in edges: adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
    components=[]; unseen=set(adj)
    while unseen:
        stack=[min(unseen)]; seen=set()
        while stack:
            a=stack.pop()
            if a not in seen: seen.add(a); stack.extend(adj[a]-seen)
        unseen-=seen; components.append([list(v) for v in sorted(seen)])
    G=dict(lengths=annotation['lengths'],cuts=annotation['cuts'],unions=unions,
           edges=[[list(a),list(b)] for a,b in sorted(edges)],components=sorted(components))
    return dict(status='EXACT',ordered_maximal=maximal,ordered_filtered=filtered,
                windows=raw,G=G,raw_closures=closures(raw),merged_closures=closures(unions))

def observe(annotation,L,R,mutant=None): return package(annotation,*intervals(annotation,L,R,mutant))

def named(bodies,packet):
    dictionaries=[]
    for a in bodies:
        p=previous(a); dictionaries.append([[k,a[k]] for k in range(len(a)) if p[k]<0])
    maps=[]
    for i,j,d,s,t in packet['ordered_filtered']:
        maps.append([[i,j,d,s,t],[[x,y] for x,y in sorted(set(zip(bodies[i][s:t],bodies[j][s+d:t+d]))) ]])
    return dict(dictionaries=dictionaries,maps=maps)
