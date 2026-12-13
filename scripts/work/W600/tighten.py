"""Fresh one-cell follow-up I with conservative joint dominance."""
from collections import Counter
import hashlib
import math
import time
from joint import build,p

N = 16384
K = 64
T = .42


def trial(i,v,score):
    rng = p.seed('tighten',i)
    _,cuts = p.draw(v,rng)
    vals = [score([w for w,a,b in cuts])]
    vals.extend(score(p.j.permute(cuts,rng)) for _ in range(K))
    size = 1000-sum(max(0,len(z)-3) for w,a,b in cuts for z in w)
    d,g = vals[0]
    return sum(a>=d and b>g+2*size for a,b in vals[1:]),str(vals)


if __name__=='__main__':
    t = time.monotonic()
    v = p.source()
    score = build(p.train()[1])
    counts = []
    hashes = []
    for k in range(N//1024):
        h = hashlib.sha256()
        for i in range(k*1024,(k+1)*1024):
            hits,vals = trial(i,v,score)
            h.update(vals.encode())
            counts.append(hits)
        hashes.append(h.hexdigest())
        p.save('tight'+str(k),[hashes[-1],counts[-1024:]])
        print(k,time.monotonic()-t,flush=True)
    margin = T*math.sqrt(math.log(100)/(2*N))
    mean = math.fsum(min(T,n/K) for n in counts)/N
    report = dict(n=N,k=K,histogram=Counter(counts),margin=margin,mean=mean,
                  bound=mean-.2*T-margin,seconds=time.monotonic()-t)
    print(report)
    p.save('tighten',report)
