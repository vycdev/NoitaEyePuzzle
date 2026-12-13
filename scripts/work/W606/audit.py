"""Cross-check receipt counts, replay primary seeds and test small kernels."""
from main import *
from gap import Board, profile, bits
from itertools import permutations
from math import factorial
from power import power

def draw(x,runs,arm,i,span,conditional=True):
    # Explicit descending Fisher-Yates and only check touched edges.
    seed=int(hashlib.sha256(('W606|%s|%d'%(arm,i)).encode()).hexdigest(),16)
    r=random.Random(seed)
    y=[m[:] for m in x]
    groups={}
    for p,a,b in runs:
        groups.setdefault((p,a if span else 0),[]).extend(range(a,b))
    for (p,_),idx in groups.items():
        w=[x[p][i] for i in idx]
        while True:
            for j in range(len(w)-1,0,-1):
                k=r.randrange(j+1)
                w[j],w[k]=w[k],w[j]
            for u,v in zip(idx,w): y[p][u]=v
            if not conditional or all(y[p][u-1]!=y[p][u] and
                    (u+1==len(y[p]) or y[p][u]!=y[p][u+1]) for u in idx): break
    return y

def score(x,runs):
    n=0
    for p,a,b in runs:
        past=[None]*83
        prev=[None]*83
        for i in range(a,b):
            v=x[p][i]
            if past[v] is not None and 2*prev[v]==i+past[v]: n+=1
            past[v],prev[v]=prev[v],i
    return n

def verify(x,runs,row,arm,N):
    assert row['score']==score(x,runs)
    p=[]
    for law in 'MS':
        H=Counter(score(draw(x,runs,arm+'-'+law,i,law=='S'),runs) for i in range(N))
        assert dict(H)=={int(k):v for k,v in row[law].items()}
        p.append(1-sum(v for k,v in H.items() if k<row['score'])/(N+1))
    for a,b in zip(p,row['raw']): assert abs(a-b)<1e-12
    order=sorted(range(2),key=p.__getitem__)
    last=0
    for k,j in enumerate(order):
        last=min(1,max(last,(2-k)*p[j]))
        assert abs(last-row['holm'][j])<1e-12

def audit_primary(x,runs,result):
    verify(x,runs,result['eye'],'eye',999)
    for arm in ['neg','pos']:
        for i,row in enumerate(result[arm]):
            y=draw(x,runs,arm,i,False)
            touched=set()
            goals=set()
            if arm=='pos':
                for (p,v,a,d),swaps in row['edits']:
                    assert swaps and d>=2
                    sites={(p,a+k*d) for k in range(3)}
                    for s,t in swaps:
                        assert (p,s) in sites and (p,t) not in sites and y[p][t]==v!=y[p][s]
                        y[p][s],y[p][t]=y[p][t],y[p][s]
                    touched_here=sites|{(p,t) for s,t in swaps}
                    assert not touched_here&touched and len(touched_here)==3+len(swaps)
                    assert all(any(j==q and u<=w<b for j,u,b in runs) for q,w in touched_here)
                    touched.update(touched_here)
                    goals.add((p,v,a,d))
                assert len({v for _,v,_,_ in goals})==6 and goals<=set(events(y,runs))
            assert all(Counter(m)==Counter(n) and legal(n) for m,n in zip(x,y))
            verify(y,runs,row,arm+str(i),199)
    check=Counter(score(draw(x,runs,'unconditioned',i,True,False),runs) for i in range(10000))
    assert check=={int(k):v for k,v in result['unconditional_hist'].items()}

