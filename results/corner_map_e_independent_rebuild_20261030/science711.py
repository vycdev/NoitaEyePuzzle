#!/Users/vycdev/eyeloop/venv/bin/python
"""Independent finite graph, map, lag and physical instruments for step 711."""
from collections import Counter, defaultdict
from itertools import combinations
from instruments711 import graph, passage_edges, lag

AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
FLOORS={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
OPEN=(24,24,24,5,9,5,20,20,20)

def special(p):return (p['i'],p['j'],p['start'],p['other_start'],p['length']) in AE

def mapcounts(S,H):
    maps=[dict(p['arrows']) for p in H]; nc=0
    for i,j in combinations(range(len(H)),2):
        if special(H[i]) and special(H[j]):continue
        f,g=maps[i],maps[j]
        for x in f.keys() & g.keys():
            if g[x] in f and f[x] in g and f[g[x]]!=g[f[x]]:nc+=1
    # A directed edge stores its domain interval, translation, map, and inverse identity.
    edges=[]; outgoing=defaultdict(list); offsets=defaultdict(set)
    for index,p in enumerate(H):
        a,b=p['i'],p['j']; delta=p['offset']; f=maps[index]
        offsets[a,b].add(delta)
        for start,end,u,v,d,m in [(p['start'],p['end'],a,b,delta,f),(p['other_start'],p['other_end'],b,a,-delta,{y:x for x,y in f.items()})]:
            code=len(edges); edge=(u,v,start,end,d,m,code);edges.append(edge);outgoing[u].append(edge)
    triangles=conflicts=0
    for e in edges:
        for z in outgoing[e[1]]:
            if z[1]==e[0]:continue
            for q in outgoing[z[1]]:
                if q[1]!=e[0] or e[4]+z[4]+q[4]!=0:continue
                lo=max(e[2],z[2]-e[4],q[2]-e[4]-z[4]); hi=min(e[3],z[3]-e[4],q[3]-e[4]-z[4])
                if hi<=lo:continue
                labels=set(S[e[0]][lo:hi]); failures=sum(q[5][z[5][e[5][x]]]!=x for x in labels)
                conflicts+=failures
                if not failures:triangles=max(triangles,len(labels))
    # Enumerate simple vertex circuits rooted at their smallest vertex, choosing each orientation once.
    count=0
    for root in range(len(S)):
        stack=[]
        for e in outgoing[root]:
            if e[1]>root:stack.append((e[1],frozenset((root,e[1])),e[4],e[2],e[3],e[6],e[6],1))
        while stack and count<69:
            at,seen,shift,lo,hi,first,last,depth=stack.pop()
            for e in outgoing[at]:
                if e[6]==(last^1):continue
                a=max(lo,e[2]-shift); b=min(hi,e[3]-shift)
                if a>=b:continue
                if e[1]==root:
                    if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):count+=1
                    if count>=69:break
                elif depth+1<8 and e[1]>root and e[1] not in seen:
                    stack.append((e[1],seen|{e[1]},shift+e[4],a,b,first,e[6],depth+1))
        if count>=69:break
    return {'passages':len(H),'extras':sum(not special(p) for p in H),'max_offsets':max(map(len,offsets.values()),default=0),'closures':count,'closure_status':'AT_LEAST' if count>=69 else 'EXACT','noncommuting':nc,'triangle_agreements':triangles,'triangle_failures':conflicts}

def predicates(values,hits,opp,r,j,m):
    floor={k:values[k]>=threshold and (k!='triangle_agreements' or values['triangle_failures']==0) for k,threshold in FLOORS.items()}
    s2=sum(hits[:32]); early=sum(hits[:4]); mid=sum(hits[4:8]); eo=sum(opp[:4]); mo=sum(opp[4:8])
    corner=all(floor.values()) and 45<=s2<=95 and eo>0 and mo>0 and early*144<=6*eo and mid*144>=8*mo
    q=r>=363 and j>=111 and m>=252
    return floor,corner,q,corner and q

def lag_extra(S):
    first=[0]*64; risk=[0]*64
    for a,b in combinations(S,2):
        n=min(len(a),len(b)); f=0
        while f<n and a[f]==b[f]:f+=1
        if not 0<f<n:continue
        alive=True
        for d in range(1,65):
            if f+d>=n:break
            if alive:risk[d-1]+=1
            if alive and a[f+d]==b[f+d]:first[d-1]+=1;alive=False
    return first,risk

def score(S,H):
    vals=mapcounts(S,H); hits,opp,s2,e8=lag(S)
    r,j,m,groups=graph(passage_edges(H)); floor,corner,q,event=predicates(vals,hits,opp,r,j,m)
    hist=Counter(x for seq,n in zip(S,OPEN) for x in seq[n:]); count=sum(hist.values()); b=83*sum(v*v for v in hist.values())/count-count if count else None
    first,risk=lag_extra(S)
    return {**vals,'first_counts':first,'risk_counts':risk,'hits':floor,'joint':all(floor.values()),'b':b,'lag_counts':hits,'opportunities':opp,'S2':s2,'E8':e8,'R':r,'J':j,'M':m,'group_corner':corner,'Q':q,'E':event,'component_histogram':dict(Counter([1]*(sum(map(len,S))-r)+[len(g) for g in groups])),'components':sorted([sorted([list(v) for v in group]) for group in groups])}

def physical(key,seq,decode=False):
    deck=key['deck'][:]; d=key['d']; queue=[-1]*d; history=[]; last=-1; out=[]; A=len(key['read']);kind=key['kind']
    for value in seq:
        shift=0 if kind=='K0' else sum(history) if kind=='LF4' else sum(x+1 for x in queue if x>=0)
        if kind=='RAIL':sites=[2*((a+shift)%(len(deck)//2)) for a in range(A)]
        elif kind=='LF4':sites=[key['read'][(shift-a)%A] for a in range(A)]
        else:sites=[key['read'][(a+shift)%A] for a in range(A)]
        faces=[deck[s] for s in sites]
        if key['guard'] and last in faces:faces[faces.index(last)]=deck[key['spare']]
        a=faces.index(value) if decode else value
        c=faces[a];out.append(a if decode else c)
        old=a if d==0 else queue[0]; action=key['S'] if old<0 else key['actions'][old]
        # Update through inverse physical card locations, rather than an array gather.
        new=[None]*len(deck); inverse=[0]*len(deck)
        for newpos,oldpos in enumerate(action):inverse[oldpos]=newpos
        locations={card:pos for pos,card in enumerate(deck)}
        for card,pos in locations.items():new[inverse[pos]]=card
        deck=new
        if d:queue=queue[1:]+[a]
        history=(history+[a])[-3:] if kind=='LF4' else []
        last=c
    return out
