"""Specification-built reducers. Passage H is the declared shared dependency."""
from collections import defaultdict
from itertools import combinations
EDGES=((0,4),(4,8),(8,16),(16,32),(32,64))
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def returns(S):
    hits=[0]*64;opps=[0]*64;first=[0]*64;risk=[0]*64
    for x,y in combinations(S,2):
        d=0
        while d<min(len(x),len(y)) and x[d]==y[d]:d+=1
        if d==0 or d==min(len(x),len(y)):continue
        alive=True
        for lag in range(1,min(65,len(x)-d,len(y)-d)):
            z=lag-1;opps[z]+=1
            if alive:risk[z]+=1
            if x[d+lag]==y[d+lag]:
                hits[z]+=1
                if alive:first[z]+=1;alive=False
    s2=sum(hits[:32]);return dict(lag_counts=hits,opportunities=opps,first_counts=first,risk_counts=risk,S2=s2,E8=sum(hits[:8])/s2 if s2 else None)
def structure(S,H):
    maps=[dict(x['arrows']) for x in H];nc=0
    for i,f in enumerate(maps):
        for j,g in enumerate(maps[:i]):
            h=H[i];z=H[j]
            if (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE and (z['i'],z['j'],z['start'],z['other_start'],z['length']) in AE:continue
            for a in f.keys()&g.keys():
                if g[a] in f and f[a] in g and f[g[a]]!=g[f[a]]:nc+=1
    adj=defaultdict(list);edges=[];offsets=defaultdict(set)
    for i,h in enumerate(H):
        offsets[h['i'],h['j']].add(h['offset']);f=maps[i]
        for e in [(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*i+1)]:edges.append(e);adj[e[0]].append(e)
    best=bad=0
    for a,b,s,t,d,f,code in edges:
        for z in adj[b]:
            if z[1]==a:continue
            for q in adj[z[1]]:
                if q[1]!=a or d+z[4]+q[4]!=0:continue
                lo=max(s,z[2]-d,q[2]-d-z[4]);hi=min(t,z[3]-d,q[3]-d-z[4])
                if lo>=hi:continue
                values=[q[5][z[5][f[x]]]==x for x in set(S[a][lo:hi])]
                bad+=values.count(False)
                if all(values):best=max(best,len(values))
    count=0
    def walk(root,at,seen,delta,lo,hi,first,last,depth):
        nonlocal count
        for a,b,s,t,d,f,code in adj[at]:
            if code==(last^1):continue
            l=max(lo,s-delta);u=min(hi,t-delta)
            if l>=u:continue
            if b==root:
                if depth+1<=8 and delta+d==0 and first<(code^1):count+=1
            elif depth+1<8 and b>root and b not in seen:walk(root,b,seen|{b},delta+d,l,u,first,code,depth+1)
            if count>=69:return
    for root in range(9):
        for a,b,s,t,d,f,code in adj[root]:
            if b>root:walk(root,b,{root,b},d,s,t,code,code,1)
            if count>=69:break
        if count>=69:break
    r=dict(passages=len(H),extras=sum((h['i'],h['j'],h['start'],h['other_start'],h['length']) not in AE for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=count,noncommuting=nc,triangle_agreements=best,triangle_failures=bad)
    r['hits']={k:r[k]>=v for k,v in dict(passages=18,extras=13,max_offsets=4,closures=69,noncommuting=119,triangle_agreements=25).items()};r['hits']['triangle_agreements'] &= bad==0
    r['five_joint']=all(v for k,v in r['hits'].items() if k!='max_offsets');r['six_joint']=all(r['hits'].values());return r
