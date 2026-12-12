"""Small exact likelihood and independent full-size replay checks."""
from fractions import Fraction as F
import itertools as it
import math
from time import perf_counter
from likelihood import LR,inputs,OUT,json,independent,draw
from follow import Engine,distances
from replay_frame import read


def tiny(engine):
    # Seven labels, a fixed start, a run, an internal gap, another run.
    n=7
    worst=0
    for k in range(1,n):
        total=n+2*k
        for seq in it.product(range(n),repeat=3):
            a,b,c=seq
            # 0 -> a -> b -> [two hidden] -> c
            if a==0 or a==b: continue
            def factor(j,w):
                return F(w**(int(j==a)+int(j==b)+int(j==c)),(total-w)**(int(j==0)+int(j==a))) * (
                    (total-w) if j==c else 1)
            norm=k*3*(total-3)+(n-k)*(total-1)
            base=math.prod(factor(j,1) for j in range(n))/norm
            ratios=[float(factor(j,3)/factor(j,1)) for j in range(n)]
            import ctypes as C
            coef=engine.lib.coefficient((C.c_double*n)(*ratios),n,k)
            actual=F(0)
            for s in it.combinations(range(n),k):
                w=[3 if j in s else 1 for j in range(n)]
                actual+=F(w[a]*w[b]*w[c]*(total-w[c]),(total-w[0])*(total-w[a])*norm)
            actual/=math.comb(n,k)
            worst=max(worst,abs(float(actual)/float(base)/math.exp(coef)-1))
    # For each possible small grouping explicitly marginalize all 2-cell gaps,
    # including a return to the last seen rank. Check contraction around stationarity.
    checked=0
    for k in range(1,n):
        for s in it.combinations(range(n),k):
            w=[3 if j in s else 1 for j in range(n)]
            W=sum(w)
            norm=sum(x*(W-x) for x in w)
            pi=[F(x*(W-x),norm) for x in w]
            P=[[F(w[j],W-w[i]) if j!=i else F(0) for j in range(n)] for i in range(n)]
            assert all(sum(pi[i]*P[i][j] for i in range(n))==pi[j] for j in range(n))
            for i,j in it.product(range(n),repeat=2):
                v=sum(P[i][a]*P[a][b]*P[b][j] for a,b in it.product(range(n),repeat=2))
                assert abs(v-pi[j])<=F(3,W-3)**3
                checked+=1
    assert worst<1e-12
    return worst,checked


def logadd(x,y):
    if x==-math.inf: return y
    if y==-math.inf: return x
    return max(x,y)+math.log1p(math.exp(-abs(x-y)))


def log_table(b,w,groups):
    # Count direct transitions, incoming states and segment starts separately.
    terms=[]
    for row,(early,late) in zip(b,w):
        cells=set(early+late)
        incoming=[row[t] for t in cells]
        outgoing=[row[t-1] for t in cells if t==24 or t-1 in cells]
        resets=[row[t] for t in cells if t>24 and t-1 not in cells]
        terms.append([incoming.count(j)*math.log(3)+(outgoing.count(j)-resets.count(j))*math.log(164/162)
                      for j in range(83)])
    out={}
    for g in groups:
        c=[0.]+[-math.inf]*41
        for j in range(83):
            inc=sum(terms[i][j] for i in g)
            c=[0.]+[logadd(c[t],c[t-1]+inc) for t in range(1,42)]
        out[g]=c[41]-math.log(math.comb(83,41))
    return out


def replay(f,b,w,expected,full):
    groups=[tuple(tuple(i for i,row in enumerate(f) if row[d]==v)
                  for v in sorted(set(x[d] for x in f))) for d in range(3)]
    needed=set(it.chain(*groups))|{(i,) for i in range(9)}
    if full:
        needed=set(g for n in range(1,5) for g in it.combinations(range(9),n))
    table=log_table(b,w,needed)
    denom=sum(table[(i,)] for i in range(9))
    values=[sum(table[g] for g in part)-denom for part in groups]
    error=max(abs(x-y) for x,y in zip(values,expected["values"]))
    assert error<1e-10
    if full:
        counts=[0,0]
        cut=max(values)-1e-12
        for p in it.permutations(range(9)):
            if any(sum(table[tuple(sorted(p[i] for i in g))] for g in part)-denom>=cut for part in groups):
                counts[0]+=1
                counts[1]+=all(i%2==0 for i in p[::2])
        assert counts==expected["counts"]
    return error


if __name__=="__main__":
    start=perf_counter()
    _,b,w=read()
    f,bb,ww=inputs()
    assert b==bb and w==ww
    engine=LR(f)
    ctrl=Engine(f)
    data=json.loads((OUT/"primary.json").read_text())
    for k,v in enumerate(data["plants"]):
        check=ctrl.test(distances(draw(f,b,k%3,k),w))
        assert check["counts"][:2]==[v["all"]["num"],v["side"]["num"]]
    err,count=tiny(engine)
    out={"tiny_error":err,"gap_checks":count}
    out["eye_error"]=replay(f,b,w,json.loads((OUT/"lr.json").read_text())["eye"],True)
    cases=[draw(f,b,k%3,k,"ceiling") for k in range(6)]+[independent(b,k) for k in range(3)]
    out["control_error"]=max(replay(f,x,w,dict(values=engine.evaluate(x,w,3)),False) for x in cases)
    out["seconds"]=perf_counter()-start
    print(out)
    (OUT/"check_lr.json").write_text(json.dumps(out,indent=2)+"\n")
