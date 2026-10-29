"""Independent saved-packet mechanics and 172 structure audit, stdlib only."""
from collections import defaultdict
from itertools import combinations

EXCLUSIONS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
FLOORS={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}

def lcp(a,b):
    for i,(x,y) in enumerate(zip(a,b)):
        if x!=y:return i
    return min(len(a),len(b))

def detect(S):
    # Enumerate each maximal bijection window directly, without the producer's
    # two-pointer data structure. An interval is maximal when the left endpoint
    # cannot be extended and its right endpoint cannot be extended.
    cuts=[max([lcp(s,t) for t in S[:i]] or [0]) for i,s in enumerate(S)]
    H=[]
    for i,j in combinations(range(len(S)),2):
        a,b=S[i],S[j]
        for delta in range(1-len(a),len(b)):
            first=max(cuts[i],cuts[j]-delta,0,-delta);last=min(len(a),len(b)-delta)
            if last-first<24:continue
            previous=-1
            for left in range(first,last-23):
                f={};g={}; equal=0;right=left
                while right<last:
                    x,y=a[right],b[right+delta]
                    if (x in f and f[x]!=y) or (y in g and g[y]!=x):break
                    f[x]=y;g[y]=x;equal+=x==y;right+=1
                if right!=previous:
                    length=right-left;kinds=len(f)
                    if length>=24 and equal*4<=length and length-kinds>=3:
                        H.append(dict(i=i,j=j,start=left,end=right,other_start=left+delta,other_end=right+delta,offset=delta,length=length,strength=length-kinds,distinct=kinds,literal_equalities=equal,arrows=[[x,f[x]] for x in sorted(f)]))
                    previous=right
    return H

def audit_structure(S,H,limit=20000000):
    special=[(h['i'],h['j'],h['start'],h['other_start'],h['length']) in EXCLUSIONS for h in H]
    maps=[dict(h['arrows']) for h in H]
    noncommuting=0
    for i,j in combinations(range(len(H)),2):
        if special[i] and special[j]:continue
        f,g=maps[i],maps[j]
        for x in f.keys() & g.keys():
            if g[x] in f and f[x] in g and f[g[x]]!=g[f[x]]:noncommuting+=1
    edges=defaultdict(list);offsets=defaultdict(set)
    for n,h in enumerate(H):
        i,j=h['i'],h['j'];f=maps[n];d=h['offset'];offsets[i,j].add(d)
        edges[i].append((j,h['start'],h['end'],d,f,2*n))
        edges[j].append((i,h['other_start'],h['other_end'],-d,{v:k for k,v in f.items()},2*n+1))
    agree=fail=0
    for a in range(len(S)):
        for b,l1,u1,d1,f,e in edges[a]:
            for c,l2,u2,d2,g,_ in edges[b]:
                if c==a:continue
                for z,l3,u3,d3,h,_ in edges[c]:
                    if z!=a or d1+d2+d3:continue
                    lo=max(l1,l2-d1,l3-d1-d2);hi=min(u1,u2-d1,u3-d1-d2)
                    if lo>=hi:continue
                    ok=bad=0
                    for x in set(S[a][lo:hi]):
                        if h[g[f[x]]]==x:ok+=1
                        else:bad+=1
                    fail+=bad
                    if not bad:agree=max(agree,ok)
    count=nodes=0;capped=False
    def walk(root,at,seen,offset,lo,hi,first,previous,depth):
        nonlocal count,nodes,capped
        nodes+=1
        if nodes>limit:capped=True;return
        for nxt,l,u,d,_,edge in edges[at]:
            if edge==(previous^1):continue
            x=max(lo,l-offset);y=min(hi,u-offset)
            if x>=y:continue
            if nxt==root:
                if depth+1<=8 and offset+d==0 and first<(edge^1):count+=1
            elif depth+1<8 and nxt>root and nxt not in seen:
                walk(root,nxt,seen|{nxt},offset+d,x,y,first,edge,depth+1)
            if capped or count>=69:return
    for root in range(len(S)):
        for dest,l,u,d,_,edge in edges[root]:
            if dest>root:walk(root,dest,{root,dest},d,l,u,edge,edge,1)
            if capped or count>=69:break
        if capped or count>=69:break
    result={'passages':len(H),'extras':sum(not x for x in special),'max_offsets':max(map(len,offsets.values()),default=0),'closures':count,'closure_status':'UNKNOWN' if capped else 'AT_LEAST' if count>=69 else 'EXACT','noncommuting':noncommuting,'triangle_agreements':agree,'triangle_failures':fail}
    result['hits']={k:result[k]>=floor and not(k=='closures' and capped) and not(k=='triangle_agreements' and fail) for k,floor in FLOORS.items()}
    return result

def codec(q):
    key=q['key']; deck=key['deck'];reads=key['read'];actions=key['actions'];N=len(deck)
    assert sorted(deck)==list(range(N)) and len(reads)==len(set(reads))
    assert all(sorted(a)==list(range(N)) for a in actions)
    for ciphertext,plain in zip(q['S'],q['pt']):
        state=deck[:]; decoded=[];encrypted=[]
        for c in ciphertext:
            site=state.index(c);a=reads.index(site);decoded.append(a)
            state=[state[t] for t in actions[a]]
        assert decoded==plain
        state=deck[:]
        for a in plain:
            encrypted.append(state[reads[a]]);state=[state[t] for t in actions[a]]
        assert encrypted==ciphertext
    return sum(map(len,q['S']))
