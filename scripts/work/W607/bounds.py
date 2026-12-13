"""Anonymous necessary conditions only. No chart construction on E."""
from itertools import combinations
from collections import Counter, defaultdict, deque
import json,time
from trial import src,rng,OUT

ALL=range(83)
def bitset(s):
    v=0
    for i in s: v|=1<<i
    return v

def bits(v):
    while v:
        b=v&-v
        yield b.bit_length()-1
        v-=b

def edges(Y):
    return [(x,y) for row in Y for x,y in zip(row,row[1:])]

def incidence(Y):
    out=[0]*83
    back=[0]*83
    for x,y in edges(Y):
        out[x]|=1<<y
        back[y]|=1<<x
    return out,back

def connected(inc,exc):
    # Bipartite flood: phase variables on right, common prior ranks on left.
    out,back=inc
    left=right=bitset(ALL)^bitset(exc)
    best=0
    while right:
        pending=right&-right
        comp=0
        while pending:
            comp|=pending
            right&=~pending
            parents=0
            for i in bits(pending): parents|=back[i]
            parents&=left
            left^=parents
            pending=0
            for j in bits(parents): pending|=out[j]
            pending&=right
        best=max(best,bin(comp).count('1'))
    return best

def shared(out,exc):
    # Independent cliques of successors, tracked as a list of disjoint sets.
    comps=[]
    for j,row in enumerate(out):
        if j in exc: continue
        merged=row-exc
        if not merged: continue
        for k in reversed(range(len(comps))):
            if not comps[k].isdisjoint(merged): merged.update(comps.pop(k))
        comps.append(merged)
    return max([1]+list(map(len,comps)))

def x_test(Y):
    inc=incidence(Y)
    rows=[set() for _ in ALL]
    for row in Y:
        for i in range(1,len(row)): rows[row[i-1]].add(row[i])
    sizes=Counter()
    for exc in combinations(ALL,3):
        v=connected(inc,exc)
        sizes[v]+=1
        assert v==shared(rows,set(exc))
    return sizes

def pairs(Y,balance):
    counts=list(map(Counter,Y))
    adj=[set() for _ in ALL]
    for r,s in combinations(ALL,2):
        def alt(y):
            z=[a for a in y if a in (r,s)]
            return all(a!=b for a,b in zip(z,z[1:]))
        fast=all(abs(c[r]-c[s])<=1 for c in counts)
        holds=fast and (balance or all(map(alt,Y)))
        # Every contiguous interval must have discrepancy at most one for alternation.
        def discrepancy(y):
            lo=hi=v=0
            for a in y:
                v+=(a==r)-(a==s)
                if v<lo: lo=v
                if v>hi: hi=v
            return abs(v)<=1 if balance else hi-lo<=1
        assert holds==all(map(discrepancy,Y))
        if holds:
            adj[r].add(s)
            adj[s].add(r)
    return adj

def quartets(adj):
    q=[]
    for a in ALL:
        for b in adj[a]:
            if b<=a: continue
            both=adj[a]&adj[b]
            for c in both:
                if c<=b: continue
                q.extend((a,b,c,d) for d in both&adj[c] if d>c)
    other={(a,b,c,d) for a in ALL for b,c,d in combinations(sorted(i for i in adj[a] if i>a),3)
           if c in adj[b] and d in adj[b] and d in adj[c]}
    assert set(q)==other
    return dict(pairs=sum(map(len,adj))//2,isolated=[r for r in ALL if not adj[r]],
                quartets=len(q),outside=sorted(set(ALL).difference(*q)))

def triples(Y):
    return [(row[i-1] if i else 66,r,row[i+1],j,i)
            for j,row in enumerate(Y) for i,r in enumerate(row[:-1])]

def contradiction(T,a,b,skip):
    # Directed difference constraints, with paths retained as certificates.
    graph=defaultdict(list)
    for p,r,s,j,i in T:
        if skip.intersection((p,r,s)): continue
        step=(a+b*p)%4
        graph[r].append((s,step,(j,i,1)))
        graph[s].append((r,-step,(j,i,-1)))
    seen={}
    for root in list(graph):
        if root in seen: continue
        seen[root]=(0,[])
        q=deque([root])
        while q:
            u=q.popleft()
            h,path=seen[u]
            for v,w,arc in graph[u]:
                if v not in seen:
                    seen[v]=((h+w)%4,path+[arc])
                    q.append(v)
                elif (h+w)%4!=seen[v][0]:
                    return path+[arc]+[(j,i,-d) for j,i,d in seen[v][1][::-1]]
    return None

def check_cycle(Y,a,b,path):
    total=0
    support=set()
    prev=None
    for j,i,d in path:
        seq=[66]+Y[j]
        p,x,y=seq[i:i+3]
        support.update([p,x,y])
        if d==-1: x,y=y,x
        if prev is None: start=x
        else: assert prev==x
        prev=y
        total+=d*(a+b*p)
    assert prev==start and total%4
    return support

def p_test(Y):
    T=triples(Y)
    out={}
    for a in range(4):
        for b in range(4):
            if a==b==0: continue # X bound applies
            skip=set()
            paths=[]
            for _ in range(4):
                path=contradiction(T,a,b,skip)
                if path is None: break
                support=check_cycle(Y,a,b,path)
                assert skip.isdisjoint(support)
                skip.update(support)
                paths.append(path)
            assert len(paths)==4,(a,b,paths)
            out[str(a)+str(b)]=paths
    return out

def plant(rule,k):
    g=rng('bound'+rule,k)
    chart=g.sample(list(ALL),83)
    exc=chart[80:]
    Y=[]
    for n in src.lens:
        v=g.randrange(4)
        counts=[g.randrange(4) for _ in range(20)]
        row=[]
        for _ in range(n):
            x=g.randrange(23)
            if x>=20: row.append(chart[x+60])
            else:
                r=chart[x*4+(counts[x] if rule=='C' else v)]
                counts[x]=(counts[x]+1)%4
                v=(v+1+(x if rule=='X' else row[-1] if row else 66))%4
                row.append(r)
        Y.append(row)
    if rule=='X':
        assert connected(incidence(Y),exc)<=20
        rows=[set() for _ in ALL]
        for x,y in edges(Y): rows[x].add(y)
        assert shared(rows,set(exc))<=20
    if rule=='P':
        assert contradiction(triples(Y),1,1,set(exc)) is None
    if rule=='C':
        for mode in [True,False]:
            adj=pairs(Y,mode)
            assert all(y in adj[x] for j in range(0,80,4)
                       for x,y in combinations(chart[j:j+4],2))
            assert set(quartets(adj)['outside'])<=set(exc)

if __name__=='__main__':
    tic=time.perf_counter()
    for r in 'XPC':
        for i in range(1,25): plant(r,i)
    print('plants passed',flush=True)
    _,Y=src.eyes()
    c=[quartets(pairs(Y,k)) for k in [False,True]]
    print(c,flush=True)
    p=p_test(Y)
    print(p['11'],flush=True)
    x=x_test(Y)
    print(x,time.perf_counter()-tic)
    (OUT/'bounds.json').write_text(json.dumps(dict(C=c,P=p,X=x)))
