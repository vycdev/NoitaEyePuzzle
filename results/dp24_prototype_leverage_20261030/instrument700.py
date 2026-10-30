"""Independent lag and decision instrument; no historical counter imports."""
import itertools, math

def lag(bodies,offset=0):
    hits=[0]*64; opportunities=[0]*64
    for i in range(len(bodies)):
        for j in range(i+1,len(bodies)):
            a,b=bodies[i],bodies[j]; n=min(len(a),len(b)); divergence=0
            while divergence<n and a[divergence]==b[divergence]:divergence+=1
            if divergence in (0,n):continue
            for index in range(64):
                at=divergence+1+index+offset
                if at<n:
                    opportunities[index]+=1;hits[index]+=int(a[at]==b[at])
    edges=(0,4,8,16,32,64)
    bins=[sum(hits[a:b]) for a,b in zip(edges,edges[1:])]
    denominators=[sum(opportunities[a:b]) for a,b in zip(edges,edges[1:])]
    return dict(hits=hits,opportunities=opportunities,bins=bins,denominators=denominators,S2=sum(hits[:32]),E8=sum(hits[:8])/sum(hits[:32]) if sum(hits[:32]) else None)

def decide(v,l):
    joint=(v['passages']>=18 and v['extras']>=13 and v['closures']>=69 and v['closure_status'] in ('AT_LEAST','EXACT') and v['noncommuting']>=119 and v['triangle_agreements']>=25 and v['triangle_failures']==0)
    c,o=l['bins'],l['denominators'];corner=45<=l['S2']<=95 and o[0]>0 and o[1]>0 and 144*c[0]<=6*o[0] and 144*c[1]>=8*o[1]
    return {'J5':joint,'C5':bool(joint and corner)}

def paired(pairs):
    counts=[0,0,0,0]; missing=0
    for a,b in pairs:
        if a is None or b is None:missing+=1;continue
        counts[2*int(a)+int(b)]+=1
    neg,pos=counts[1],counts[2]; n=neg+pos
    p=sum(math.comb(n,k) for k in range(pos,n+1))/2**n if n else 1.0
    return {'n':sum(counts),'missing':missing,'counts':counts,'difference':(pos-neg)/sum(counts) if sum(counts) else None,'p':p if sum(counts) else None}

def structure(bodies, passages, cap=20000000):
    """Compute graph-based floor certificates independently from passage maps."""
    from collections import defaultdict
    known={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
    is_known=lambda h:(h['i'],h['j'],h['start'],h['other_start'],h['length']) in known
    maps=[dict(h['arrows']) for h in passages]; noncommuting=0
    for i in range(len(maps)):
        for j in range(i):
            if is_known(passages[i]) and is_known(passages[j]):continue
            f,g=maps[i],maps[j]
            for x in f.keys() & g.keys():
                if g[x] in f and f[x] in g and f[g[x]]!=g[f[x]]:noncommuting+=1
    adj=defaultdict(list); offsets=defaultdict(set)
    for i,h in enumerate(passages):
        a,b=h['i'],h['j']; d=h['offset'];f=maps[i]; offsets[a,b].add(d)
        adj[a].append((b,h['start'],h['end'],d,f,2*i))
        adj[b].append((a,h['other_start'],h['other_end'],-d,{v:k for k,v in f.items()},2*i+1))
    best=bad=0
    for a in range(len(bodies)):
        for b,s,e,d,f,_ in adj[a]:
            for c,s2,e2,d2,g,_ in adj[b]:
                if c==a:continue
                for z,s3,e3,d3,h,_ in adj[c]:
                    if z!=a or d+d2+d3:continue
                    lo=max(s,s2-d,s3-d-d2);hi=min(e,e2-d,e3-d-d2)
                    if lo>=hi:continue
                    vals=set(bodies[a][lo:hi]);errors=sum(h[g[f[x]]]!=x for x in vals);bad+=errors
                    if not errors:best=max(best,len(vals))
    count=0;visited_nodes=0;exhausted=False
    def visit(root,at,seen,shift,lo,hi,first,previous,depth):
        nonlocal count,visited_nodes,exhausted
        visited_nodes+=1
        if visited_nodes>cap:exhausted=True;return
        for nxt,start,end,delta,_,edge in adj[at]:
            if edge==(previous^1):continue
            left=max(lo,start-shift);right=min(hi,end-shift)
            if left>=right:continue
            if nxt==root:
                if depth+1<=8 and shift+delta==0 and first<(edge^1):count+=1
            elif depth+1<8 and nxt>root and nxt not in seen:
                visit(root,nxt,seen|{nxt},shift+delta,left,right,first,edge,depth+1)
            if count>=69 or exhausted:return
    for root in range(len(bodies)):
        for nxt,s,e,d,_,edge in adj[root]:
            if nxt>root:visit(root,nxt,{root,nxt},d,s,e,edge,edge,1)
            if count>=69 or exhausted:break
        if count>=69 or exhausted:break
    return {'passages':len(passages),'extras':sum(not is_known(h) for h in passages),'closures':count,'closure_status':'UNKNOWN' if exhausted else 'AT_LEAST' if count>=69 else 'EXACT','noncommuting':noncommuting,'triangle_agreements':best,'triangle_failures':bad,'max_offsets':max(map(len,offsets.values()),default=0)}
