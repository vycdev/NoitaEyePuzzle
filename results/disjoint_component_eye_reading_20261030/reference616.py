from collections import Counter, defaultdict
from itertools import combinations
A={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def discover_validation(S,H):
    pairs=defaultdict(set)
    for h in H:
        i,j,x,y,n=(h[k] for k in ('i','j','start','other_start','length'))
        assert i<j and n>=24 and h['end']==x+n and h['other_end']==y+n and h['offset']==y-x
        p=S[i][x:x+n]; q=S[j][y:y+n]; assert len(p)==len(q)==n
        m=dict(zip(p,q)); rev=dict(zip(q,p)); assert all(m[v]==w and rev[w]==v for v,w in zip(p,q))
        assert sorted(map(list,m.items()))==h['arrows'] and len(m)==h['distinct'] and n-len(m)==h['strength']>=3 and sum(v==w for v,w in zip(p,q))==h['literal_equalities']<=n/4
        pairs[i,j].add(y-x)
    return max(map(len,pairs.values()),default=0),{f'{i},{j}':sorted(v) for (i,j),v in pairs.items()}
def graph(S,H):
    arcs=[]; outgoing=defaultdict(list); maps=[]; extra=[]
    for h in H:
        i,j,x,y,n=(h[k] for k in ('i','j','start','other_start','length')); m=dict(h['arrows']);maps.append(m);extra.append((i,j,x,y,n) not in A)
        for a,b,start,shift,f in ((i,j,x,y-x,m),(j,i,y,x-y,{v:k for k,v in m.items()})):
            t=(a,b,start,start+n,shift,f,len(arcs));arcs.append(t);outgoing[a].append(t)
    nc=0
    for i,j in combinations(range(len(H)),2):
        if extra[i] or extra[j]:
            f,g=maps[i],maps[j]
            nc+=sum(f[g[x]]!=g[f[x]] for x in f.keys()&g.keys() if g[x] in f and f[x] in g)
    support=conflict=0
    for e in arcs:
        for f in outgoing[e[1]]:
            if f[1]==e[0]:continue
            for g in outgoing[f[1]]:
                if g[1]!=e[0] or e[4]+f[4]+g[4]:continue
                lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
                if lo>=hi:continue
                ok=[g[5][f[5][e[5][v]]]==v for v in set(S[e[0]][lo:hi])];conflict+=ok.count(False)
                if all(ok):support=max(support,len(ok))
    found=nodes=0;unknown=False
    def walk(root,at,seen,shift,lo,hi,first,previous,depth):
        nonlocal found,nodes,unknown
        nodes+=1
        if nodes>20000000:unknown=True;return
        for e in outgoing[at]:
            if e[6]==previous^1:continue
            l=max(lo,e[2]-shift);h=min(hi,e[3]-shift)
            if l>=h:continue
            if e[1]==root:
                if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):found+=1
            elif depth+1<8 and e[1]>root and e[1] not in seen:walk(root,e[1],seen|{e[1]},shift+e[4],l,h,first,e[6],depth+1)
            if unknown or found>=70:return
    for root in range(len(S)):
        for e in outgoing[root]:
            if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
            if unknown or found>=70:break
        if unknown or found>=70:break
    return dict(passages=len(H),extras=sum(extra),noncommuting=nc,triangle_agreements=support,triangle_failures=conflict,closures=found,closure_status='UNKNOWN' if unknown else 'AT_LEAST' if found>=70 else 'EXACT')
def lag(S):
    hits=[0]*64;opp=[0]*64
    for a,b in combinations(S,2):
        n=min(len(a),len(b)); t=0
        while t<n and a[t]==b[t]:t+=1
        if t==0 or t==n:continue
        for j in range(64):
            p=t+j+1
            if p<n:opp[j]+=1;hits[j]+=a[p]==b[p]
    bins=[(0,4),(4,8),(8,16),(16,32),(32,64)];counts=[sum(hits[a:b]) for a,b in bins];den=[sum(opp[a:b]) for a,b in bins];s=sum(hits[:32]);return dict(S2=s,E8=sum(hits[:8])/s if s else None,counts=counts,opportunities=den,occupancy=[x/y if y else None for x,y in zip(counts,den)])
def decisions(g):
    floors={k:g[k]>=v for k,v in [('passages',18),('extras',13),('closures',69),('noncommuting',119),('triangle_agreements',25),('max_offsets',4)]}
    floors['closures'] &= g['closure_status']!='UNKNOWN';floors['triangle_agreements'] &= g['triangle_failures']==0
    j5=all(v for k,v in floors.items() if k!='max_offsets');j6=j5 and floors['max_offsets'];o=g['occupancy'];corner=o[0] is not None and o[1] is not None and 45<=g['S2']<=95 and o[0]<=6/144 and o[1]>=8/144
    return dict(floors=floors,J5=j5,J6=j6,C5=bool(j5 and corner),C6=bool(j6 and corner),gain=bool(j5 and not j6))
def score(q):
    if q.get('FAIL'):return {k:q[k] for k in ('id','trial','language','FAIL','null_receipt')}
    m,p=discover_validation(q['S'],q['H']);g=graph(q['S'],q['H']);g.update(lag(q['S']));g.update(max_offsets=m,pair_offsets=p);return {k:q[k] for k in ('id','trial','language','book')}|g|decisions(g)
def null_verify(q,p):
    r=q['null_receipt'];P=r['P'];assert sorted(P)==list(range(83)) and r['proposals']==2048 and len(r['attempts'])==9 and all(1<=n<=100000 for n in r['attempts'])
    for i,(a,b) in enumerate(zip(p['S'],q['S'])):
        assert Counter(a)==Counter(b) and all(x!=y for x,y in zip(b,b[1:])); opening=max(next((k for k,(x,y) in enumerate(zip(a,s)) if x!=y),min(len(a),len(s))) for j,s in enumerate(p['S']) if i!=j);assert a[:opening+1]==b[:opening+1]
    for h in p['H']:
        for i,x in ((h['i'],h['start']),(h['j'],h['other_start'])):
            assert q['S'][i][x:x+h['length']]==[P[v] for v in p['S'][i][x:x+h['length']]]
