"""Step554 floor counter, independently written from the published172 rules."""
import itertools, collections
FLOORS=dict(passages=18,extras=13,max_offsets=4,closures=69,noncommuting=119,triangle_agreements=25)
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def ae(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE
def count(S,H,cap=20000000):
    F=[dict(h['arrows']) for h in H]
    nc=0
    for a,b in itertools.combinations(range(len(H)),2):
        if ae(H[a]) and ae(H[b]):continue
        f,g=F[a],F[b]
        for x in f:
            if x in g and g[x] in f and f[x] in g:
                nc+=f[g[x]]!=g[f[x]]
    offsets=collections.defaultdict(set);edges=[];out=collections.defaultdict(list)
    for n,(h,f) in enumerate(zip(H,F)):
        i,j=h['i'],h['j'];d=h['offset'];offsets[i,j].add(d)
        for a,b,s,t,delta,m,code in ((i,j,h['start'],h['end'],d,f,2*n),(j,i,h['other_start'],h['other_end'],-d,{v:k for k,v in f.items()},2*n+1)):
            e=(a,b,s,t,delta,m,code);edges.append(e);out[a].append(e)
    tri=bad=0
    for e in edges:
        a,b,s,t,d,f,_=e
        for q in out[b]:
            if q[1]==a:continue
            for z in out[q[1]]:
                if z[1]!=a or d+q[4]+z[4]:continue
                low=max(s,q[2]-d,z[2]-d-q[4]);high=min(t,q[3]-d,z[3]-d-q[4])
                if low>=high:continue
                labels=set(S[a][low:high]);wrong=0
                for label in labels:wrong+=z[5][q[5][f[label]]]!=label
                bad+=wrong
                if wrong==0:tri=max(tri,len(labels))
    closures=nodes=0;stack=[]
    for e in edges:
        a,b,s,t,d,f,code=e
        if b>a:stack.append((a,b,frozenset((a,b)),d,s,t,code,code,1))
    while stack and closures<69 and nodes<cap:
        root,at,visited,delta,lo,hi,first,last,depth=stack.pop();nodes+=1
        for e in out[at]:
            a,b,s,t,d,f,code=e
            if code==(last^1):continue
            low=max(lo,s-delta);high=min(hi,t-delta)
            if low>=high:continue
            if b==root:
                if depth+1<=8 and delta+d==0 and first<(code^1):
                    closures+=1
                    if closures==69:break
            elif depth+1<8 and b>root and b not in visited:
                stack.append((root,b,visited|{b},delta+d,low,high,first,code,depth+1))
    capped=bool(stack) and nodes>=cap and closures<69
    z=dict(passages=len(H),extras=sum(not ae(h) for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=closures,noncommuting=nc,triangle_agreements=tri,triangle_failures=bad,closure_status='UNKNOWN' if capped else 'AT_LEAST' if closures>=69 else 'EXACT')
    z['hits']={k:z[k]>=v and not(k=='closures' and capped) and not(k=='triangle_agreements' and bad) for k,v in FLOORS.items()}
    z['joint']=all(z['hits'].values())
    return z
def returns(S):
    hits=[0]*64;opp=[0]*64
    for i,j in itertools.combinations(range(len(S)),2):
        a,b=S[i],S[j];fork=next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
        if not 0<fork<min(len(a),len(b)):continue
        for lag in range(1,65):
            at=fork+lag
            if at>=min(len(a),len(b)):break
            opp[lag-1]+=1;hits[lag-1]+=a[at]==b[at]
    n=sum(hits[:32])
    return dict(S2=n,E8=sum(hits[:8])/n if n else None,occupancy_1_4=sum(hits[:4])/sum(opp[:4]) if sum(opp[:4]) else None,occupancy_5_8=sum(hits[4:8])/sum(opp[4:8]) if sum(opp[4:8]) else None,lag_counts=hits,opportunities=opp)
def score(q):
    S=q['S'];z=count(S,q['H']);z.update(returns(S))
    z['doubles']=sum(a==b for s in S for a,b in zip(s,s[1:]))
    z['corner']=z['joint'] and 45<=z['S2']<=95
    return z
def fixtures():
    S=[list(range(25))*5 for _ in range(9)]
    def edge(i,j,d=0,f=None):
        return dict(i=i,j=j,start=0,end=25,other_start=d,other_end=25+d,offset=d,length=25,arrows=list((f or dict(enumerate(range(25)))).items()))
    blank=dict(passages=0,extras=0,max_offsets=0,closures=0,noncommuting=0,triangle_agreements=0,triangle_failures=0)
    cases=[]
    def add(name,H,**kw):
        want={**blank,**kw};got=count(S,H);assert {k:got[k] for k in want}==want,(name,want,got)
        cases.append(dict(name=name,expected=want,got=got,S=S,H=H))
    add('empty',[])
    add('single_passage',[edge(0,1)],passages=1,extras=1,max_offsets=1)
    add('triangle_support25',[edge(0,1),edge(1,2),edge(0,2)],passages=3,extras=3,max_offsets=1,closures=1,triangle_agreements=25)
    add('four_offsets',[edge(0,1,d) for d in range(4)],passages=4,extras=4,max_offsets=4)
    P=[{x:(x+1)%83 for x in range(83)},{x:-x%83 for x in range(83)},{x:(1-x)%83 for x in range(83)}]
    add('three_pairwise_noncommuting_full_maps',[edge(0,1,f=P[0]),edge(2,3,f=P[1]),edge(4,5,f=P[2])],passages=3,extras=3,max_offsets=1,noncommuting=249)
    add('closure_saturation69',[edge(i,j) for i,j in itertools.combinations(range(9),2)],passages=36,extras=36,max_offsets=1,closures=69,triangle_agreements=25)
    return cases
