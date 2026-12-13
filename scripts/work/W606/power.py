"""Audit the S threshold with jointly feasible inventories and bound MC power."""
from main import *
from functools import lru_cache
from math import factorial
from itertools import permutations
from threshold import merge

def remove(h,k,d=1):
    a=list(h)
    a[k-1]-=1
    if k>d: a[k-d-1]+=1
    return tuple(a)

@lru_cache(None)
def finish(h,last,end,prev_end):
    # h excludes the sign prohibited in the terminal slot.
    if not any(h) and end==0: return int(not prev_end)
    t=0
    if end>0 and not prev_end:
        t+=finish(h,0,end-1,True)
    for k,n in enumerate(h,1):
        choices=n-int(last==k)
        if choices:
            t+=choices*finish(remove(h,k),k-1,end,False)
    return t

def denominator(h,L,R):
    return finish(remove(h,R,R) if R else h,L,R,False)

@lru_cache(None)
def upper(h,cuts):
    n=sum(i*f for i,f in enumerate(h,1))
    w=denominator(h,0,0)
    if not cuts or n<2: return w
    cuts=min(cuts,n-1)
    allwords=factorial(n)
    for k,f in enumerate(h,1): allwords//=factorial(k)**f
    pairs=sum(f*k*(k-1) for k,f in enumerate(h,1))
    union=w+cuts*allwords*pairs//(n*(n-1))
    first=w+sum(f*upper(remove(h,k,2),j) for k,f in enumerate(h,1) if k>=2 and f
                for j in range(1,cuts+1))
    return min(first,union,allwords)

def allocations(x,p,runs):
    (a,b),(c,d)=[(i,j) for j0,i,j in runs if p==j0]
    m=x[p]
    edges=[m[a-1],m[b],m[c-1]]
    assert len(set(edges))==3 and d==len(m)
    states={((0,0,0),(0,0,0),(0,0,0))}
    for v,k in Counter(m[a:b]+m[c:d]).items():
        nxt=set()
        for A,B,H in states:
            for i in range(k+1):
                u,w,h=list(A),list(B),list(H)
                if i: u[i-1]+=1
                if k-i: w[k-i-1]+=1
                if sum(t*j for j,t in enumerate(u,1))>b-a or sum(t*j for j,t in enumerate(w,1))>d-c: continue
                if v in edges:
                    j=edges.index(v)
                    h[j]=i if j!=2 else k-i
                nxt.add((tuple(u),tuple(w),tuple(h)))
        states=nxt
    return states

@lru_cache(None)
def ap_counts(n):
    # Enumerate ordered placement triples using ascending centres
    # within each AP, then discard intersections by site incidence.
    P=[{j-d,j,j+d} for j in range(n) for d in range(2,min(j+1,n-j))]
    ids=[set() for _ in range(n)]
    for i,p in enumerate(P):
        for v in p: ids[v].add(i)
    forbidden=[set.union(*(ids[v] for v in p)) for p in P]
    pairs=triples=0
    for i,F in enumerate(forbidden):
        for j in range(i):
            if j in F: continue
            pairs+=2
            triples+=2*(len(P)-len(F|forbidden[j]))
    return (1,len(P),pairs,triples)

@lru_cache(None)
def span(h,L,R):
    D=denominator(h,L,R)
    assert D
    n=sum(i*f for i,f in enumerate(h,1))
    result=[(1,1)]
    for k in (1,2,3):
        v=Fraction()
        if h[2]>=k:
            rem=h[:2]+(h[2]-k,)
            v=Fraction(comb(h[2],k)*ap_counts(n)[k]*upper(rem,3*k),D)
        result.append((0,v))
    return result

def panel(x,p,runs):
    states=allocations(x,p,runs)
    best=[(1,1),(0,0),(0,0),(0,0)]
    witnesses=[None]*4
    for A,B,(L,R,Y) in sorted(states):
        moments=merge(span(A,L,R),span(B,Y,0))
        for j in range(1,4):
            if moments[j][1]>best[j][1]:
                best[j]=moments[j]
                witnesses[j]=(A,B,L,R,Y)
    print(names[p],len(states),[float(b) for a,b in best],witnesses,flush=True)
    return best,dict(states=len(states),upper=[str(b) for a,b in best],witnesses=witnesses)

def check():
    tests=0
    for s in ('aaabbc','aabbccd','aaaabbcc','aaabbbccc'):
        h=tuple(list(Counter(s).values()).count(j) for j in range(1,5))
        words=set(permutations(s))
        for a,b in [('z','y'),('b','z'),('c','a'),('a','b')]:
            D=sum(legal((a,)+w+(b,)) for w in words)
            assert D==denominator(h,s.count(a),s.count(b))
            tests+=1
        jumps=Counter(sum(1<<j for j in range(len(s)-1) if w[j]==w[j+1]) for w in words)
        for mask in range(1<<(len(s)-1)):
            assert sum(v for u,v in jumps.items() if not u&~mask)<=upper(h,bin(mask).count('1'))
            tests+=1
    return tests

def power(N,p,q):
    # Exact floor for plus-one thresholds. Float only for final CDF.
    def cdf(x,k):
        x=float(x)
        return sum(comb(N,i)*x**i*(1-x)**(N-i) for i in range(k))
    a,b=(N+1)//40,(N+1)//20
    return cdf(p,a)*cdf(q,b)+(cdf(p,b)-cdf(p,a))*cdf(q,a)

def main():
    start=time.perf_counter()
    x,runs=load()
    F=json.loads((OUT/'threshold.json').read_text())
    G=json.loads((OUT/'envelope.json').read_text())
    result=dict(checks=check())
    base=[(1,1),(0,0),(0,0),(0,0)]
    for p in (3,5):
        h=Counter(Counter(x[p][24:]).values())
        D=denominator(tuple(h[i] for i in range(1,5)),x[p][24:].count(x[p][23]),0)
        assert D==json.loads((OUT/'bound.json').read_text())[names[p]]['den']
        B=[[Fraction(i) for i in t] for t in F['S']['blocks'][names[p]+'.24']]
        base=merge(base,B)
    for p in (0,4):
        R,result[names[p]]=panel(x,p,runs)
        base=merge(base,R)
    result['independent_split_upper']=str(base[3][1])
    print('bound',float(base[3][1]))
    m=[list(map(Fraction,L)) for L in F['M']['tail_bounds']]
    s=[list(map(Fraction,L)) for L in F['S']['tail_bounds']]
    for N in (199,999):
        result[N]=dict(one_actual_upper=power(N,m[0][0],s[0][0]),
            two_any_upper=power(N,m[1][0],Fraction(G['lower_two'])),
            three_any_lower=power(N,m[2][1],min(Fraction(G['upper_three']),base[3][1])),
            two_actual_upper=power(N,m[1][0],s[1][0]),
            three_actual_lower=power(N,m[2][1],s[2][1]))
        print(N,result[N])
    result['seconds']=time.perf_counter()-start
    (OUT/'power.json').write_text(json.dumps(result,indent=1)+'\n')

if __name__=='__main__': main()
