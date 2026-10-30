"""Independent passage graph and post-fork lag evaluation."""
from collections import defaultdict
from itertools import combinations
BASE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def evaluate(S,H,limit=20000000):
    edges=[];byfrom=defaultdict(list);maps=[];base=[]
    for k,h in enumerate(H):
        f=dict(h['arrows']);maps.append(f)
        base.append((h['i'],h['j'],h['start'],h['other_start'],h['length']) in BASE)
        for i,j,l,r,d,m,c in [(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*k),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:x for x,v in f.items()},2*k+1)]:
            e=(i,j,l,r,d,m,c);edges.append(e);byfrom[i].append(e)
    noncommute=0
    for i,j in combinations(range(len(H)),2):
        if base[i] and base[j]:continue
        f,g=maps[i],maps[j]
        noncommute+=sum(f.get(g[x]) is not None and g.get(f[x]) is not None and f[g[x]]!=g[f[x]] for x in f.keys() & g.keys())
    best=bad=0
    for a,b,lo,hi,d,f,_ in edges:
        for _,c,l2,r2,d2,g,_ in byfrom[b]:
            if c==a:continue
            for _,end,l3,r3,d3,h,_ in byfrom[c]:
                if end!=a or d+d2+d3:continue
                left=max(lo,l2-d,l3-d-d2);right=min(hi,r2-d,r3-d-d2)
                if left>=right:continue
                vals=[h[g[f[x]]] == x for x in set(S[a][left:right])]
                bad+=vals.count(False)
                if all(vals):best=max(best,len(vals))
    count=nodes=0;unknown=False
    def walk(root,at,seen,shift,lo,hi,first,last,depth):
        nonlocal count,nodes,unknown
        nodes+=1
        if nodes>limit:unknown=True;return
        for _,b,l,r,d,f,code in byfrom[at]:
            if code==last^1:continue
            L=max(lo,l-shift);R=min(hi,r-shift)
            if L>=R:continue
            if b==root:
                if depth+1<=8 and shift+d==0 and first<(code^1):count+=1
            elif depth+1<8 and b>root and b not in seen:
                walk(root,b,seen|{b},shift+d,L,R,first,code,depth+1)
            if unknown or count>=69:return
    for root in range(len(S)):
        for _,b,l,r,d,f,c in byfrom[root]:
            if b>root:walk(root,b,{root,b},d,l,r,c,c,1)
            if unknown or count>=69:break
        if unknown or count>=69:break
    hits={'passages':len(H)>=18,'extras':len(H)-sum(base)>=13,'closures':count>=69 and not unknown,'noncommuting':noncommute>=119,'triangle_agreements':best>=25 and bad==0}
    return {'passages':len(H),'extras':len(H)-sum(base),'noncommuting':noncommute,'triangle_agreements':best,'triangle_failures':bad,'closures':count,'closure_status':'UNKNOWN' if unknown else 'AT_LEAST' if count>=69 else 'EXACT','hits':hits,'joint':all(hits.values())}

def lags(S):
    h=[0]*64;o=[0]*64
    for i,j in combinations(range(len(S)),2):
        a,b=S[i],S[j];n=min(len(a),len(b));d=0
        while d<n and a[d]==b[d]:d+=1
        if not 0<d<n:continue
        for k in range(1,min(65,n-d)):
            o[k-1]+=1;h[k-1]+=a[d+k]==b[d+k]
    return h,o

def corner(f,h,o):
    s=sum(h[:32]);o1=sum(o[:4]);o2=sum(o[4:8])
    return bool(f['joint'] and 45<=s<=95 and o1 and o2 and sum(h[:4])*144<=6*o1 and sum(h[4:8])*144>=8*o2)
