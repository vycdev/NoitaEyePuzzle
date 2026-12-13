"""Directed Euler counts for labelled occurrences, including contracted loops."""
from screen import *
from fractions import Fraction as F
from functools import lru_cache

def det(A):
    # Fraction-free elimination. Reduced directed Laplacians have positive
    # leading minors if nonsingular (nonnegative, possibly zero otherwise).
    last=1
    for i,row in enumerate(A):
        pivot=row[i]
        if not pivot:return 0
        for other in A[i+1:]:
            a=other[i]
            for k in range(i+1,len(A)):
                other[k]=(other[k]*pivot-row[k]*a)//last
        last=pivot
    return last

def number(edges,root):
    if not edges:return 1
    adj=Counter(edges)
    deg=Counter(a for a,b in edges)
    v=sorted(set(itertools.chain(*edges))-{root})
    matrix=[[(deg[a] if a==b else 0)-adj[a,b] for b in v] for a in v]
    if any(not deg[a] for a in v):return 0
    return det(matrix)*math.factorial(deg[root])*math.prod(math.factorial(deg[a]-1) for a in v)

def links(seq,joins):
    # Each edge ID is the original start clock local to this run.
    nxt=dict(joins)
    used=set(nxt.values())
    if len(nxt)!=len(joins) or len(used)!=len(joins):return 0
    edges=[]
    for i in range(len(seq)-1):
        if i in used:continue
        j=i
        while j in nxt:
            j=nxt[j]
        edges.append((seq[i],seq[j+1]))
    # A cycle of forced joins has no first edge in a linear reading.
    seen=set()
    for i in nxt:
        if i not in used:
            while i in nxt:
                seen.add(i)
                i=nxt[i]
    if seen!=nxt.keys():return 0
    return number(edges,seq[-1])

@lru_cache(None)
def total(seq):return links(seq,())

def presence(seq,x):
    a,b,c=x
    l=[i for i in range(len(seq)-1) if seq[i:i+2]==(a,b)]
    r=[i for i in range(len(seq)-1) if seq[i:i+2]==(b,c)]
    count=0
    for k in range(1,min(len(l),len(r))+1):
        # All choices of k distinct labelled pairs are interchangeable.
        m=math.comb(len(l),k)*math.perm(len(r),k)
        count+=(-1)**(k+1)*m*links(seq,list(zip(l[:k],r[:k])))
    assert 0<=count<=total(seq)
    return F(count,total(seq))

def brute(seq,conditions):
    # Distinct next vertices, no determinant or contraction
    adj=defaultdict(Counter)
    for a,b in zip(seq,seq[1:]):adj[a][b]+=1
    hist=Counter()
    def visit(path):
        if len(path)==len(seq):
            assert path[-1]==seq[-1]
            w=set(zip(path,path[1:],path[2:]))
            hist.update([None,*w])
            for ci,req in enumerate(conditions):hist[ci]+=set(req)<=w
            return
        D=adj[path[-1]]
        for x in D:
            if D[x]:
                D[x]-=1
                visit(path+(x,))
                D[x]+=1
    visit(seq[:1])
    mult=math.prod(math.factorial(k) for d in adj.values() for k in d.values())
    assert total(seq)==hist[None]*mult
    for x in hist:
        if isinstance(x,tuple) and len(set(x))==3:assert presence(seq,x)==F(hist[x],hist[None])
    for ci,req in enumerate(conditions):
        ids={e:i for i,e in enumerate(zip(seq,seq[1:]))}
        assert links(seq,[(ids[x[:2]],ids[x[1:]]) for x in req])==hist[ci]*mult
    return hist[None]

def atoms(runs,X):
    idx=defaultdict(list)
    for r,v in enumerate(runs):
        for i,e in enumerate(zip(v,v[1:])):idx[e].append((r,i))
    events=[]
    for x in X:
        ((r,i),),((s,j),)=idx[x[:2]],idx[x[1:]]
        events.append((r,i,s,j))
    ans={}
    for mask in reversed(range(1<<len(events))):
        forced=defaultdict(list)
        p=F(1)
        for k,(r,i,s,j) in enumerate(events):
            if mask>>k&1:
                if r!=s:p=F(0)
                forced[r].append((i,j))
        if p:
            for r,req in forced.items():p*=F(links(runs[r],req),total(runs[r]))
        ans[mask]=p-sum(v for m,v in ans.items() if m&mask==mask)
        assert ans[mask]>=0
    assert sum(ans.values())==1
    return ans

def main():
    start=time.monotonic()
    p=base.load()
    B=[[tuple(p[i][a:b]) for a,b in base.runs[i]] for i in I]
    H=[Counter((p[i][t],p[i][t+1]) for t in E[i]) for i in I]
    options=[]
    for i,j in pairs:
        if i%2:continue
        for sign in [1,-1]:
            common=sorted(e for e in H[i] if H[j][e[::-sign]])
            for a,b in common:
                for d,c in common:
                    if b==d and a!=c:
                        options.append((i,j,sign,(a,b,c)))
    assert {(i,j,s) for i,j,s,x in options}=={(4,5,1)}
    X=[x for i,j,s,x in options]
    Y=[x[::-1] for x in X]
    L,R=atoms(B[4],X),atoms(B[5],Y)
    dist=Counter()
    for u,a in L.items():
        for v,b in R.items():dist[bin(u^v).count('1')]+=a*b
    print(options,L,R,dist)
    print('tail',float(1-dist[0]))
    obs=json.loads((out/'screen.json').read_text())['rows']['Euler'][0]['hist']
    for d,pr in dist.items():
        assert abs(obs.get(str(d),0)-999*pr)<=6*math.sqrt(999*pr*(1-pr))
    toy=[brute(tuple(map(int,x)),[]) for x in ['01012012012','012012012','01020103','0120210']]
    # Test joint contractions on all short three-letter no-double trails
    # with distinct edges. Include impossible cycles of requested joins.
    tests=0
    for n in range(3,8):
        for seq in itertools.product(range(3),repeat=n):
            e=set(zip(seq,seq[1:]))
            if len(e)!=n-1 or any(a==b for a,b in e):continue
            f=[x for x in itertools.permutations(range(3)) if x[:2] in e and x[1:] in e]
            req=[z for m in range(1,len(f)+1) for z in itertools.combinations(f,m)]
            brute(seq,req)
            tests+=len(req)
    loss={}
    report=[]
    for i,W in enumerate(words(p)):
        for r,v in enumerate(B[i]):
            orders=math.prod(math.factorial(k) for k in Counter(v[:-1]).values())
            brute_count=brute(v,[]) if orders<=10000 else None
            report.append((names[i],r,total(v),brute_count))
        loss[names[i]]=[(x,str(math.prod(1-presence(v,x) for v in B[i]))) for x in sorted(W)]
    vals=[F(y) for w in loss.values() for _,y in w]
    print('words',len(vals),sum(v>0 for v in vals),float(sum(vals)),tests,toy,report)
    save('exact',dict(options=options,masks=[{k:str(v) for k,v in m.items()} for m in (L,R,dist)],
                      loss=loss,runs=report,tests=tests,toy=toy))
    print(time.monotonic()-start)

if __name__=='__main__':main()
