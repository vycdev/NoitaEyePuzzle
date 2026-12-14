"""Unique-path sensitivity. Changes only diagnostics, never the W647 decision."""
from collections import Counter, defaultdict
from statistics import mean, pvariance, stdev
from math import sqrt
import time
from trial import old, rng, save, score, euler, erase
from precision import ordinary
from power647 import read, probabilities, cdf
from joint import shortest_mass
from ceiling import minimum


def summary(rows,refs):
    d = defaultdict(list)
    for i,k,u,v,a,q,b in rows:
        t = u+v
        full,omit = refs[1-i%2]
        p = probabilities(full(u+a),q,199)
        r = probabilities(omit(a),q,199)
        for key,z in dict(unique=k,U=u,V=v,T=t,minimum=u+a,gain=v-a,
                          M=p[0],M_omit=r[0],joint=p[2],joint_omit=r[2],
                          difference=r[2]-p[2],conditional=(t-b)**2/2).items():
            d[key].append(z)
    stats = {k:mean(a) for k,a in d.items()}
    for key in ('U','V','T'):
        stats['var'+key] = pvariance(d[key])
    stats['cov'] = (stats['varT']-stats['varU']-stats['varV'])/2
    stats['n'] = len(rows)
    if len(rows)>1:
        stats['conditional_se'] = stdev(d['conditional'])/sqrt(len(rows))
    return stats


def main():
    start = time.monotonic()
    x,mask,runs = old.load()
    rows = []
    hist = Counter()
    by_count = defaultdict(list)
    for i in range(19999):
        y = ordinary(x,mask,rng('precision',i))
        g = rng('twin',i)
        k = u = v = a = b = 0
        q = 1.
        for p,l,r in runs:
            s = y[p][l:r]
            t = score(s)
            m,unique = minimum(s)
            twin = euler(old.EulerSampler(s),g)
            b += score(twin)
            if unique:
                assert erase(s)==erase(twin)
                k += 1
                u += t
            else:
                size,num,den = shortest_mass(s)
                assert size==m
                q *= num/den
                v += t
                a += m
        row = (i,k,u,v,a,q,b)
        rows.append(row)
        by_count[k].append(row)
        hist[k,u] += 1
        if (i+1)%5000==0:
            print(i+1,time.monotonic()-start,flush=True)
    assert hist=={(k,u):n for k,u,n in read('floors')['fixed']}
    refs = [(cdf(Counter(u+v for i,k,u,v,a,q,b in rows if i%2==z)),
             cdf(Counter(v for i,k,u,v,a,q,b in rows if i%2==z))) for z in range(2)]
    out = dict(all=summary(rows,refs),by_count={k:summary(h,refs) for k,h in by_count.items()},
               seconds=time.monotonic()-start)
    print(out['all'])
    save('unique',out)


if __name__ == '__main__':
    main()
