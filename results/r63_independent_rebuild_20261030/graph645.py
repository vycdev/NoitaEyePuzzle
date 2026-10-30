"""Synthetic graph/lag counting with explicitly supplied reference identities.

An unknown reference set stays UNKNOWN; do not replace it by an empty set.
"""
from collections import defaultdict
from itertools import combinations
from source645 import lcp

def returns(S):
    hits=[0]*64;opps=[0]*64;first=[]
    for a,b in combinations(S,2):
        d=lcp(a,b)
        if d==0 or d>=min(len(a),len(b)):continue
        found=None
        for lag in range(1,min(65,len(a)-d,len(b)-d)):
            opps[lag-1]+=1
            if a[d+lag]==b[d+lag]:
                hits[lag-1]+=1
                if found is None and lag<=32:found=lag
        if found is not None:first.append(found)
    edges=[(0,4),(4,8),(8,16),(16,32),(32,64)]
    bins=[sum(hits[a:b]) for a,b in edges]; opportunities=[sum(opps[a:b]) for a,b in edges]
    total=sum(hits[:32]);return {'S2':total,'E8':sum(hits[:8])/total if total else None,'lag_counts':hits,'opportunities':opps,'bin_hits':bins,'bin_opportunities':opportunities,'first_returns':first}
def structural(S,H,anchors,cap=20000000):
    maps=[dict(h['arrows']) for h in H]
    offsets=defaultdict(set)
    for h in H:offsets[h['i'],h['j']].add(h['offset'])
    is_anchor=None if anchors is None else [tuple(h[z] for z in ('i','j','start','other_start','length')) in anchors for h in H]
    extras=None if is_anchor is None else len(H)-sum(is_anchor)
    nc=None
    if is_anchor is not None:
        nc=0
        for i,f in enumerate(maps):
            for j in range(i):
                if is_anchor[i] and is_anchor[j]:continue
                g=maps[j]
                for a in f.keys()&g.keys():
                    if g[a] in f and f[a] in g and f[g[a]]!=g[f[a]]:nc+=1
    adj=defaultdict(list)
    for index,(h,f) in enumerate(zip(H,maps)):
        i,j=h['i'],h['j'];d=h['offset']
        adj[i].append((j,h['start'],h['end'],d,f,2*index))
        adj[j].append((i,h['other_start'],h['other_end'],-d,{v:k for k,v in f.items()},2*index+1))
    agreement=conflict=0
    for a in range(9):
        for b,s,t,d,f,_ in adj[a]:
            for c,u,v,e,g,_ in adj[b]:
                if c==a:continue
                for z,w,x,q,h,_ in adj[c]:
                    if z!=a or d+e+q:continue
                    lo=max(s,u-d,w-d-e);hi=min(t,v-d,x-d-e)
                    if lo>=hi:continue
                    good=bad=0
                    for sym in set(S[a][lo:hi]):
                        end=h[g[f[sym]]];good+=end==sym;bad+=end!=sym
                    conflict+=bad
                    if not bad:agreement=max(agreement,good)
    nodes=0;closures=0;capped=False
    def walk(root,at,visited,shift,lo,hi,first,last,depth):
        nonlocal nodes,closures,capped
        nodes+=1
        if nodes>cap:capped=True;return
        for nxt,start,end,d,_,code in adj[at]:
            if code==(last^1):continue
            low=max(lo,start-shift);high=min(hi,end-shift)
            if low>=high:continue
            if nxt==root:
                if depth+1<=8 and shift+d==0 and first<(code^1):closures+=1
            elif depth+1<8 and nxt>root and nxt not in visited:
                walk(root,nxt,visited|{nxt},shift+d,low,high,first,code,depth+1)
            if capped or closures>=69:return
    for root in range(9):
        for b,s,t,d,_,code in adj[root]:
            if b>root:walk(root,b,{root,b},d,s,t,code,code,1)
            if capped or closures>=69:break
        if capped or closures>=69:break
    return {'passages':len(H),'extras':extras,'noncommuting':nc,'closures':closures,'closure_status':'UNKNOWN' if capped else 'AT_LEAST' if closures>=69 else 'EXACT','triangle_agreements':agreement,'triangle_conflicts':conflict,'max_offsets':max(map(len,offsets.values()),default=0)}
def classify(g,r):
    tests={'passages':g['passages']>=18,'extras':None if g['extras'] is None else g['extras']>=13,'closures':None if g['closure_status']=='UNKNOWN' else g['closures']>=69,'noncommuting':None if g['noncommuting'] is None else g['noncommuting']>=119,'triangle':g['triangle_agreements']>=25 and g['triangle_conflicts']==0}
    joint=False if False in tests.values() else None if None in tests.values() else True
    o=r['bin_opportunities'];h=r['bin_hits']
    corner=joint and 45<=r['S2']<=95 and o[0]>0 and o[1]>0 and h[0]*144<=6*o[0] and h[1]*144>=8*o[1] if joint is not None else None
    return {'floors':tests,'J5':joint,'C5':corner}
