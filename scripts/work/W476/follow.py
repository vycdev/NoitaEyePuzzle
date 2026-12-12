"""Fixed-design power and sample size sensitivity."""
import ctypes as C
from functools import lru_cache
import math
from time import perf_counter
from test_frame import seed,draw,inputs,OUT,PAIRS,json,Counter,distances
from inputs import ROOT

DEN=[362880,2880,72,24]
METHODS=("js","cross","center")
ARMS={"stable3":768,"common":256,"uniform":256,"switch3":384,"stable9":384}


class Engine:
    def __init__(self,f):
        self.lib=C.CDLL(str(ROOT/"generated/work_W476/engine.dylib"))
        self.lib.evaluate.restype=None
        assert self.lib.prepare((C.c_int*27)(*(x for row in f for x in row[:3])))==2205

    def test(self,ds):
        out=(C.c_double*3)()
        tails=(C.c_int*4)()
        self.lib.evaluate((C.c_double*(36*len(ds)))(*sum(ds,[])),len(ds),out,tails)
        return dict(values=list(out),counts=list(tails))


def packet(f,b,arm,k):
    d=k%3
    if arm!="switch3":
        return draw(f,b,d,k,arm,9 if arm=="stable9" else 1 if arm=="uniform" else 3,arm=="common")
    rng=seed(arm,k)
    pools=[{v:list(range(83))+sorted(rng.sample(range(83),41))*2
            for v in sorted({x[d] for x in f})} for _ in range(2)]
    result=[]
    for frame,body in zip(f,b):
        row=body[:24]
        while len(row)<len(body):
            x=rng.choice(pools[int(len(row)>=60)][frame[d]])
            if x!=row[-1]:
                row.append(x)
        result.append(row)
    return result


@lru_cache(None)
def expected(n,m):
    def marginal(t):
        return [(i/t, math.comb(t,i)*82**(t-i)/83**t) for i in range(t+1)]
    def term(p,q):
        return p*math.log2(2*p/(p+q)) if p else 0
    return math.sqrt(83/2*math.fsum(a*b*(term(p,q)+term(q,p))
                                   for p,a in marginal(n) for q,b in marginal(m)))


def baseline(w):
    return [[expected(len(w[i][h]),len(w[j][h])) for i,j in PAIRS] for h in range(2)]


def measures(b,w,base):
    hist=[]
    for x,u in zip(b,w):
        hist.append([{k:v/len(r) for k,v in Counter(x[t] for t in r).items()} for r in u])
    def dot(i,j):
        return sum(x*hist[j][1].get(k,0) for k,x in hist[i][0].items())
    cross=[dot(i,i)+dot(j,j)-dot(i,j)-dot(j,i) for i,j in PAIRS]
    ds=distances(b,w)
    center=[[x-y for x,y in zip(a,r)] for a,r in zip(ds,base)]
    return dict(js=ds,cross=[cross],center=center)


def corr(x,y):
    def shift(a):
        return [v-sum(a)/len(a) for v in a]
    a,b=shift(x),shift(y)
    return sum(i*j for i,j in zip(a,b))/math.sqrt(sum(i*i for i in a)*sum(j*j for j in b))


def wilson(s,n):
    z=1.95996398454
    p=s/n
    a=p+z*z/(2*n)
    b=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return [(a+i*b)/(1+z*z/n) for i in (-1,1)]


def summary(rows,d,alpha):
    flags=[0]*len(rows[0]["counts"])
    both=loc=0
    for v in rows:
        t=max(v["values"])
        passed=[t>1e-12 and n<=alpha*m for n,m in zip(v["counts"],DEN)]
        for i,x in enumerate(passed):
            flags[i]+=x
        if all(passed[:2]):
            both+=1
            if d is not None and v["values"][d]>=t-1e-12:
                loc+=1
    return dict(n=len(rows),flags=flags,both=both,localized=loc if d is not None else None,
                wilson=wilson(both,len(rows)))


def main():
    start=perf_counter()
    f,b,w=inputs()
    engine=Engine(f)
    base=baseline(w)
    eye=measures(b,w,base)
    out=dict(eye={s:engine.test(v) for s,v in eye.items()},baseline=engine.test(base),
             correlation=list(map(corr,base,eye["js"])))
    print(out,flush=True)
    for arm,n in ARMS.items():
        rows={s:[] for s in METHODS}
        for k in range(n):
            for s,v in measures(packet(f,b,arm,k),w,base).items():
                rows[s].append(engine.test(v))
        out[arm]={s:[summary(r if d is None else r[d::3],d,.05 if s=="js" else .025)
                     for d in ([None] if arm in ("uniform","common") else range(3))]
                  for s,r in rows.items()}
        print(arm,[[v["both"] for v in a] for a in out[arm].values()],flush=True)
    out["seconds"]=perf_counter()-start
    (OUT/"follow.json").write_text(json.dumps(out,indent=2)+"\n")


if __name__=="__main__":
    main()
