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

# Independent geometric audit: one traversal of each unordered triangle of
# vertices and one choice of edge per side, retaining only closed offsets.
def triangle_direct(S,H):
    pair=collections.defaultdict(list)
    for h in H:pair[h['i'],h['j']].append(h)
    best=bad=0
    for a,b,c in itertools.combinations(range(len(S)),3):
        for ab,bc,ac in itertools.product(pair[a,b],pair[b,c],pair[a,c]):
            d,e,v=ab['offset'],bc['offset'],ac['offset']
            if d+e!=v:continue
            lo=max(ab['start'],bc['start']-d,ac['start'])
            hi=min(ab['end'],bc['end']-d,ac['end'])
            if lo>=hi:continue
            xmap=dict(zip(S[a][ab['start']:ab['end']],S[b][ab['other_start']:ab['other_end']]))
            ymap=dict(zip(S[b][bc['start']:bc['end']],S[c][bc['other_start']:bc['other_end']]))
            zmap=dict(zip(S[a][ac['start']:ac['end']],S[c][ac['other_start']:ac['other_end']]))
            good=set();wrong=set()
            for p in range(lo,hi):
                x=S[a][p]
                (good if ymap[xmap[x]]==zmap[x] else wrong).add(x)
            bad+=len(wrong)
            if not wrong:best=max(best,len(good))
    return best,6*bad

def direct_returns(S):
    out=[];possible=[];first=[]
    for lag in range(1,65):
        found=0;opts=0
        for x,y in itertools.combinations(S,2):
            diffs=[i for i in range(min(len(x),len(y))) if x[i]!=y[i]]
            if not diffs or diffs[0]==0:continue
            d=diffs[0]
            if d+lag<min(len(x),len(y)):
                opts+=1;found+=int(x[d+lag]==y[d+lag])
        out.append(found);possible.append(opts)
    return out,possible

def direct_noncommuting(H):
    n=0
    for f,g in itertools.combinations(H,2):
        if ae(f) and ae(g):continue
        a=dict(f['arrows']);b=dict(g['arrows'])
        for x in range(83):
            if x in a and x in b and b[x] in a and a[x] in b:
                n+=int(a[b[x]]!=b[a[x]])
    return n

def supplemental(S,H,r):
    opens=(24,24,24,5,9,5,20,20,20)
    def flat(seq,bins):
        c=collections.Counter(seq);n=sum(c.values())
        return (bins*sum(x*x for x in c.values())-n*n)/n if n else None
    masks=[set(range(n)) for n in opens];both=[set(x) for x in masks]
    for h in H:
        both[h['i']].update(range(h['start'],h['end']));both[h['j']].update(range(h['other_start'],h['other_end']))
    def labels(mask):return [v for i,s in enumerate(S) for j,v in enumerate(s) if j not in mask[i]]
    def pairs(mask):return [(s[j],s[j+1]) for i,s in enumerate(S) for j in range(len(s)-1) if j not in mask[i] and j+1 not in mask[i]]
    b=flat(labels(masks),83);bc=flat(labels(both),83)
    bodies=[collections.Counter(s[o:]) for s,o in zip(S,opens)];ns=[len(s)-o for s,o in zip(S,opens)];N=sum(ns)
    cross=math.fsum(2*(bodies[i][x]-ns[i]/83)*(bodies[j][x]-ns[j]/83) for i in range(9) for j in range(i+1,9) for x in range(83))
    def ranks(values):
        return [sum(v<x for v in values)+(sum(v==x for v in values)-1)/2 for x in values]
    e=ranks([sum(bodies[i][x] for i in range(0,9,2)) for x in range(83)])
    w=ranks([sum(bodies[i][x] for i in range(1,9,2)) for x in range(83)])
    em=sum(e)/83;wm=sum(w)/83;den=math.sqrt(math.fsum((x-em)**2 for x in e)*math.fsum((x-wm)**2 for x in w))
    rho=math.fsum((x-em)*(y-wm) for x,y in zip(e,w))/den if den else None
    hits=r['lag_counts'];opp=r['opportunities'];edges=((0,4),(4,8),(8,16),(16,32),(32,64))
    c=[sum(hits[a:z]) for a,z in edges];o=[sum(opp[a:z]) for a,z in edges]
    first=[]
    for x,y in itertools.combinations(S,2):
        d=next((i for i,(a,z) in enumerate(zip(x,y)) if a!=z),min(len(x),len(y)))
        if not 0<d<min(len(x),len(y)):continue
        k=next((j for j in range(1,min(33,len(x)-d,len(y)-d)) if x[d+j]==y[d+j]),None)
        if k is not None:first.append(k)
    import statistics
    n=sum(c[:4]);m=[None]*4
    if n and all(o[:4]):
        xx=[2.5,6.5,12.5,24.5];yy=[math.log((v+.5)/z) for v,z in zip(c,o)][:4];ww=o[:4]
        mx=sum(x*z for x,z in zip(xx,ww))/sum(ww);my=sum(y*z for y,z in zip(yy,ww))/sum(ww)
        slope=sum(z*(x-mx)*(y-my) for x,y,z in zip(xx,yy,ww))/sum(z*(x-mx)**2 for x,z in zip(xx,ww))
        plateau=sum(c[1:4])/sum(o[1:4]);near=sum(c[1:3])/sum(o[1:3]);early=(c[0]/o[0])/plateau if plateau else None;late=(c[3]/o[3])/near if near else None
        m=[c[0]/n,c[3]/n,slope,early/late if early is not None and late else None]
    weights=[o[0]*14/31,*o[1:4]];D=max(0.,132*math.fsum(v/n*math.log(v/n/(z/sum(weights))) for v,z in zip(c,weights) if v)) if n and sum(weights) and all(not v or z for v,z in zip(c,weights)) else 1000000.
    corner=b>=110.904 and r['S2']<=66;triple=corner and 83*cross/N>=32.5091324
    onset=triple and r['E8'] is not None and r['E8']<=.227
    return dict(flatness=flat(itertools.chain.from_iterable(S),83),b=b,bc=bc,T_b=flat(pairs(masks),6806),T_bc=flat(pairs(both),6806),EW_b=rho,C6=83*cross/N,doubles=sum(x==y for s in S for x,y in zip(s,s[1:])),P8=sum(k<=8 for k in first)/len(first) if first else None,median_onset=statistics.median(first) if first else None,pairs_with_returns=len(first),counts=c,bin_opportunities=o,marginals=m,D66=D,corner=corner,triple=triple,onset=onset,onset_134=corner and r['E8'] is not None and r['E8']<=15/66,onset_exact=triple and r['E8'] is not None and r['E8']<=15/66,shape_inside=r['S2']>0 and D<=7.814727903251179,onset_shape=onset and D<=7.814727903251179)
