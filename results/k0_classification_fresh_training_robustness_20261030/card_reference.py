"""Step172 specification-written counters. No historical imports, RNG or source access."""
import collections
import itertools
import math
import statistics
import time

OPEN=(24,24,24,5,9,5,20,20,20)
LENGTHS=(98,102,117,101,136,123,118,119,113)
PREFIX=(24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20)
EDGES=((0,4),(4,8),(8,16),(16,32),(32,64))
SCALARS=dict(flatness=155.4469328140214,b=110.9041095890411,bc=92.26900584795321,T_b=7116.508650519031,T_bc=6863.093117408906,EW_b=.08782557042401293)
FLOORS=dict(passages=18,extras=13,max_offsets=4,closures=69,noncommuting=119,triangle_agreements=25)
PUBLISHED=(.06060606060606061,.5151515151515151,.010473108393564188,.4958886780518659)
MARGINAL_NAMES=('F_early','F_late','log_rate_slope','R_early_over_R_flat')
REGION=7.814727903251179
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}

def lcp(a,b):
    return next((p for p,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))

def lag_count(S):
    hits=[0]*64;opp=[0]*64;first=[]
    for a,b in itertools.combinations(S,2):
        d=lcp(a,b)
        if not 0<d<min(len(a),len(b)):continue
        pair=[]
        for k in range(1,min(65,len(a)-d,len(b)-d)):
            opp[k-1]+=1
            if a[d+k]==b[d+k]:
                hits[k-1]+=1
                if k<=32:pair.append(k)
        if pair:first.append(pair[0])
    total=sum(hits[:32]);c=[sum(hits[a:b]) for a,b in EDGES];o=[sum(opp[a:b]) for a,b in EDGES]
    return dict(S2=total,E8=sum(hits[:8])/total if total else None,P8=sum(k<=8 for k in first)/len(first) if first else None,
                median_onset=statistics.median(first) if first else None,pairs_with_returns=len(first),lag_counts=hits,opportunities=opp,counts=c,bin_opportunities=o)

def marginals(c,o):
    n=sum(c[:4])
    if n==0 or any(v==0 for v in o[:4]):return [None]*4
    x=(2.5,6.5,12.5,24.5);w=o[:4];y=[math.log((v+.5)/t) for v,t in zip(c,w)]
    mx=math.fsum(t*a for t,a in zip(w,x))/sum(w);my=math.fsum(t*a for t,a in zip(w,y))/sum(w)
    slope=math.fsum(t*(a-mx)*(b-my) for t,a,b in zip(w,x,y))/math.fsum(t*(a-mx)**2 for t,a in zip(w,x))
    plateau=sum(c[1:4])/sum(o[1:4]);near=sum(c[1:3])/sum(o[1:3])
    early=(c[0]/o[0])/plateau if plateau else None
    flat=(c[3]/o[3])/near if near else None
    ratio=early/flat if early is not None and flat else (math.inf if early and flat==0 else None)
    return [c[0]/n,c[3]/n,slope,ratio]

def deviance(c,o):
    total=sum(c[:4])
    if not total:return 1000000.
    w=[o[0]*14/31,*o[1:4]];den=sum(w)
    if den==0 or any(v and not t for v,t in zip(c,w)):return math.inf
    return max(0.,132*math.fsum(v/total*math.log(v/total/(t/den)) for v,t in zip(c,w) if v))

def flat(seq,bins):
    c=collections.Counter(seq);n=sum(c.values())
    return (bins*sum(v*v for v in c.values())-n*n)/n if n else None

def midrank(v):
    result=[0.]*len(v);groups=collections.defaultdict(list)
    for i,x in enumerate(v):groups[x].append(i)
    offset=0
    for x in sorted(groups):
        ids=groups[x];r=offset+(len(ids)-1)/2
        for i in ids:result[i]=r
        offset+=len(ids)
    return result

def scalar_count(S,H):
    masks=[set(range(n)) for n in OPEN];both=[v.copy() for v in masks]
    for h in H:
        both[h['i']].update(range(h['start'],h['end']));both[h['j']].update(range(h['other_start'],h['other_end']))
    def labels(m):return (x for i,s in enumerate(S) for t,x in enumerate(s) if t not in m[i])
    def pairs(m):return ((s[t],s[t+1]) for i,s in enumerate(S) for t in range(len(s)-1) if t not in m[i] and t+1 not in m[i])
    body=[collections.Counter(s[n:]) for s,n in zip(S,OPEN)];ns=[len(s)-n for s,n in zip(S,OPEN)];N=sum(ns)
    cross=math.fsum(2*(body[i][a]-ns[i]/83)*(body[j][a]-ns[j]/83) for i in range(9) for j in range(i+1,9) for a in range(83))
    e=[sum(body[i][a] for i in range(0,9,2)) for a in range(83)];w=[sum(body[i][a] for i in range(1,9,2)) for a in range(83)]
    er,wr=midrank(e),midrank(w);em=sum(er)/83;wm=sum(wr)/83
    den=math.sqrt(math.fsum((x-em)**2 for x in er)*math.fsum((y-wm)**2 for y in wr))
    rho=math.fsum((x-em)*(y-wm) for x,y in zip(er,wr))/den if den else None
    return dict(flatness=flat(itertools.chain.from_iterable(S),83),b=flat(labels(masks),83),bc=flat(labels(both),83),T_b=flat(pairs(masks),6806),T_bc=flat(pairs(both),6806),EW_b=rho,C6=83*cross/N,doubles=sum(x==y for s in S for x,y in zip(s,s[1:])))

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

