"""Privileged FI word-trigram comparison under the two independent conditional laws."""
from collections import Counter, defaultdict
from bisect import bisect_left
from itertools import accumulate,product
from math import exp,expm1,fsum,isclose,log1p,sqrt
import json
from design import R,books,rng,save

ALPHA = 1/32


def tally(c,w,clip):
    if not clip:
        return c[w]
    return sum(v for u,v in c.items() if u.startswith(w))


class Trigram:
    def __init__(self,rows):
        self.words = Counter()
        self.ends = Counter()
        self.pair = defaultdict(Counter)
        self.edge = defaultdict(Counter)
        for row in rows:
            a = row.split()
            self.words.update(a)
            self.ends[a[-1]] += 1
            for u,v in zip(a,a[1:]):
                self.pair[u][v] += 1
            for u,v,w in zip(a,a[1:],a[2:]):
                self.edge[u,v][w] += 1
        self.n = sum(self.words.values())
        self.prefix = Counter()
        for w,c in self.words.items():
            for j in range(1,len(w)+1):
                self.prefix[w[:j]] += c

    def prob(self,x):
        # Before word i, fresh represents a restart. pending is the
        # coefficient before the first word of the restart pair, whose
        # *joint* count is charged on the second word. live follows edges.
        words = x.split()
        fresh,pending,live = 1.,0.,0.
        for i,w in enumerate(words):
            e = self.edge.get((words[i-2],words[i-1])) if i>=2 else None
            if not e:
                fresh += live
                live = 0.
            last = i==len(words)-1
            clip = last and x[-1]!=' '
            a = live*tally(e,w,clip)/sum(e.values()) if live else 0.
            b = pending*tally(self.pair[words[i-1]],w,clip)/self.n if pending else 0.
            if last:
                c = self.prefix[w] if clip else self.words[w]
                return a+b+fresh*c/self.n
            fresh,pending,live = fresh*self.ends[w]/self.n,fresh,a+b

    def backward(self,x):
        w = x.split()
        n = len(w)
        restart = [0.]*(n+1)
        active = [0.]*(n+1)
        active[n] = restart[n] = 1.
        clip = not x.endswith(' ')
        for i in reversed(range(n)):
            if i==n-1:
                restart[i] = tally(self.words,w[i],clip)/self.n
            else:
                second = tally(self.pair[w[i]],w[i+1],clip and i==n-2)
                restart[i] = (self.ends[w[i]]*restart[i+1]+second*active[i+2])/self.n
            nexts = self.edge.get(tuple(w[i-2:i])) if i>=2 else None
            active[i] = (tally(nexts,w[i],clip and i==n-1)*active[i+1]/sum(nexts.values())
                         if nexts else restart[i])
        return restart[0]


def check_toy():
    rows = ['a ab a a','ab a b','a b ab']
    model = Trigram(rows)
    outcomes = Counter()
    pairs = [s.split()[j:j+2] for s in rows for j in range(len(s.split()))]
    def branch(a,history,mass):
        x = ' '.join(a)
        if len(x)>=9:
            outcomes[x[:9]] += mass
            return
        edges = [s.split()[j:j+3] for s in rows for j in range(len(s.split())-2)
                 if s.split()[j:j+2]==history]
        if edges:
            for t in edges:
                branch(a+[t[-1]],t[1:],mass/len(edges))
        else:
            for p in pairs:
                branch(a+p,p,mass/len(pairs))
    branch([],[],1.)
    assert abs(sum(outcomes.values())-1)<1e-12
    for s,v in outcomes.items():
        assert abs(v-model.prob(s))<1e-12 and abs(v-model.backward(s))<1e-12
    # Tied best and an off-source class, nonuniform P, three slots.
    p = [.5,.25,.25,0.]
    d = [.1,.05,.4,.45]
    exact = defaultdict(float)
    for menu in product(range(4),repeat=3):
        value = max(p[i]/(3*d[i]) for i in menu)
        a,b,c = menu
        if value:
            exact[value] += d[a]*d[b]*d[c]
    groups = distribution(p,d,3)
    assert len(exact)==len(groups)
    for lr,mass in groups:
        assert abs(exact[lr]-mass)<1e-12
    return len(outcomes)


