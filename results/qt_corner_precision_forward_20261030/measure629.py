from itertools import combinations
from collections import defaultdict
BINS=((0,4),(4,8),(8,16),(16,32),(32,64))
KNOWN={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def returns(bodies):
    hits=[0]*64; opp=[0]*64; first=[0]*64; risk=[0]*64
    for a,b in combinations(bodies,2):
        end=min(len(a),len(b)); d=0
        while d<end and a[d]==b[d]:d+=1
        if d==0 or d==end:continue
        found=False
        for k in range(1,min(65,end-d)):
            i=k-1;opp[i]+=1
            if not found:risk[i]+=1
            if a[d+k]==b[d+k]:
                hits[i]+=1
                if not found:first[i]+=1;found=True
    n=sum(hits[:32]);return {'lag_counts':hits,'opportunities':opp,'first_counts':first,'risk_counts':risk,'S2':n,'E8':sum(hits[:8])/n if n else None}
def graph(bodies,spans):
    arrows=[dict(h['arrows']) for h in spans]; nc=0
    def known(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in KNOWN
    for i,j in combinations(range(len(spans)),2):
        if known(spans[i]) and known(spans[j]):continue
        f,g=arrows[i],arrows[j]
        nc+=sum(f[g[x]]!=g[f[x]] for x in f.keys()&g.keys() if g[x] in f and f[x] in g)
    adjacency=defaultdict(list);offsets=defaultdict(set);edges=[]
    for i,h in enumerate(spans):
        a,b=h['i'],h['j'];off=h['offset'];f=arrows[i];offsets[a,b].add(off)
        e=(a,b,h['start'],h['end'],off,f,2*i);r=(b,a,h['other_start'],h['other_end'],-off,{v:k for k,v in f.items()},2*i+1)
        edges.extend((e,r));adjacency[a].append(e);adjacency[b].append(r)
    best=bad=0
    for e in edges:
        for f in adjacency[e[1]]:
            if f[1]==e[0]:continue
            for g in adjacency[f[1]]:
                if g[1]!=e[0] or e[4]+f[4]+g[4]!=0:continue
                lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
                if lo>=hi:continue
                vals=[g[5][f[5][e[5][x]]]==x for x in set(bodies[e[0]][lo:hi])];bad+=vals.count(False)
                if all(vals):best=max(best,len(vals))
    count=0
    def visit(root,at,seen,offset,lo,hi,first,last,depth):
        nonlocal count
        for e in adjacency[at]:
            if e[6]==(last^1):continue
            a,b,s,t,delta,_,code=e; left=max(lo,s-offset);right=min(hi,t-offset)
            if left>=right:continue
            if b==root:
                if depth+1<=8 and offset+delta==0 and first<(code^1):count+=1
            elif depth+1<8 and b>root and b not in seen:visit(root,b,seen|{b},offset+delta,left,right,first,code,depth+1)
            if count>=69:return
    for root in range(9):
        for e in adjacency[root]:
            if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
            if count>=69:break
        if count>=69:break
    return {'passages':len(spans),'extras':sum(not known(h) for h in spans),'max_offsets':max(map(len,offsets.values()),default=0),'closures':count,'noncommuting':nc,'triangle_agreements':best,'triangle_failures':bad}
def predicates(r,doubles):
    tests={'passages':r['passages']>=18,'extras':r['extras']>=13,'closures':r['closures'] is not None and r['closures']>=69,'noncommuting':r['noncommuting']>=119,'triangle_agreements':r['triangle_agreements']>=25 and r['triangle_failures']==0}
    joint=all(tests.values());h=r['lag_counts'];o=r['opportunities'];a=sum(o[:4]);b=sum(o[4:8]);corner=joint and 45<=r['S2']<=95 and a>0 and b>0 and sum(h[:4])*144<=6*a and sum(h[4:8])*144>=8*b and doubles==0
    return tests,joint,corner
def score(q):
    bodies=q['S'];r=returns(bodies);r.update(graph(bodies,q['H']));d=sum(a==b for body in bodies for a,b in zip(body,body[1:]));r['doubles']=d;r['hits'],r['J'],r['C']=predicates(r,d)
    for k in ('id','trial','language','book'):r[k]=q[k]
    return r
