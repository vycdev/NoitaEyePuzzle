"""Passage-only graph and independent five-floor/lag scoring for step 691."""
import collections,itertools
L=(98,102,117,101,136,123,118,119,113)
OFF=tuple(sum(L[:i]) for i in range(9))
REFERENCES=frozenset({(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)})
FLOORS={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}

def passage_edges(H):
    edges=set()
    for h in H:
        i,j=h['i'],h['j'];a,b=h['start'],h['other_start'];n=h['length']
        if not (0<=i<j<9 and 0<=a<a+n<=L[i] and 0<=b<b+n<=L[j] and h['end']==a+n and h['other_end']==b+n):raise ValueError('invalid canonical passage')
        for z in range(n):edges.add((OFF[i]+a+z,OFF[j]+b+z))
    return edges

def graph_union(edges):
    n=sum(L);parents=list(range(n));size=[1]*n
    def root(i):
        while i!=parents[i]:parents[i]=parents[parents[i]];i=parents[i]
        return i
    for a,b in edges:
        x,y=root(a),root(b)
        if x!=y:
            if size[x]<size[y]:x,y=y,x
            parents[y]=x;size[x]+=size[y]
    parts=[size[i] for i in range(n) if parents[i]==i and size[i]>1]
    return sum(parts),len(parts),sum(x-1 for x in parts)

def graph_bfs(edges):
    adj=collections.defaultdict(set)
    for a,b in edges:adj[a].add(b);adj[b].add(a)
    unseen=set(adj);parts=[]
    while unseen:
        v=unseen.pop();stack=[v];count=0
        while stack:
            x=stack.pop();count+=1
            for y in adj[x]:
                if y in unseen:unseen.remove(y);stack.append(y)
        parts.append(count)
    return sum(parts),len(parts),sum(x-1 for x in parts)

def lag(S):
    hits=[0]*64;possible=[0]*64
    for a,b in itertools.combinations(S,2):
        d=0
        while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
        if d==0 or d==min(len(a),len(b)):continue
        for lag in range(1,min(65,len(a)-d,len(b)-d)):
            possible[lag-1]+=1;hits[lag-1]+=a[d+lag]==b[d+lag]
    return hits,possible

def floors(S,H):
    maps=[dict(h['arrows']) for h in H]
    reference=[(h['i'],h['j'],h['start'],h['other_start'],h['length']) in REFERENCES for h in H]
    nc=0
    for i,f in enumerate(maps):
        for j in range(i):
            if reference[i] and reference[j]:continue
            g=maps[j]
            for a in f.keys() & g.keys():
                x=f.get(g[a]);y=g.get(f[a])
                if x is not None and y is not None and x!=y:nc+=1
    adj=collections.defaultdict(list);arcs=[]
    for i,h in enumerate(H):
        f=maps[i];inv={v:k for k,v in f.items()}
        for arc in [(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],inv,2*i+1)]:
            arcs.append(arc);adj[arc[0]].append(arc)
    best=0;failure=0
    for a,b,s,t,d,f,code in arcs:
        for _,c,s2,t2,d2,g,_ in adj[b]:
            if c==a:continue
            for _,end,s3,t3,d3,h,_ in adj[c]:
                if end!=a or d+d2+d3:continue
                lo=max(s,s2-d,s3-d-d2);hi=min(t,t2-d,t3-d-d2)
                if hi<=lo:continue
                vals={h[g[f[x]]] for x in S[a][lo:hi]}
                # Count distinct original labels, including failures separately.
                labels=set(S[a][lo:hi]);bad=sum(h[g[f[x]]]!=x for x in labels)
                failure+=bad
                if not bad:best=max(best,len(labels))
    count=nodes=0;capped=False
    def visit(root,at,seen,offset,lo,hi,first,last,depth):
        nonlocal count,nodes,capped
        nodes+=1
        if nodes>20000000:capped=True;return
        for _,b,s,t,d,_,code in adj[at]:
            if code==(last^1):continue
            lower=max(lo,s-offset);upper=min(hi,t-offset)
            if lower>=upper:continue
            if b==root:
                if depth+1<=8 and offset+d==0 and first<(code^1):count+=1
            elif depth+1<8 and b>root and b not in seen:
                visit(root,b,seen|{b},offset+d,lower,upper,first,code,depth+1)
            if capped or count>=69:return
    for root in range(9):
        for _,b,s,t,d,_,code in adj[root]:
            if b>root:visit(root,b,{root,b},d,s,t,code,code,1)
            if capped or count>=69:break
        if capped or count>=69:break
    v={'passages':len(H),'extras':sum(not v for v in reference),'closures':count,'noncommuting':nc,'triangle_agreements':best,'triangle_failures':failure,'closure_status':'UNKNOWN' if capped else 'AT_LEAST' if count>=69 else 'EXACT'}
    v['hits']={name:v[name]>=target and not(name=='closures' and capped) and not(name=='triangle_agreements' and failure) for name,target in FLOORS.items()}
    return v

def score(p):
    S,H=p['S'],p['H']
    if tuple(map(len,S))!=L:raise ValueError('invalid lengths')
    E=passage_edges(H);r,j,m=graph_union(E)
    if (r,j,m)!=graph_bfs(E):raise ValueError('graph routes disagree')
    h,o=lag(S);v=floors(S,H)
    if not sum(o[:4]) or not sum(o[4:8]):raise ValueError('missing lag opportunities')
    corner=all(v['hits'].values()) and 45<=sum(h[:32])<=95 and sum(h[:4])*144<=6*sum(o[:4]) and sum(h[4:8])*144>=8*sum(o[4:8])
    q=r>=363 and j>=111 and m>=252
    return {'trial':p['trial'],'id':p['id'],'parent_id':p.get('parent_id'),'language':p['language'],'book':p['book'],'source_hash':p['source_hash'],'status':'OK','R':r,'J':j,'M':m,'Q':q,'C':corner,'E':q and corner,'S2':sum(h[:32]),'lag_counts':h,'opportunities':o,'floors':v}
