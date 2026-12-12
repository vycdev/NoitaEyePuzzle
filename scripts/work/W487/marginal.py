"""Fresh synthetic comparison. Never evaluate the alternate score on Eye triples."""
from omissions import packet
from screen import *
from functools import lru_cache
from fractions import Fraction as F

@lru_cache(None)
def increments(N,k,b,c,z):
    # N=n+5, k=neutral count, b=1+outcome count, c=neutral outcome count
    p=b/N
    q1=(c+5*p)/(k+5)
    q0=(b-1-c+5*p)/(N-k)
    r=(k*q1+(N-5-k)*q0)/(N-5)
    q=q1 if z else q0
    return math.log(q/p),math.log(q/r)

def compare(G,R=None):
    old=[[0.]*3 for _ in range(3)]
    alt=[[0.]*3 for _ in range(3)]
    for p,b,a,h,n,N in G:
        if R:
            R.shuffle(p)
            R.shuffle(b)
        if not a or not h:
            continue
        for d in range(3):
            c=[0]*5
            for x,y in zip(p,a):
                c[y]+=ZERO[x][d]
            k=sum(c)
            for x,(j,y) in zip(b,h):
                o,v=increments(N,k,n[y],c[y],ZERO[x][d])
                old[d][j]+=o
                alt[d][j]+=v
    return old,alt

def decompose(rr,scores):
    verify(scores[0],replay(rr))
    parts=[]
    for d,div in enumerate([25,5,1]):
        train=defaultdict(list)
        held=[]
        for j,a,w in rr:
            for x,m,t in zip(w,w[1:],w[2:]):
                z=(x//div)%5==0
                y=t//5%5
                if j<6:
                    train[m].append((z,y))
                else:
                    held.append((j-6,m,z,y))
        marginal=[F(1)]*3
        calibration=[F(1)]*3
        for j,m,z,y in held:
            L=train[m]
            if not L:
                continue
            p=F(1+sum(v==y for b,v in L),5+len(L))
            q=[]
            for h in range(2):
                block=[v for b,v in L if h==b]
                q.append((5*p+block.count(y))/(5+len(block)))
            r=sum(q[b] for b,v in L)/len(L)
            marginal[j]*=q[z]/r
            calibration[j]*=r/p
        parts.append([math.log(x) for x in calibration])
        for j in range(3):
            assert abs(math.log(marginal[j])-scores[1][d][j])<1e-10
            assert abs(math.log(calibration[j])+scores[1][d][j]-scores[0][d][j])<1e-10
    return parts

def trial(rr,target,i,pct):
    G=groups(rr)
    pair=compare(G)
    calibration=decompose(rr,pair)
    assoc=association(rr,i%3,target)
    realized=all(v>1e-10 for _,_,v in assoc)
    sample=[[],[]]
    R=rng(f'marginal-{pct}-shuffle',i)
    for k in range(1999):
        old,alt=compare(G,R)
        sample[0].append(maximum(old))
        sample[1].append(maximum(alt))
    paths=[[],[]]
    R=rng(f'marginal-{pct}-trail',i)
    for k in range(999):
        r=[(j,a,walk(w,R)) for j,a,w in rr]
        old,alt=compare(groups(r))
        if k==0:
            decompose(r,(old,alt))
        paths[0].append(maximum(old))
        paths[1].append(maximum(alt))
    tests=[]
    for S,P,E in zip(pair,sample,paths):
        d=max(range(3),key=lambda j:sum(S[j]))
        p=tail(P,maximum(S))['p']
        e=tail(E,maximum(S))['p']
        sig=min(p,e)<=.025 and max(p,e)<=.05
        ok=sig and min(S[d])>0
        tests.append(dict(gains=S,winner=d,shuffle=p,euler=e,passed=ok,detected=ok and d==i%3 and realized))
    return dict(case=i,realized=realized,tests=tests,calibration=calibration[i%3])

if __name__=='__main__':
    start=time.monotonic()
    chart,runs=inputs()
    rows={}
    for pct in [0,100]:
        rows[pct]=[]
        for i in range(24,72):
            rr,target,attempts,hits=packet(chart,runs,i,pct)
            result=trial(rr,target,i,pct)
            rows[pct].append(result)
            if i%12==11:
                print(pct,i,[sum(s['tests'][d]['passed'] for s in rows[pct]) for d in range(2)],time.monotonic()-start,flush=True)
    (OUT/'marginal.json').write_text(json.dumps(dict(rows=rows,seconds=time.monotonic()-start),indent=2)+'\n')
