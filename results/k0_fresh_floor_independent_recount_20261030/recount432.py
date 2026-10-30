#!/usr/bin/env python3
"""Independent structural instrument. No producer reducers or plaintext/key exports."""
import collections, itertools, json, math, time

AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
FLOORS={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}

def returns(S):
    hits=[0]*64; opp=[0]*64
    for a,b in itertools.combinations(S,2):
        d=0
        while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
        if d==0 or d==min(len(a),len(b)):continue
        for k in range(1,65):
            if d+k<len(a) and d+k<len(b):
                opp[k-1]+=1; hits[k-1]+=a[d+k]==b[d+k]
    n=sum(hits[:32]); return {'lag_counts':hits,'opportunities':opp,'S2':n,'E8':sum(hits[:8])/n if n else None}

def ae(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE

def check_spans(S,H):
    for h in H:
        a,b=h['i'],h['j']; x,y=h['start'],h['other_start']; n=h['length']
        assert 0<=a<b<len(S) and h['end']==x+n and h['other_end']==y+n and h['offset']==y-x
        assert 0<=x<x+n<=len(S[a]) and 0<=y<y+n<=len(S[b])
        pairs=list(zip(S[a][x:x+n],S[b][y:y+n])); f=dict(pairs)
        assert len(f)==len(set(v for _,v in pairs)) and len(f)==len(set(pairs))
        assert f==dict(h['arrows'])

def structure(S,H,seconds=60):
    check_spans(S,H)
    maps=[dict(h['arrows']) for h in H]; nc=0
    for i,j in itertools.combinations(range(len(H)),2):
        if ae(H[i]) and ae(H[j]):continue
        f,g=maps[i],maps[j]
        for x in f.keys() & g.keys():
            if g[x] in f and f[x] in g: nc+=f[g[x]]!=g[f[x]]
    adj=collections.defaultdict(list); offsets=collections.defaultdict(set)
    for i,h in enumerate(H):
        a,b=h['i'],h['j']; d=h['offset']; f=maps[i];offsets[a,b].add(d)
        adj[a].append((b,h['start'],h['end'],d,f,2*i))
        adj[b].append((a,h['other_start'],h['other_end'],-d,{v:k for k,v in f.items()},2*i+1))
    best=bad=0
    for a in range(len(S)):
        for b,lo,hi,d,f,_ in adj[a]:
            for c,l2,h2,e,g,_ in adj[b]:
                if c==a:continue
                for z,l3,h3,v,q,_ in adj[c]:
                    if z!=a or d+e+v:continue
                    low=max(lo,l2-d,l3-d-e); high=min(hi,h2-d,h3-d-e)
                    if low>=high:continue
                    agree=fail=0
                    for x in set(S[a][low:high]):
                        if q[g[f[x]]]==x: agree+=1
                        else:fail+=1
                    bad+=fail
                    if not fail:best=max(best,agree)
    count=0;deadline=time.monotonic()+seconds; capped=False
    def visit(root,at,seen,delta,lo,hi,first,last,depth):
        nonlocal count,capped
        if time.monotonic()>=deadline:capped=True;return
        for b,s,t,d,_,code in adj[at]:
            if code==last^1:continue
            low=max(lo,s-delta);high=min(hi,t-delta)
            if low>=high:continue
            if b==root and depth+1<=8 and delta+d==0 and first<(code^1):count+=1
            elif b>root and b not in seen and depth+1<8:visit(root,b,seen|{b},delta+d,low,high,first,code,depth+1)
            if capped or count>=69:return
    for root in range(len(S)):
        for b,s,t,d,_,code in adj[root]:
            if b>root:visit(root,b,{root,b},d,s,t,code,code,1)
            if capped or count>=69:break
        if capped or count>=69:break
    v={'passages':len(H),'extras':sum(not ae(h) for h in H),'max_offsets':max(map(len,offsets.values()),default=0),'closures':count,'closure_status':'UNKNOWN' if capped else 'AT_LEAST' if count>=69 else 'EXACT','noncommuting':nc,'triangle_agreements':best,'triangle_failures':bad}
    v['hits']={k:None if k=='closures' and capped else v[k]>=t and (k!='triangle_agreements' or bad==0) for k,t in FLOORS.items()}
    v['joint']=False if False in v['hits'].values() else None if None in v['hits'].values() else True
    return v

def cp(k,n,alpha=.05):
    # Independent inversion of binomial tail probabilities by bisection.
    def tail(p,ge):
        return math.fsum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in (range(k,n+1) if ge else range(0,k+1)))
    def inv(target,ge):
        lo,hi=0.,1.
        for _ in range(80):
            m=(lo+hi)/2
            if (tail(m,ge)<target)==ge:lo=m
            else:hi=m
        return (lo+hi)/2
    return (0. if k==0 else inv(alpha/2,True),1. if k==n else inv(alpha/2,False))

def preflight():
    # Minimal lag shift and elementary independent binomial endpoint checks.
    a=list(range(50));b=a[:2]+list(range(100,148));b[10]=a[10]
    r=returns([a,b]);assert r['lag_counts'][7]==1 and r['S2']==1 and r['E8']==1
    b[10]=200;b[11]=a[11];r=returns([a,b]);assert r['lag_counts'][8]==1 and r['E8']==0
    assert abs(cp(0,1)[1]-.975)<1e-12 and abs(cp(1,1)[0]-.025)<1e-12
    print(json.dumps({'lag8_9':True,'elementary_cp':True,'full_serialized_instrument':False,'reason':'serialized exporter, comparator, rate/report, and empty rebuild controls are not yet implemented'},sort_keys=True))

if __name__=='__main__':preflight()
