from screen import *
from math import prod, factorial, gcd
from itertools import combinations
from functools import reduce
from operator import xor
from bisect import bisect_right

def key(a,b):return min(a,b),max(a,b)
def units(p):
    mult=Counter(key(v[t],v[t+1]) for v,ix in zip(p,starts) for t in ix)
    for j,(v,rs) in enumerate(zip(p,runs)):
        for l,h in rs:
            arcs=list(zip(v[l:h-1],v[l+1:h]))
            yield j,l,h,arcs,[i for i,e in enumerate(arcs) if mult[key(*e)]==1]

def generate(arcs,free_edges):
    # Eliminate a vertex by assigning all undecided incident edges so
    # that the signed balance after its removal is zero.
    answers=[]
    visits=0
    def step(rem,delta,chosen):
        nonlocal visits
        visits+=1
        if visits>5000000:raise RuntimeError('enumeration cap')
        if not rem:
            if not any(delta.values()):answers.append(chosen)
            return
        incidence=defaultdict(list)
        for i in rem:
            a,b=arcs[i]
            incidence[a].append((i,1,b));incidence[b].append((i,-1,a))
        if any(k not in incidence and x for k,x in delta.items()):return
        options=[]
        for x,s in incidence.items():
            n=len(s)
            k=sum(sign<0 for i,sign,y in s)-delta.get(x,0)
            if not 0<=k<=n:return
            options.append((min(k,n-k),n,x,k))
        _,n,x,k=min(options)
        remove=incidence[x]
        rest=rem-{i for i,sign,y in remove}
        for plus in combinations(range(n),k):
            z=chosen
            d=delta.copy()
            for u,(i,sign,y) in enumerate(remove):
                if (u in plus)==(sign==1):
                    d[x]=d.get(x,0)+sign
                    d[y]=d.get(y,0)-sign
                    z|=1<<i
            assert d.get(x,0)==0
            step(rest,d,z)
    step(set(free_edges),{},0)
    return sorted(answers),visits

def independent(arcs,ix):
    # No selected arc can go between different strong components.
    reach=defaultdict(set)
    for i in ix:
        a,b=arcs[i];reach[a].add(b);reach[b].add(b)
    for k in reach:
        for x in reach:
            if k in reach[x]:reach[x]|=reach[k]
    # Build an unoriented cycle basis over GF(2) on the remaining graph.
    basis=[]
    links=defaultdict(list)
    for i in ix:
        a,b=arcs[i]
        if a not in reach[b]:continue
        queue=[(a,0)]
        seen={a}
        for c,mask in queue:
            if c==b:
                basis.append(mask|(1<<i))
                break
            for y,e in links[c]:
                if y not in seen:
                    seen.add(y);queue.append((y,mask|(1<<e)))
        else:
            links[a].append((b,i));links[b].append((a,i))
    if 2**len(basis)>5000000:raise RuntimeError(('basis cap',len(basis)))
    rows=[]
    for a in reach:
        ins=sum(1<<i for i in ix if arcs[i][1]==a)
        outs=sum(1<<i for i in ix if arcs[i][0]==a)
        rows.append((ins,outs))
    m=0
    ans=[0]
    for k in range(1,1<<len(basis)):
        m^=basis[(k&-k).bit_length()-1]
        if all(bin(m&x).count('1')==bin(m&y).count('1') for x,y in rows):ans.append(m)
    return sorted(ans),len(basis)

def orient(e,m):
    return [t[::-1] if m>>i&1 else t for i,t in enumerate(e)]

def tree(e,end):
    # Directed out-Laplacian minor. Contract non-root rows with one
    # outgoing arc by Schur complementation, then fraction-free Gaussian elimination.
    rows=defaultdict(Counter)
    for x,y in e:
        if x!=end:rows[x][y]+=1
    while True:
        a=next((x for x,c in rows.items() if sum(c.values())==1),None)
        if a is None:break
        b=next(iter(rows.pop(a)))
        assert b!=a
        for x,c in rows.items():
            v=c.pop(a,0)
            if v and x!=b:c[b]+=v
    if not rows:return 1
    a=[[sum(row.values()) if i==j else -row[j] for j in rows] for i,row in rows.items()]
    den=1
    for i in range(len(a)-1):
        pivot=a[i][i]
        assert pivot>0
        for j in range(i+1,len(a)):
            q=a[j][i]
            for k in range(i+1,len(a)):
                a[j][k]=(a[j][k]*pivot-q*a[i][k])//den
        den=pivot
    return a[-1][-1]

def factor(e,end):
    outdeg=Counter(x for x,y in e)
    outdeg[end]+=1
    return prod(factorial(n-1) for n in outdeg.values()),prod(factorial(n) for n in Counter(e).values())

def paths(v,mult):
    edges=list(zip(v,v[1:]))
    selected=[i for i,t in enumerate(edges) if mult[key(*t)]==1]
    masks,visits=generate(edges,selected)
    second,basis=independent(edges,selected)
    assert masks==second
    a,b=factor(edges,v[-1])
    ways=[]
    for mask in masks:
        e=orient(edges,mask)
        assert factor(e,v[-1])==(a,b)
        w=tree(e,v[-1])*a
        assert w>0 and w%b==0
        ways.append(w//b)
    return masks,ways,visits,basis

def brute(v):
    mult=Counter(key(a,b) for a,b in zip(v,v[1:]))
    masks,ways,_,_=paths(v,mult)
    orig=list(zip(v,v[1:]))
    got=Counter()
    for mid in set(permutations(v[1:-1])):
        u=(v[0],)+mid+(v[-1],)
        e=list(zip(u,u[1:]))
        if Counter(key(a,b) for a,b in e)!=mult:continue
        if Counter(t for t in e if mult[key(*t)]>1)!=Counter(t for t in orig if mult[key(*t)]>1):continue
        got[tuple(sorted(e))]+=1
    assert {tuple(sorted(orient(orig,m))):w for m,w in zip(masks,ways)}==got
    return [len(got),sum(got.values())]

def prepare():
    st=time.perf_counter()
    p=load()
    check={w:brute(w) for w in ['aba','abcdabca','abacbadca','abcbadbea','abcdaefgbc','acbdceafdb','abdcafcbe']}
    mult=Counter(key(v[t],v[t+1]) for v,ix in zip(p,starts) for t in ix)
    rows=[]
    for j,l,h,arcs,f in units(p):
        masks,ways,visits,basis=paths(p[j][l:h],mult)
        row=dict(j=j,l=l,h=h,free=len(f),masks=masks,ways=ways,visits=visits,basis=basis)
        rows.append(row)
        print(j,l,len(masks),sum(ways),flush=True)
    data=dict(brute=check,rows=rows,product=prod(len(r['masks']) for r in rows),seconds=time.perf_counter()-st)
    (out/'weights.json').write_text(json.dumps(data)+'\n')
    print(data['product'],data['seconds'])

if __name__=='__main__':prepare()
