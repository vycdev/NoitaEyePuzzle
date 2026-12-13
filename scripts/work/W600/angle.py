"""Follow-up J. Exact interval sweep and joint dominance."""
from collections import Counter
from fractions import Fraction
import hashlib
import math
import time
from joint import build,p


def scan(rows,sign):
    jumps = Counter()
    wins = 0
    for d,g,n in rows:
        y = sign*g+2*n
        if d:
            wins += d<0
            jumps[Fraction(-y,d)] += 1 if d>0 else -1
        else:
            wins += y>0
    best = wins
    # At a breakpoint, all changing events are strict losses. Either
    # neighboring interval does at least as well. Group ties before stepping.
    for t in sorted(jumps):
        wins += jumps[t]
        best = max(wins,best)
    return best


def summarize(rows):
    n = len(rows)
    totals = [scan(rows,s) for s in (1,-1)]
    losses = sum(d<=0 and g<-2*k for d,g,k in rows)
    return dict(maxima=totals,losses=losses,
                upper=max(totals)/n+2*math.sqrt(math.log(1600)/(2*n)),
                lower=losses/n-math.sqrt(math.log(200)/(2*n)))


if __name__=='__main__':
    t = time.monotonic()
    v = p.source()
    score = build(p.train()[1])
    rows = [[],[]]
    digest = hashlib.sha256()
    for i in range(16384):
        rng = p.seed('angle',i)
        _,cuts = p.draw(v,rng)
        n = 1000-sum(max(0,len(z)-3) for w,a,b in cuts for z in w)
        packets = [[w for w,a,b in cuts],p.j.permute(cuts,rng),p.pairs(cuts,rng)]
        values = list(map(score,packets))
        digest.update(str((n,values)).encode())
        (d,g),*others = values
        for a,(x,y) in enumerate(others):
            rows[a].append((d-x,g-y,n))
    result = dict(arms=list(map(summarize,rows)),digest=digest.hexdigest(),seconds=time.monotonic()-t)
    print(result)
    p.save('angle',result)
