"""Known-digit upper bounds and integrated sharing statistic."""
import ctypes as C
import math
from time import perf_counter
from follow import ROOT, OUT, inputs, seed, draw, packet, summary, json

GRID=(.25,.5,1,2,3,4,6,8,10,12)
# 3/162 contracts each transition. Min stationary mass 164/26814.
# Even allowing 18 gaps and rounding, a 1e-10 log LR cushion dominates.
CUSHION=1e-10


def independent(b,k):
    rng=seed("independent",k)
    pools=[list(range(83))+sorted(rng.sample(range(83),41))*2 for _ in b]
    out=[]
    for row,pool in zip(b,pools):
        y=row[:24]
        while len(y)<len(row):
            a=rng.choice(pool)
            if a!=y[-1]:
                y.append(a)
        out.append(y)
    return out


def ratios(b,w):
    out=[]
    for x,u in zip(b,w):
        v=[1.]*83
        prev=23
        for t in u[0]+u[1]:
            v[x[t]]*=3.
            if t==prev+1:
                assert x[t]!=x[prev]
                v[x[prev]]*=164/162
            else:
                assert t-prev>=26
                v[x[t]]*=162/164
            prev=t
        out.extend(v)
    return (C.c_double*len(out))(*out)


class LR:
    def __init__(self,f):
        self.lib=C.CDLL(str(ROOT/"generated/work_W476/likelihood.dylib"))
        self.lib.evaluate_lr.restype=None
        self.lib.coefficient.restype=C.c_double
        n=self.lib.init((C.c_int*27)(*(x for row in f for x in row[:3])))
        assert n==255

    def evaluate(self,b,w,mode=-1):
        v=(C.c_double*3)()
        t=(C.c_int*2)()
        self.lib.evaluate_lr(ratios(b,w),mode,v,t)
        assert all(map(math.isfinite,v))
        if mode<0:
            return dict(values=list(v), counts=list(t))
        if mode==3:
            return list(v)
        return v[mode]


def bounds(alt,null):
    margin=math.sqrt(math.log(30/.01)/(2*len(alt)))
    rows=[]
    for t in GRID:
        excess=sum(max(0,1-t*math.exp(-x-CUSHION)) for x in alt)/len(alt)
        rows.append(dict(t=t,excess=excess,upper=.05*t+excess+margin))
    return dict(bound=min(x["upper"] for x in rows),margin=margin,grid=rows,
                overlap_alt=sum(min(1,math.exp(-x)) for x in alt)/len(alt),
                overlap_null=sum(min(1,math.exp(x)) for x in null)/len(null),
                hits_alt=[sum(x>math.log(t) for x in alt) for t in GRID],
                hits_null=[sum(x>math.log(t) for x in null) for t in GRID])


def main():
    start=perf_counter()
    f,b,w=inputs()
    engine=LR(f)
    eye=engine.evaluate(b,w)
    print(eye,flush=True)
    out={"eye":eye}
    null=[engine.evaluate(independent(b,k),w,3) for k in range(1024)]
    out["oracle"]=[]
    for d in range(3):
        alt=[engine.evaluate(draw(f,b,d,3*j+d,"ceiling"),w,d) for j in range(4096)]
        a=bounds(alt,[x[d] for x in null])
        out["oracle"].append(a)
        print(d,a["bound"],a["overlap_alt"],a["overlap_null"],flush=True)
    for arm in ("stable3","uniform","common","independent"):
        rows=[]
        for k in range(768 if arm=="stable3" else 256):
            x=independent(b,k) if arm=="independent" else packet(f,b,arm,k)
            rows.append(engine.evaluate(x,w))
        out[arm]=[summary(rows[d::3] if d is not None else rows,d,.05)
                  for d in (range(3) if arm=="stable3" else [None])]
        print(arm,[v['both'] for v in out[arm]],flush=True)
    out["seconds"]=perf_counter()-start
    (OUT/"lr.json").write_text(json.dumps(out,indent=2)+"\n")


if __name__=="__main__":
    main()
