"""Shared producer graph-certificate algorithm; not an independent graph discovery."""
import collections
FLOORS=dict(passages=18,extras=13,max_offsets=4,closures=69,noncommuting=119,triangle_agreements=25)
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def is_ae(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE

def structure_count(S,H,node_cap=20000000):
    maps=[dict(h['arrows']) for h in H];nc=0
    for i,f in enumerate(maps):
        for j,g in enumerate(maps[:i]):
            if is_ae(H[i]) and is_ae(H[j]):continue
            for a in f.keys()&g.keys():
                fg=f.get(g[a]);gf=g.get(f[a])
                if fg is not None and gf is not None:nc+=fg!=gf
    adj=collections.defaultdict(list);edges=[];offsets=collections.defaultdict(set)
    for i,h in enumerate(H):
        offsets[h['i'],h['j']].add(h['offset']);f=maps[i]
        for edge in [(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),
                     (h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*i+1)]:
            edges.append(edge);adj[edge[0]].append(edge)
    best=bad=0
    for a,b,s,t,d,f,code in edges:
        for z in adj[b]:
            if z[1]==a:continue
            for q in adj[z[1]]:
                if q[1]!=a or d+z[4]+q[4]!=0:continue
                lo=max(s,z[2]-d,q[2]-d-z[4]);hi=min(t,z[3]-d,q[3]-d-z[4])
                if lo>=hi:continue
                agree=fail=0
                for x in set(S[a][lo:hi]):
                    r=q[5][z[5][f[x]]]
                    if r==x:agree+=1
                    else:fail+=1
                bad+=fail
                if not fail:best=max(best,agree)
    count=nodes=0;capped=False
    def walk(root,at,seen,delta,lo,hi,first,last,depth):
        nonlocal count,nodes,capped
        nodes+=1
        if nodes>node_cap:capped=True;return
        for a,b,s,t,d,f,code in adj[at]:
            if code==(last^1):continue
            lower=max(lo,s-delta);upper=min(hi,t-delta)
            if lower>=upper:continue
            if b==root:
                if depth+1<=8 and delta+d==0 and first<(code^1):
                    count+=1
                    if count>=69:return
            elif depth+1<8 and b>root and b not in seen:
                walk(root,b,seen|{b},delta+d,lower,upper,first,code,depth+1)
            if capped or count>=69:return
    for root in range(9):
        for a,b,s,t,d,f,code in adj[root]:
            if b>root:walk(root,b,{root,b},d,s,t,code,code,1)
            if capped or count>=69:break
        if capped or count>=69:break
    result=dict(passages=len(H),extras=sum(not is_ae(h) for h in H),max_offsets=max((len(v) for v in offsets.values()),default=0),closures=count,closure_status='UNKNOWN' if capped else 'AT_LEAST' if count>=69 else 'EXACT',noncommuting=nc,triangle_agreements=best,triangle_failures=bad)
    result['hits']={k:result[k]>=threshold and not(k=='closures' and capped) and not(k=='triangle_agreements' and bad) for k,threshold in FLOORS.items()}
    result['joint']=all(result['hits'].values())
    return result