def balance(s,L,R):
    B=Board(list(s),L,R)
    bag=sorted(d for g in B.gaps.values() for d in g)
    states=set()
    for w in set(permutations(s)):
        if not legal((L,)+w+(R,)) or any(w[i]!=v for i,v in B.pins.items()): continue
        h=profile(w)
        if sorted(d for g in h.values() for d in g)==bag:
            states.add(tuple((h[v],sum(1<<j for j,t in enumerate(w) if t==v)) for v in B.signs))
    matrix={}
    for state in states:
        B.materialize(state)
        Q=Counter()
        n=len(B.signs)
        for i,j in permutations(range(n),2):
            free=B.full^B.base^sum(t for k,(g,t) in enumerate(state) if k not in (i,j))
            (a,u),(b,v)=state[i],state[j]
            old=len(B.options(free,i,a)[0])*len(B.options(free^u,j,b)[0])
            den=n*(n-1)*factorial(len(a+b))
            for perm in permutations(a+b):
                c,d=perm[:len(a)],perm[len(a):]
                U,t=B.options(free,i,c)
                for pos in U:
                    V,w=B.options(free^(t<<pos),j,d)
                    for q in V:
                        y=list(state)
                        y[i]=(c,t<<pos)
                        y[j]=(d,w<<q)
                        new=len(U)*len(V)
                        Q[tuple(y)]+=Fraction(min(old,new),den*old*new)
        assert sum(Q.values())<=1
        Q[state]+=1-sum(Q.values())
        matrix[state]=Q
    for a,H in matrix.items():
        for b,w in H.items(): assert w==matrix[b][a]
    return [len(states),sum(len(h) for h in matrix.values())]

def tagged(H):
    den=sum(int(t)*v for t,v in H.items())
    return [H.get('1',0)/den,sum(int(t)*v for t,v in H.items() if int(t)>=3)/den]

def report():
    F=json.load(open(OUT/'threshold.json'))
    P=json.load(open(OUT/'primary.json'))
    E=json.load(open(OUT/'exact.json'))
    for t in range(30):
        assert t-comb(t,2)<=int(t>=1)<=t-comb(t,2)+comb(t,3)
        assert comb(t,2)-2*comb(t,3)<=int(t>=2)<=comb(t,2)
        assert int(t>=3)<=comb(t,3)
        assert t-2*comb(t,2)<=int(t==1)<=t-2*comb(t,2)+3*comb(t,3)
        assert t*int(t>=3)<=3*comb(t,3)
    result={}
    for law in 'MS':
        (_, (mu,_),(lo,hi),(_,high))=[list(map(Fraction,L)) for L in F[law]['moments']]
        assert mu==Fraction(E[law]['mean'])
        result[law]=dict(one=[float(1-2*hi/mu),float(1-(2*lo-3*high)/mu)],
            power_ceiling=float(3*high/mu),empirical=tagged(P['eye'][law]))
    for s in ('aaabbbcc','aaaabbbc','aaaabbbb'):
        words=[w for w in set(permutations(s)) if legal(w)]
        marked=[(w,e) for w in words for e in events([w],[(0,0,len(w))])]
        H=Counter(str(count([w],[(0,0,len(w))])) for w in words)
        assert tagged(H)==[sum(count([w],[(0,0,len(w))])==1 for w,e in marked)/len(marked),
                           sum(count([w],[(0,0,len(w))])>=3 for w,e in marked)/len(marked)]
    for n in (199,999):
        p,q=.013,.046
        def prob(a,j): return comb(n,j)*a**j*(1-a)**(n-j)
        direct=sum(prob(p,i)*prob(q,j) for i in range(51) for j in range(51)
                   if 20*(max(i,j)+1)<=n+1 and 40*(min(i,j)+1)<=n+1)
        assert abs(direct-power(n,p,q))<1e-12
    return result

if __name__=='__main__':
    start=time.perf_counter()
    x,runs=load()
    result=report()
    result['balance']=[balance(s,'b','z') for s in ['abacbdac','acbadabce']]
    print(result,flush=True)
    audit_primary(x,runs,json.loads((OUT/'primary.json').read_text()))
    result.update(seconds=time.perf_counter()-start,replicates=2*999+2*48*199+10000)
    (OUT/'audit.json').write_text(json.dumps(result,indent=1)+'\n')