def distribution(p,d,m=100):
    # The highest ratio present is r if no larger one occurs, excluding
    # draws where neither larger nor equal ratios occur.
    buckets = defaultdict(float)
    for a,b in zip(p,d):
        assert b>0
        if a:
            buckets[a/(m*b)] += b
    above = 0.
    out = []
    for r,b in sorted(buckets.items(),reverse=True):
        mass = exp(m*log1p(-above))*(-expm1(m*log1p(-b/(1-above))))
        out.append((r,mass))
        above += b
    return out


def evaluate(spec):
    mix = []
    for weight,p,d in spec:
        mix.extend((lr,weight*mass) for lr,mass in distribution(p,d))
    by_ratio = defaultdict(float)
    for lr, mass in mix:
        by_ratio[lr] += mass
    mix = sorted(by_ratio.items(), reverse=True)
    total = fsum(x for r,x in mix)
    best = fsum(r*x for r,x in mix)
    budget = ALPHA
    used = []
    threshold = 0.
    chance = 1.
    for lr,mass in mix:
        if mass>budget:
            threshold = lr
            chance = budget/mass
            used.append(lr*budget)
            break
        budget -= mass
        used.append(lr*mass)
    capped = fsum(used)
    assert capped<=best+1e-12 and best<=1+1e-12
    return dict(lookup=total,best=best,capped=capped,cut=threshold,boundary=chance)


def simulate(spec,oracle,law):
    r = rng('oracle',law)
    weights = list(accumulate(w for w,p,d in spec))
    tables = [(list(accumulate(p)),list(accumulate(d)),[a/(100*b) for a,b in zip(p,d)])
              for _,p,d in spec]
    hits = full = capped = 0
    n = 100000
    for _ in range(n):
        p,d,rat = tables[bisect_left(weights,r.random())]
        truth = rat[bisect_left(p,r.random())]
        # Draw one candidate from each marginal by its CDF. Outside the
        # combined natural support all decoys have likelihood ratio zero.
        top = truth
        ties = 1
        seen = False
        for h in range(100):
            x = r.random()
            if x<d[-1]:
                seen = True
                if h==99:
                    continue
                q = rat[bisect_left(d,x)]
                if q>top:
                    top,ties = q,1
                elif q==top:
                    ties += 1
        hits += seen
        if truth==top and r.randrange(ties)==0:
            full += 1
            capped += int(top>oracle['cut'] or
                          (top==oracle['cut'] and r.random()<oracle['boundary']))
    results = dict(lookup=hits/n,best=full/n,capped=capped/n)
    for k,v in results.items():
        assert abs(v-oracle[k])<.008
    return results


def main():
    report = dict(toy=check_toy())
    rows = books('FI')[30:]
    starts = [(i,j) for i,s in enumerate(rows)
              for j in range(len(s)-1026) if j==0 or s[j-1]==' ']
    tests = [rng('dependence','FI3','eval',i,'root').choice(starts)[0] for i in range(1024)]
    observed = json.loads((R/'FI3_eval.json').read_text())
    for law in ('Pool','Rune'):
        spec = []
        err = 0.
        ns = []
        for h in ([None] if law=='Pool' else range(20)):
            counts = Counter(rows[i][j:j+1027] for i,j in starts if h is None or h==i)
            model = Trigram(rows if h is None else [rows[h]])
            n = sum(counts.values())
            p = [v/n for v in counts.values()]
            d = []
            for j,x in enumerate(counts):
                v = model.prob(x)
                assert v>0
                if j%40==0:
                    u = model.backward(x)
                    err = max(err,abs(u/v-1))
                    assert isclose(v,u,rel_tol=1e-12)
                d.append(v)
            ns.append(len(d))
            spec.append((n/len(starts),p,d))
        rates = [fsum(d) for w,p,d in spec]
        expected = [rates[h if law=='Rune' else 0] for h in tests]
        mean = 100*fsum(expected)
        sd = sqrt(100*fsum(q*(1-q) for q in expected))
        answer = evaluate(spec)
        sim = simulate(spec,answer,law)
        report[law] = dict(oracle=answer,simulated=sim,replayRelative=err,eligible=len(starts),
                           distinct=ns,single=rates,expectedCopies=mean,sd=sd,
                           observed=observed[law]['copies'])
        print(law,report[law],flush=True)
    save(R/'oracle.json',report)


if __name__=='__main__':
    main()
