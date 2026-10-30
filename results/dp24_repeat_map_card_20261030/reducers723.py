"""Own position graph, floor, raw-lag and EXACT16 H reducers.

No producer measurement imports. Discovery fields are verified against slices.
The second implementation is audit723.py.
"""
from common723 import *
from collections import Counter,defaultdict
from itertools import combinations
ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def graph(S,H,fault=None):
    starts=[];n=0
    for s in S:starts.append(n);n+=len(s)
    parent=list(range(n));size=[1]*n
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def join(x,y):
        a,b=find(x),find(y)
        if a!=b:
            if size[a]<size[b]:a,b=b,a
            parent[b]=a;size[a]+=size[b]
    for h in H:
        i,j,a,b,l=(h[k] for k in ('i','j','start','other_start','length'))
        if i==j:continue
        for t in range(l):join(starts[i]+a+t,starts[j]+b+t)
    if fault=='labels':
        seen={}
        for i,s in enumerate(S):
            for t,v in enumerate(s):
                if v in seen:join(starts[i]+t,seen[v])
                else:seen[v]=starts[i]+t
    if fault=='openings':
        for i,j in combinations(range(len(S)),2):
            t=0
            while t<min(len(S[i]),len(S[j])) and S[i][t]==S[j][t]:join(starts[i]+t,starts[j]+t);t+=1
    groups=defaultdict(list)
    for t in range(n):groups[find(t)].append(t)
    sizes={r:len(v) for r,v in groups.items()};parts=sorted(v for v in groups.values() if len(v)>1)
    counts=[len(x) for x in parts];R=sum(counts);J=len(counts)
    if fault=='singletons':J=len(sizes)
    if fault=='pairs':J=sum(x*(x-1)//2 for x in counts)
    if fault=='rank':R=sum(x-1 for x in counts)
    return dict(R=R,J=J,M=R-J,partition=parts)
def raw(S):
    hits=[0]*64;opp=[0]*64;first=[0]*64;risk=[0]*64;onsets=[]
    for i,j in combinations(range(len(S)),2):
        a,b=S[i],S[j];n=min(len(a),len(b));d=next((t for t in range(n) if a[t]!=b[t]),n)
        if not 0<d<n:continue
        alive=True;onset=None
        for lag in range(1,65):
            t=d+lag
            if t>=n:break
            k=lag-1;h=a[t]==b[t];hits[k]+=h;opp[k]+=1
            if alive:
                risk[k]+=1
                if h:first[k]+=1;alive=False
            if h and onset is None and lag<=32:onset=lag
        if onset is not None:onsets.append(onset)
    breaks=(0,4,8,16,32,64);bins=[sum(hits[a:b]) for a,b in zip(breaks,breaks[1:])];op=[sum(opp[a:b]) for a,b in zip(breaks,breaks[1:])]
    return dict(raw_hits=hits,raw_opportunities=opp,first_counts=first,risk_counts=risk,counts=bins,opportunities=op,S2=sum(hits[:32]),E8=ratio(sum(hits[:8]),sum(hits[:32])),P8=ratio(sum(x<=8 for x in onsets),len(onsets)))
def floors(S,H,cap=20000000):
    links=[];bybody=defaultdict(list);maps=[];extra=[];offsets=defaultdict(set)
    for h in H:
        i,j,a,b,L=(h[k] for k in ('i','j','start','other_start','length'));assert i<j and L>=24
        x,y=S[i][a:a+L],S[j][b:b+L];f=dict(zip(x,y));inv=dict(zip(y,x));assert len(f)==len(inv)
        assert all(f[u]==v for u,v in zip(x,y)) and h['arrows']==[list(z) for z in sorted(f.items())]
        assert h['end']==a+L and h['other_end']==b+L and h['offset']==b-a
        assert h['distinct']==len(f) and h['strength']==L-len(f)>=3 and h['literal_equalities']==sum(u==v for u,v in zip(x,y))<=L/4
        maps.append(f);extra.append((i,j,a,b,L) not in ANCHORS);offsets[i,j].add(b-a)
        for u,v,start,delta,m in ((i,j,a,b-a,f),(j,i,b,a-b,inv)):
            e=(u,v,start,start+L,delta,m,len(links));links.append(e);bybody[u].append(e)
    nc=0
    for a,b in combinations(range(len(H)),2):
        if not(extra[a] or extra[b]):continue
        f,g=maps[a],maps[b]
        nc+=sum(f[g[x]]!=g[f[x]] for x in f.keys()&g.keys() if g[x] in f and f[x] in g)
    support=conflicts=0
    for e in links:
        for f in bybody[e[1]]:
            if f[1]==e[0]:continue
            for g in bybody[f[1]]:
                if g[1]!=e[0] or e[4]+f[4]+g[4]:continue
                lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
                if lo>=hi:continue
                checks=[g[5][f[5][e[5][v]]]==v for v in set(S[e[0]][lo:hi])];conflicts+=checks.count(False)
                if all(checks):support=max(support,len(checks))
    closed=nodes=0;unknown=False
    def visit(root,at,seen,delta,lo,hi,first,last,depth):
        nonlocal closed,nodes,unknown
        nodes+=1
        if nodes>cap:unknown=True;return
        for e in bybody[at]:
            if e[6]==(last^1):continue
            left=max(lo,e[2]-delta);right=min(hi,e[3]-delta)
            if left>=right:continue
            if e[1]==root:
                if depth+1<=8 and delta+e[4]==0 and first<(e[6]^1):closed+=1
            elif depth+1<8 and e[1]>root and e[1] not in seen:visit(root,e[1],seen|{e[1]},delta+e[4],left,right,first,e[6],depth+1)
            if unknown or closed>=70:return
    for root in range(len(S)):
        for e in bybody[root]:
            if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
            if unknown or closed>=70:break
        if unknown or closed>=70:break
    return dict(passages=len(H),extras=sum(extra),noncommuting=nc,triangle_agreements=support,triangle_failures=conflicts,closures=closed,closure_status='UNKNOWN' if unknown else 'AT_LEAST' if closed>=70 else 'EXACT',max_offsets=max(map(len,offsets.values()),default=0))
def select(v,fault=None):
    j=v['passages']>=18 and v['extras']>=13 and v['closures']>=69 and (v['closure_status']!='UNKNOWN' or fault=='unknown') and v['noncommuting']>=119 and v['triangle_agreements']>=25 and (v['triangle_failures']==0 or fault=='conflict')
    c=j and v['doubles']==0 and 45<=v['S2']<=95 and v['opportunities'][0]>0 and v['opportunities'][1]>0 and 144*v['counts'][0]<=6*v['opportunities'][0] and 144*v['counts'][1]>=8*v['opportunities'][1]
    if fault=='offset':c=c and v['max_offsets']>=4
    q=all(v[f]>=t for f,t in [('R',363),('J',111),('M',252)])
    if fault=='q_or':q=any(v[f]>=t for f,t in [('R',363),('J',111),('M',252)])
    return dict(J5=bool(j),C5=bool(c),Q=q,E=q and bool(c),E_late=q and bool(c) and v['E8'] is not None and num(v['E8'])<=.227)
def flat(v,K):
    n=len(v);return (K*sum(x*x for x in Counter(v).values())-n*n)/n if n else None
def ranks(v):
    return [sum(y<x for y in v)+(sum(y==x for y in v)+1)/2 for x in v]
def heldout(S,H,r):
    b=[set(range(n)) for n in OPEN[:len(S)]];bc=[v.copy() for v in b]
    for h in H:
        for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):bc[i].update(range(start,start+h['length']))
    z={};body=[]
    for name,mask in [('flatness',[set() for _ in S]),('b',b),('bc',bc)]:
        hist=[[0]*83 for _ in S];v=[]
        for i,s in enumerate(S):
            for t,x in enumerate(s):
                if t not in mask[i]:hist[i][x]+=1;v.append(x)
        z[name]=flat(v,83);ev=[sum(v[a] for i,v in enumerate(hist) if i%2==0) for a in range(83)];wv=[sum(v[a] for i,v in enumerate(hist) if i%2==1) for a in range(83)]
        x,y=ranks(ev),ranks(wv);mx=sum(x)/83;my=sum(y)/83;den=math.sqrt(sum((v-mx)**2 for v in x)*sum((v-my)**2 for v in y))
        z[{'flatness':'EW_raw','b':'EW_b','bc':'EW_bc'}[name]]=sum((a-mx)*(c-my) for a,c in zip(x,y))/den if den else None
        if name=='b':body=hist
    for name,mask in [('T_b',b),('T_bc',bc)]:z[name]=flat([(s[t],s[t+1]) for i,s in enumerate(S) for t in range(len(s)-1) if t not in mask[i] and t+1 not in mask[i]],6806)
    ns=list(map(sum,body));N=sum(ns);cross=sum(2*(body[i][a]-ns[i]/83)*(body[j][a]-ns[j]/83) for i,j in combinations(range(len(S)),2) for a in range(83));z['C6']=83*cross/N if N else None
    c,o=r['counts'],r['opportunities'];N=r['S2'];z['F_early']=ratio(c[0],N);z['F_late']=ratio(c[3],N)
    slope=None
    if N and all(o[:4]):
        xs=(2.5,6.5,12.5,24.5);ys=[math.log((a+.5)/b) for a,b in zip(c[:4],o[:4])];w=sum(o[:4]);mx=sum(a*b for a,b in zip(xs,o))/w;my=sum(a*b for a,b in zip(ys,o))/w
        slope=sum(o[k]*(xs[k]-mx)*(ys[k]-my) for k in range(4))/sum(o[k]*(xs[k]-mx)**2 for k in range(4))
    first,risk=r['first_counts'],r['risk_counts'];early=sum(first[:4])/sum(risk[:4]) if sum(risk[:4]) else 0;late=sum(first[4:8])/sum(risk[4:8]) if sum(risk[4:8]) else 0
    z.update(slope=slope,E8=r['E8'],P8=r['P8'],first_event_H=ratio(late,early),rise=ratio(c[1]/o[1] if o[1] else 0,c[0]/o[0] if o[0] else 0));return z
def score(p):
    meta={k:p[k] for k in ('block','trial','id','language','replica','source_book_index','null','source_trial','stage')}
    if p.get('FAIL'):return dict(meta,FAIL=True,reason=p['reason'])
    S,H=p['S'],p['H'];r=raw(S);g=graph(S,H);g.pop('partition');r.update(g);r.update(floors(S,H));r['doubles']=sum(a==b for s in S for a,b in zip(s,s[1:]));r.update(heldout(S,H,r));r.update(select(r));r.update(meta);r['book']=p['book'];return r
