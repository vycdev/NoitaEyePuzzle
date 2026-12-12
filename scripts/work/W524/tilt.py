"""Conditional power, preserving exact retained panel margins and seams."""
from screen import *
from fractions import Fraction
from functools import lru_cache

N=50000
ref={float(Fraction(v)):n for v,n in json.load(open(out/'replay.json'))['law'].items()}
epsilon=math.sqrt(math.log(200)/39998)
@lru_cache(None)
def cdf(p):
    if p<=0: return 1.
    if p>=1: return 0.
    return math.fsum(math.exp(math.log(math.comb(1999,j))+j*math.log(p)+(1999-j)*math.log1p(-p))
                     for j in range(100))

@lru_cache(None)
def calibration(m):
    # One ulp differences from reciprocating a rounded ratio are ties.
    hits=sum(n for v,n in ref.items() if v>=m or math.isclose(v,m,rel_tol=1e-14))
    p=hits/19999
    return (int(hits<=999),cdf(p+epsilon),cdf(p),cdf(p-epsilon))

def experiment(a,b):
    r=seed('tilt-%d-%d'%(a,b),0)
    top=[x.count(66) for x in X]
    assert max(top)==1
    tries=[0]*9
    selected=flags=0
    law=Counter()
    hist=Counter()
    for _ in range(N):
        packet=[]
        for i,y in enumerate(X):
            x=y.copy()
            while True:
                tries[i]+=1
                r.shuffle(x)
                h=H[i]
                if not legal(i,x): continue
                front=x[:h]
                denom=a**(top[i]-front.count(66))*b**front.count(60)
                if denom==1 or r.randrange(denom)==0: break
            packet.append(x)
        s,u,w,y,z,m=score(packet)
        hist[sum(packet[i][:H[i]].count(66) for i in groups[1])]+=1
        selected+=s==60
        if u>1>w and y>=3 and z<1:
            law[m]+=1
            flags+=1
    rates=[sum(n*calibration(m)[k] for m,n in law.items())/N for k in range(4)]
    if b==1:
        poly=json.load(open(out/'exact.json'))['hits66']
        weighted=[p*a**k for k,p in enumerate(poly)]
        err=max(abs(hist[k]/N-q/sum(weighted)) for k,q in enumerate(weighted))
        assert err<math.sqrt(math.log(10000)/(2*N))
    return dict(tries=tries,selected=selected,flags=flags,law=law,rates=rates,hist=hist)

if __name__=='__main__':
    data=dict(N=N,epsilon=epsilon)
    start=time.monotonic()
    for a,b in [(1,1),(3,1),(1,3),(3,3),(9,9)]:
        row=experiment(a,b)
        data[f'{a}-{b}']=row
        print(a,b,row,time.monotonic()-start,flush=True)
        (out/'tilt.json').write_text(json.dumps(data))
