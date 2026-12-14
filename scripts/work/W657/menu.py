"""Enumerate the six independent overlap counts and repeat every selection."""
from collections import Counter
import itertools
import json
from math import isqrt,prod,sqrt
from time import monotonic
from screen657 import OUT, Test, rng
from exact import convolve


def tails(hist):
    out = {}
    acc = 0
    for v in sorted(hist,reverse=True):
        acc += hist[v]
        out[v] = acc
    return out


class Menu:
    def __init__(self,test):
        self.panels = test.active
        data = json.loads((OUT/'exact.json').read_text())
        self.h = [{isqrt(int(k)):v for k,v in data[p]['hist'].items()} for p in self.panels]
        self.den = prod(sum(h.values()) for h in self.h)
        self.w = []
        self.margins = []
        for h in self.h:
            n = sum(h.values())
            mean = sum(k*v for k,v in h.items())/n
            sd = sqrt(sum((k-mean)**2*v for k,v in h.items())/n)
            self.w.append(round(1e6/sd))
            self.margins.append({k:-v*(self.den//n) for k,v in tails(h).items()})
        hist = [Counter() for _ in range(4)]
        self.rows = []
        for x in itertools.product(*self.h):
            mass = prod(h[i] for i,h in zip(x,self.h))
            values = self.stats(x)
            for d,z in zip(hist,values):
                d[z] += mass
            self.rows.append((mass,values,x[2]))
        assert self.panels[2]=='E3' and len(self.rows)==272160
        for j in (0,1):
            assert convolve([{k**(2-j):v for k,v in h.items()} for h in self.h])==hist[j]
        self.tail = [tails(h) for h in hist]
        low = Counter()
        for mass,values,_ in self.rows:
            low[-min(self.ps(values))] += mass
        self.cdf = tails(low)
        assert max(self.cdf.values())==self.den
        self.threshold = max(-k for k,v in self.cdf.items() if v*20<=self.den)

    def stats(self,x):
        return (sum(v*v for v in x),sum(x),sum(i*w for i,w in zip(x,self.w)),
                max(t[i] for i,t in zip(x,self.margins)))

    def ps(self,stats):
        return [t[v] for t,v in zip(self.tail,stats)]

    def surprise(self,terms):
        return min(self.ps(self.stats(tuple(isqrt(terms[p]) for p in self.panels))))

    def evaluate(self,terms):
        stats = self.stats(tuple(isqrt(terms[p]) for p in self.panels))
        ps = self.ps(stats)
        holm = [0]*4
        mx = 0
        for j,i in enumerate(sorted(range(4),key=ps.__getitem__)):
            mx = max(mx,min(1,(4-j)*ps[i]/self.den))
            holm[i] = mx
        return dict(values=[*stats[:3],-stats[3]/self.den],
                    p=[v/self.den for v in ps],holm=holm,adjusted=self.cdf[-min(ps)]/self.den)

    def power(self):
        # Aggregate null masses by the sufficient statistics for all three tilts.
        bins = [Counter() for _ in range(6)]
        for mass,stats,e3 in self.rows:
            ps = self.ps(stats)
            t = (stats[1],e3,stats[1]-e3)
            for d,hit in zip(bins,[*(v*20<=self.den for v in ps),min(ps)<=self.threshold,True]):
                if hit:
                    d[t] += mass
        out = {}
        for j,name in enumerate(['all','E3','others']):
            rows = {}
            for r in (1,2,4,16):
                sums = [sum(n*r**t[j] for t,n in d.items()) for d in bins]
                rows[r] = [v/sums[-1] for v in sums[:-1]]
            out[name] = rows
        return out


def main():
    start = monotonic()
    t = Test()
    m = Menu(t)
    out = dict(weights=m.w,threshold=m.threshold/m.den,power=m.power(),
               exact=m.evaluate(t.tally(t.body)))
    print(out,flush=True)
    old = json.loads((OUT/'screen.json').read_text())
    for arm in ['positive','negative','eyes']:
        rows = []
        for case,row in enumerate([old[arm]] if arm=='eyes' else old[arm]):
            key = m.surprise(row['terms'])
            ge = ties = 0
            counts = Counter()
            for j in range(row['n']):
                packet = t.draw(rng(f'{arm}-{case}-ref',j))
                terms = {}
                for p in t.active:
                    a,b = [set(packet[p][i:k]) for i,k in t.runs[p] if k-i>=5]
                    terms[p] = len(a&b)**2
                counts[str(sum(terms.values()))] += 1
                ref = m.surprise(terms)
                ge += ref<=key
                ties += ref==key
            assert counts==row['hist']
            rows.append(dict(ge=ge,ties=ties,p=(ge+1)/(row['n']+1)))
        out[arm] = rows
        print(arm,sum(v['p']<=.05 for v in rows),rows[0],flush=True)
    out['seconds'] = monotonic()-start
    (OUT/'menu.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__=='__main__':
    main()
