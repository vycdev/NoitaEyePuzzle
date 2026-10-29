"""Independent enumeration of passage windows and structure thresholds."""
import itertools,collections
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def windows(S):
    cuts=[max([0]+[next((t for t,(x,y) in enumerate(zip(s,prev)) if x!=y),min(len(s),len(prev))) for prev in S[:i]]) for i,s in enumerate(S)]
    out=[]
    for i,j in itertools.combinations(range(9),2):
        x,y=S[i],S[j]
        for off in range(1-len(x),len(y)):
            lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(x),len(y)-off)
            if hi-lo<24:continue
            last=-1
            for a in range(lo,hi-23):
                f={};rev={};equal=0;b=a
                while b<hi:
                    u,v=x[b],y[b+off]
                    if (u in f and f[u]!=v) or (v in rev and rev[v]!=u):break
                    f[u]=v;rev[v]=u;equal+=u==v;b+=1
                if b>last and b-a>=24 and 4*equal<=b-a and b-a-len(f)>=3:
                    out.append(dict(i=i,j=j,start=a,end=b,other_start=a+off,other_end=b+off,offset=off,length=b-a,arrows=sorted(f.items())))
                last=max(last,b)
    return out
def summary(S,H):
    def key(h):return h['i'],h['j'],h['start'],h['other_start'],h['length']
    maps=[dict(h['arrows']) for h in H]; offsets=collections.defaultdict(set)
    for h in H:offsets[h['i'],h['j']].add(h['offset'])
    non=0
    for i,j in itertools.combinations(range(len(H)),2):
        if key(H[i]) in AE and key(H[j]) in AE:continue
        f,g=maps[i],maps[j]
        for a in f.keys()&g.keys():
            x=g.get(f[a]);y=f.get(g[a]);non+=x is not None and y is not None and x!=y
    edges=[]
    for i,h in enumerate(H):
        f=maps[i];edges.append((h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i));edges.append((h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*i+1))
    adj=collections.defaultdict(list)
    for e in edges:adj[e[0]].append(e)
    best=bad=0
    for e in edges:
        a,b,lo,hi,d,f,c=e
        for z in adj[b]:
            if z[1]==a:continue
            for w in adj[z[1]]:
                if w[1]!=a or d+z[4]+w[4]!=0:continue
                l=max(lo,z[2]-d,w[2]-d-z[4]);r=min(hi,z[3]-d,w[3]-d-z[4])
                if l>=r:continue
                vals=[w[5][z[5][f[x]]]==x for x in set(S[a][l:r])];bad+=vals.count(False)
                if all(vals):best=max(best,len(vals))
    count=0
    def visit(root,at,seen,offset,lo,hi,first,last,depth):
        nonlocal count
        for e in adj[at]:
            if e[6]==(last^1):continue
            l=max(lo,e[2]-offset);r=min(hi,e[3]-offset)
            if l>=r:continue
            off=offset+e[4];dep=depth+1;b=e[1]
            if b==root and dep>=2 and dep<=8 and off==0 and first<(e[6]^1):count+=1
            elif dep<8 and b>root and b not in seen:visit(root,b,seen|{b},off,l,r,first,e[6],dep)
            if count>=69:return
    for root in range(9):
        for e in adj[root]:
            if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
            if count>=69:break
        if count>=69:break
    return dict(passages=len(H),extras=sum(key(h) not in AE for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=count,noncommuting=non,triangle_agreements=best,triangle_failures=bad)
