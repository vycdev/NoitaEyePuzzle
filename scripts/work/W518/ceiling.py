"""Conservative quota ceiling ignoring N and panel signs."""
from recount import dist
from replay import *
Q=2**64

def weighted(M,L,d):
    scores=[sum(2*t[d][2]-t[d][0]-t[d][1] for t in key) for key,v in L]
    levels=Counter()
    for k,(key,v) in zip(scores,L): levels[k]+=v
    n=sum(levels.values())
    diff={}
    t=0
    for k,m in sorted(levels.items()):
        diff[k]=(t+m)**256-t**256
        t+=m
    out=[]
    for k,(key,v) in zip(scores,L):
        w=Q*v*diff[k]//(n**256*levels[k])
        if w: out.append((key,w))
    assert 0<=Q-sum(w for key,w in out)<len(L)
    return M,out

def rates(runs,P,law,g):
    def group(b,L):
        return [(w,M,S) for (j,a,w),(M,S) in zip(runs,L) if (j in g)==b]
    # Generate the exact null denominator and compare inclusive cumulative weights.
    train=Counter()
    for z,v in dist(group(False,P)):
        k=max(range(3),key=lambda j:abs(z[j]))
        train[k,1 if z[k]>=0 else -1]+=v
    T=Counter()
    for z,v in dist(group(True,P)):
        for (k,s),q in train.items(): T[s*z[k]]+=v*q
    n=sum(T.values())
    cut=set()
    tail=0
    for z in sorted(T,reverse=True):
        tail+=T[z]
        if z>0 and tail*20<=n: cut.add(z)
    results=[]
    for d,L in enumerate(law):
        A,B=group(False,L),group(True,L)
        failA=failB=0
        for z,v in dist(A):
            if z[d]<=0 or max(range(3),key=lambda j:abs(z[j]))!=d: failA+=v
        for z,v in dist(B):
            assert z[d] in T or not train[d,1]
            if z[d] not in cut: failB+=v
        a=1-F(failA,Q**len(A)) if train[d,1] else F(0)
        b=1-F(failB,Q**len(B))
        results.append((a,b,a*b))
    coeff=[1]
    denom=1
    for a,b,p in results:
        for i in range(8):
            coeff=[x*(p.denominator-p.numerator)+y*p.numerator for x,y in zip(coeff+[0],[0]+coeff)]
            denom*=p.denominator
    assert sum(coeff)==denom
    q=F(sum(coeff[18:]),denom)
    return dict(g=g,rates=[list(map(float,row)) for row in results],quota=float(q),low=(20*q<=1))

if __name__=='__main__':
    start=time.monotonic()
    P=json.load(open(OUT/'projection.json'))['P']
    runs=source()
    groups=json.load(open(OUT/'refs.json'))['groups']
    law=[[weighted(M,L,d) for M,L in P] for d in range(3)]
    rows=[]
    for g in groups:
        r=rates(runs,P,law,g)
        rows.append(r)
        print(g,round(r['quota'],5),r['low'],flush=True)
    (OUT/'ceiling.json').write_text(json.dumps(dict(rows=rows,seconds=time.monotonic()-start))+'\n')
