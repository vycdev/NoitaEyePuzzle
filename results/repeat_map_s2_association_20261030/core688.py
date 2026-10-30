"""Independent passage graph, raw lag and frozen card reducers for step 688."""
from collections import defaultdict, deque
from itertools import combinations
import math

LENGTHS=(98,102,117,101,136,123,118,119,113)
OFFSETS=tuple(sum(LENGTHS[:i]) for i in range(9))
EXCLUDED={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}

def edges(passages):
    for h in passages:
        i,j=h['i'],h['j']; a,b=h['start'],h['other_start']; n=h['length']
        assert 0<=i<j<9 and h['end']==a+n and h['other_end']==b+n
        assert 0<=a<a+n<=LENGTHS[i] and 0<=b<b+n<=LENGTHS[j]
        for k in range(n): yield (OFFSETS[i]+a+k, OFFSETS[j]+b+k)

def union_graph(es):
    parent={}; sizes={}
    def root(x):
        if x not in parent:parent[x]=x;sizes[x]=1
        while parent[x]!=x:
            parent[x]=parent[parent[x]];x=parent[x]
        return x
    for x,y in es:
        a,b=root(x),root(y)
        if a!=b:
            if sizes[a]<sizes[b]:a,b=b,a
            parent[b]=a;sizes[a]+=sizes[b]
    return sum(1 for x in parent if parent[x]==x and sizes[x]>1)

def breadth_graph(es):
    adj=defaultdict(set)
    for x,y in es: adj[x].add(y);adj[y].add(x)
    seen=set();n=0
    for x in adj:
        if x in seen:continue
        todo=deque([x]);seen.add(x);size=0
        while todo:
            a=todo.popleft();size+=1
            for b in adj[a]:
                if b not in seen:seen.add(b);todo.append(b)
        n+=size>1
    return n

def lag_pairwise(seqs):
    hit=[0]*64; opp=[0]*64
    for a,b in combinations(seqs,2):
        d=0
        while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
        if d==0 or d==min(len(a),len(b)):continue
        for lag in range(1,65):
            if d+lag<min(len(a),len(b)):
                opp[lag-1]+=1;hit[lag-1]+=a[d+lag]==b[d+lag]
    return hit,opp

def lag_by_offset(seqs):
    pairs=[]
    for i in range(len(seqs)):
        for j in range(i+1,len(seqs)):
            a,b=seqs[i],seqs[j];lim=min(len(a),len(b))
            mismatch=next((k for k in range(lim) if a[k]!=b[k]),lim)
            if 0<mismatch<lim:pairs.append((a,b,mismatch,lim))
    return ([sum(a[d+k]==b[d+k] for a,b,d,n in pairs if d+k<n) for k in range(1,65)],
            [sum(d+k<n for a,b,d,n in pairs) for k in range(1,65)])

def structural_floors(seqs, passages, node_cap=20000000):
    # The card's five declared statistics, reconstructed from passage mappings.
    mappings=[dict(h['arrows']) for h in passages]
    excluded=[(h['i'],h['j'],h['start'],h['other_start'],h['length']) in EXCLUDED for h in passages]
    nc=0
    for i in range(len(passages)):
        f=mappings[i]
        for j in range(i):
            if excluded[i] and excluded[j]:continue
            g=mappings[j]
            for symbol in set(f).intersection(g):
                if g[symbol] in f and f[symbol] in g:
                    nc+=f[g[symbol]]!=g[f[symbol]]
    links=defaultdict(list)
    for index,h in enumerate(passages):
        f=mappings[index]
        links[h['i']].append((h['j'],h['start'],h['end'],h['offset'],f,2*index))
        links[h['j']].append((h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*index+1))
    best=bad=0
    for a,first in links.items():
        for b,s,e,d,f,_ in first:
            for c,s2,e2,d2,g,_ in links[b]:
                if c==a:continue
                for dest,s3,e3,d3,h,_ in links[c]:
                    if dest!=a or d+d2+d3:continue
                    lo=max(s,s2-d,s3-d-d2);hi=min(e,e2-d,e3-d-d2)
                    if lo>=hi:continue
                    symbols=set(seqs[a][lo:hi]);fails=sum(h[g[f[x]]]!=x for x in symbols)
                    bad+=fails
                    if not fails:best=max(best,len(symbols))
    count=nodes=0; capped=False
    def search(root,current,visited,shift,lo,hi,first,last,depth):
        nonlocal count,nodes,capped
        nodes+=1
        if nodes>node_cap:capped=True;return
        for dest,s,e,d,_,code in links[current]:
            if code==last^1:continue
            lower=max(lo,s-shift);upper=min(hi,e-shift)
            if lower>=upper:continue
            if dest==root:
                if depth+1<=8 and shift+d==0 and first<(code^1):count+=1
            elif depth+1<8 and dest>root and dest not in visited:
                search(root,dest,visited|{dest},shift+d,lower,upper,first,code,depth+1)
            if capped or count>=69:return
    for root in range(9):
        for dest,s,e,d,_,code in links[root]:
            if dest>root:search(root,dest,{root,dest},d,s,e,code,code,1)
            if capped or count>=69:break
        if capped or count>=69:break
    return {'passages':len(passages),'extras':len(passages)-sum(excluded),
            'closures':count,'closure_status':'UNKNOWN' if capped else 'AT_LEAST' if count>=69 else 'EXACT',
            'noncommuting':nc,'triangle_agreements':best,'triangle_failures':bad}

def gates(floors,hit,opp):
    valid=(floors['closures']>=69 and floors['closure_status']!='UNKNOWN' and
           floors['passages']>=18 and floors['extras']>=13 and floors['noncommuting']>=119 and
           floors['triangle_agreements']>=25 and floors['triangle_failures']==0)
    s=sum(hit[:32]);band=45<=s<=95
    early=sum(hit[:4])*144<=6*sum(opp[:4]) if sum(opp[:4]) else False
    nextbin=sum(hit[4:8])*144>=8*sum(opp[4:8]) if sum(opp[4:8]) else False
    return {'G':valid,'band':band,'early':early,'next':nextbin,'C':valid and band and early and nextbin,'S2':s}

def rank(v):
    indices=sorted(range(len(v)),key=v.__getitem__);r=[0.]*len(v);i=0
    while i<len(v):
        j=i+1
        while j<len(v) and v[indices[j]]==v[indices[i]]:j+=1
        for k in indices[i:j]:r[k]=(i+j-1)/2
        i=j
    return r

def rho(x,y):
    if len(x)<2:return None
    a,b=rank(x),rank(y);ma=sum(a)/len(a);mb=sum(b)/len(b)
    den=math.sqrt(sum((v-ma)**2 for v in a)*sum((v-mb)**2 for v in b))
    return sum((u-ma)*(v-mb) for u,v in zip(a,b))/den if den else None
