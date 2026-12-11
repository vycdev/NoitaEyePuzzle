"""Recompute the extensions from the physical streams and independent algorithms."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from functools import lru_cache
from math import comb, factorial, perm
import json
from time import perf_counter
from replay import ROOT, physical

def read(name):return json.loads((ROOT/(name+'.json')).read_text())

def sat(keys,b,m,w):
    # Boolean P(i,t) = start_i <= t, monotone. Containing position j
    # requires P(i,j) AND NOT P(i,j-w). Distribute pairwise disjunction.
    vertices=len(keys)*(m+1)
    edges=[[] for _ in range(2*vertices)]
    def var(i,t):return 2*(i*(m+1)+t+1)
    def clause(a,c):
        edges[a^1].append(c)
        edges[c^1].append(a)
    for i in range(len(keys)):
        for t in range(m):clause(var(i,t-1)^1,var(i,t))
        clause(var(i,-1)^1,var(i,-1)^1)
        clause(var(i,m-1),var(i,m-1))
        for k in range(i):
            for t in range(m):
                if b[keys[i]][t]==b[keys[k]][t]:continue
                for a,c in product(*[(var(u,t),var(u,max(t-w,-1))^1) for u in (i,k)]):
                    clause(a,c)
    # Kosaraju; complemented edges in reverse are already present.
    seen=set()
    order=[]
    for root in range(len(edges)):
        if root in seen:continue
        stack=[root]
        while stack:
            v=stack.pop()
            if v<0:order.append(~v)
            elif v not in seen:
                seen.add(v)
                stack.append(~v)
                stack.extend(edges[v])
    comp={}
    for root in reversed(order):
        if root in comp:continue
        stack=[root]
        while stack:
            v=stack.pop()
            if v in comp:continue
            comp[v]=root
            stack.extend(x^1 for x in edges[v^1])
    return all(comp[i]!=comp[i^1] for i in range(0,len(edges),2))

def check_address(b):
    doc=read('address')
    for r in doc['pairs']+doc['groups']:
        keys=r.get('pair',r.get('group'))
        m,w=r['m'],r['width']
        assert sat(keys,b,m,w) and not sat(keys,b,m,w-1)
        if 'group' in r:
            size=len(r['largest'][0])
            assert [list(t) for t in combinations(keys,size) if sat(t,b,m,8)]==r['largest']
            assert not any(sat(t,b,m,8) for t in combinations(keys,size+1))
            continue
        x,y=[b[k][:m] for k in keys]
        bad=[i for i in range(m) if x[i]!=y[i]]
        assert (len(bad),bad[-1]-bad[0]+1,bad[0])==(r['count'],r['span'],r['d'])
        longest=0
        hits=[]
        for a,c in list(product(range(9),repeat=2))[1:]:
            u=x[bad[0]+a:]
            v=y[bad[0]+c:]
            n=min(len(u),len(v))
            if n>=8 and u[:n]==v[:n]:hits.append([a,c,n])
            longest=max(longest,max(i for i in range(n+1) if u[:i]==v[:i]))
        assert longest==r['longest'] and hits==r['witnesses']
    print('address SAT and shifted comparisons verified')

@lru_cache(None)
def coefficient(profile,q):
    # Coefficient in (1-sum x/(1+x))^-q * product (1+x_i)^-e_i
    # by multinomial expansion and ordinary negative-binomial series.
    p=[1]
    for n,e in profile:
        nxt=[0]*(len(p)+n)
        for k in range(n+1):
            if k+e==0 and n:continue
            term=(-1)**(n-k)*(comb(n+e-1,n-k) if n else 1)
            for i,v in enumerate(p):
                nxt[i+k]+=v*term*comb(i+k,i)
        p=nxt
    return sum(v*comb(q+i-1,i) for i,v in enumerate(p))

def coef(h,q,*ends):
    if any(n<0 for n in h.values()):return 0
    return coefficient(tuple(sorted((n,ends.count(x)) for x,n in h.items() if n)),q)

def marked(t,w):
    h=Counter(t[1:])
    h.subtract(w)
    a,l,r=t[0],w[0],w[-1]
    n=coef(h,2,a,l,r)
    if a==l:
        n-=coef(h,1,l,r)
        h[a]+=1
        n+=coef(h,1,r)
    return n

def check_tags(b):
    tags=read('capacity')
    f=read('fragments')
    heads={t[:next(i for i,(x,y) in enumerate(zip(t,u)) if x!=y)] for t,u in combinations(b.values(),2)}
    fragments={s[i:i+n] for s in heads for n in range(5,len(s)+1) for i in range(len(s)-n+1)}
    assert fragments=={tuple(r['word']) for r in tags['words'] if len(r['word'])>=5}
    trials=0
    for w in fragments:
        for t in b.values():
            for i in range(24,len(t)-len(w)+1):
                trials+=1
                assert sum(a!=c for a,c in zip(w,t[i:i+len(w)]))>=2
    assert trials==f['tests'] and not f['hits']
    u,v=b['W2'][24:],b['W3'][24:]
    assert not {u[i:i+5] for i in range(len(u)-4)} & {v[i:i+5] for i in range(len(v)-4)}
    for t,den in zip([u,v],tags['denominators']):
        assert coef(Counter(t[1:]),1,t[0])==int(den)
    for r in tags['words']:
        w=tuple(r['word'])
        assert [marked(t,w) for t in [u,v]]==list(map(int,r['marked']))
    print('verified',trials,'Hamming tests and',len(tags['words'])*2,'marked numerators')

if __name__=='__main__':
    start=perf_counter()
    b=physical()
    check_address(b)
    check_tags(b)
    print('seconds',perf_counter()-start)