def packet_score(q,H):
    S=q['S'];assert tuple(map(len,S))==LENGTHS
    assert tuple(lcp(a,b) for a,b in itertools.combinations(S,2))==PREFIX
    assert all(type(x) is int and 0<=x<83 for s in S for x in s)
    v=scalar_count(S,H);v.update(structure_count(S,H));v.update(lag_count(S))
    v['marginals']=marginals(v['counts'],v['bin_opportunities']);v['D66']=deviance(v['counts'],v['bin_opportunities'])
    v.update(flags(v));return v

def flags(v):
    corner=v['b']>=110.904 and v['S2']<=66
    triple=corner and v['C6']>=32.5091324
    e=v['E8'];onset=triple and e is not None and e<=.227
    return dict(corner=corner,triple=triple,onset=onset,onset_134=corner and e is not None and e<=15/66,onset_exact=triple and e is not None and e<=15/66,shape_inside=v.get('S2',0)>0 and v.get('D66',math.inf)<=REGION,onset_shape=onset and v.get('D66',math.inf)<=REGION)

def physical_decode(q):
    k=q['key'];n=len(k['deck']);invactions=[]
    for pull in k['actions']:
        assert sorted(pull)==list(range(n));inverse=[0]*n
        for dest,origin in enumerate(pull):inverse[origin]=dest
        invactions.append(inverse)
    output=[];guards=0
    for s in q['S']:
        pos=[0]*n
        for site,label in enumerate(k['deck']):pos[label]=site
        decoded=[];history=[];last=None
        for c in s:
            sites=k['read'][:]
            if k.get('id')=='TS4':
                for a in history:sites=[k['fast'][a][p] for p in sites]
            assert len(set(sites))==len(sites)
            if last is not None and pos[last] in sites:
                assert k.get('id')=='TS4','unexpected active guard'
                new=next(t for t in range(n) if t not in sites)
                other=pos.index(new);pos[last],pos[other]=new,pos[last];guards+=1
            a=sites.index(pos[c]);decoded.append(a)
            pos=[invactions[a][p] for p in pos]
            history=(history+[a])[-4:];last=c
        output.append(decoded)
    assert output==q['pt'],'physical plaintext mismatch'
    return dict(characters=sum(map(len,output)),guards=guards)

# A separate lag/marginal implementation for the additional packet audits.
def independent_returns(S):
    lc=[0]*64;lo=[0]*64
    for i in range(9):
        for j in range(i):
            different=[k for k,(a,b) in enumerate(zip(S[i],S[j])) if a!=b]
            if not different or different[0]==0:continue
            d=different[0]
            for k in range(64):
                p=d+1+k
                if p<len(S[i]) and p<len(S[j]):lo[k]+=1;lc[k]+=S[i][p]==S[j][p]
    c=[sum(lc[a:b]) for a,b in EDGES];o=[sum(lo[a:b]) for a,b in EDGES];n=sum(c[:4])
    if not n or 0 in o[:4]:m=[None]*4
    else:
        x=[2.5,6.5,12.5,24.5];y=[math.log((a+.5)/b) for a,b in zip(c,o)]
        W=sum(o[:4]);X=math.fsum(o[i]*x[i] for i in range(4));Y=math.fsum(o[i]*y[i] for i in range(4))
        XX=math.fsum(o[i]*x[i]*x[i] for i in range(4));XY=math.fsum(o[i]*x[i]*y[i] for i in range(4))
        slope=(W*XY-X*Y)/(W*XX-X*X)
        if not sum(c[1:4]) or not sum(c[1:3]):r=None
        elif c[3]==0:r=math.inf if c[0] else None
        else:r=(c[0]*sum(o[1:4])*o[3]*sum(c[1:3]))/(o[0]*sum(c[1:4])*c[3]*sum(o[1:3]))
        m=[c[0]/n,c[3]/n,slope,r]
    weights=[o[0]*14/31,*o[1:4]];den=sum(weights)
    obs=[66*v/n for v in c[:4]] if n else [0]*4;exp=[66*v/den for v in weights] if den else [0]*4
    d=max(0.,2*math.fsum(a*math.log(a/b)-a+b if a else b for a,b in zip(obs,exp))) if n else 1000000.
    return dict(lag_counts=lc,opportunities=lo,marginals=m,D66=d)
