"""Row start sensitivity under synchronized phase search and varying rarity."""
import math, json, time
from fractions import Fraction
from collections import Counter
import screen as sc
import replay
from conditional import convolve


def weights(d,frac):
    bottom = sorted(sc.K,key=lambda v:(d[v],v))[:9]
    c = d[bottom[-1]]
    mass = Fraction(9-sum(d[v]<c for v in sc.K),sum(d[v]==c for v in sc.K))
    if frac:
        return [mass if d[v]==c else int(d[v]<c) for v in sc.K]
    return [int(v in bottom) for v in sc.K]


def setup(X,G,cut,frac):
    D = sc.refs([x[cut:] for x in X])
    W = [weights(d,frac) for d in D]
    scale = math.lcm(*(z.denominator for w in W for z in w))
    T,sites = [],[]
    for name,x,d,g,w in zip(sc.NAMES,X,D,G,W):
        h = sc.roles(g)[0]
        n = len(x)-24
        val = [int(w[v]*scale) for v in x]
        T.append([sum(val[24+(j-24+s)%n] for j in h) for s in range(n)])
        for j in h:
            v = x[j]
            sites.append(dict(panel=name,j=j,v=v,count=d[v],lo=1+sum(d[u]<d[v] for u in sc.K),
                              hi=sum(d[u]<=d[v] for u in sc.K),weight=float(w[v]),
                              expected=sum(val[24:])/scale/n))
    mu = sum(sum(t)/len(t) for t in T)
    sd = math.sqrt(sum(sum(v*v for v in t)/len(t)-(sum(t)/len(t))**2 for t in T))
    obs = [sum(t[k] for t in T) for k in range(26)]
    # Independent phase-zero law using right-to-left traversal and negative shifts.
    Y,H,_ = replay.inputs()
    dist = {0:1}
    for i,y in enumerate(Y):
        other = [v for j,x in enumerate(Y) if i!=j for v in x[cut:]]
        freq = [other.count(v) for v in sc.K]
        vals = []
        for v in reversed(y[24:]):
            a = sum(z<freq[v] for z in freq)
            b = freq.count(freq[v])
            vals.append(scale*min(b,max(9-a,0))//b if frac else
                        scale*int(a+freq[:v].count(freq[v])<9))
        tab = [sum(vals[(len(y)-a-1-s)%len(vals)] for a,b in H[0][i]) for s in range(len(vals))]
        assert tab==T[i]
        dist = convolve(dist,Counter(tab))
    p = sum(n for v,n in dist.items() if v>=obs[0])/sum(dist.values())
    def omit(key):
        return {k:[sum(row[col] for row in sites if row[key]!=k)
                   for col in ('weight','expected')] for k in sorted({s[key] for s in sites})}
    info = dict(sites=sites,scale=scale,mean=mu/scale,sd=sd/scale,obs=[v/scale for v in obs],
                z=[(v-mu)/sd for v in obs],exact=p,omit_panel=omit('panel'),omit_clock=omit('j'))
    return info,T,mu,sd


def main():
    start = time.perf_counter()
    X,sets,chart = sc.load()
    specs = [setup(X,sets[0],cut,frac) for cut in (0,24) for frac in (False,True)]
    r = sc.rng('head-max')
    B = 99999
    hits = [1]*4
    raw = [1]*4
    pre = []
    for info,T,mu,sd in specs:
        pre.append(([[t[i:i+26] for i in range(len(t)-25)] for t in
                    [t+t[:25] for t in T]],mu,sd,sum(t[0] for t in T)))
    for _ in range(B):
        shifts = [r.randrange(len(x)-24) for x in X]
        best = -math.inf
        for j,(A,mu,sd,threshold) in enumerate(pre):
            values = list(map(sum,zip(*(a[s] for a,s in zip(A,shifts)))))
            raw[j]+=values[0]>=threshold
            best = max(best,(max(values)-mu)/sd)
        for j,(info,*_) in enumerate(specs):
            hits[j]+=best>=info['z'][0]-1e-12
    data = []
    for j,(info,*_) in enumerate(specs):
        info.update(raw=raw[j]/(B+1),adjusted=hits[j]/(B+1))
        assert abs(info['raw']-info['exact'])<.01
        for site in info['sites']:
            site['glyph'] = chart[site['v']]
        print(j,info['obs'][0],info['mean'],info['z'][0],info['exact'],info['raw'],
              info['adjusted'],info['omit_clock'])
        data.append(info)
    sec = time.perf_counter()-start
    print(sec)
    (sc.OUT/'heads.json').write_text(json.dumps(dict(rows=data,seconds=sec))+'\n')

if __name__=='__main__':
    main()
