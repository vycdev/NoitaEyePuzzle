"""One-sided tolerance limit and deterministic calibration-start convolution."""
from fractions import Fraction
from functools import lru_cache
import itertools
import json
import math
import time
from joins import OUT, LENGTHS, books_and_tables, sample, permute, base, write, running
from train578 import training
from contrast578 import judge
from integrate import bounds

N = 131072
RANK = (903*N+999)//1000
SCALE = 10**12
UNIT = SCALE//100
PAD = SCALE//10**7


def tail_bound():
    # Binomial(n,.9) successive probability ratios decrease beyond the mode.
    first = Fraction(math.comb(N,RANK)*9**RANK,10**N)
    ratio = Fraction(9*(N-RANK),RANK+1)
    upper = first/(1-ratio)
    assert upper<Fraction(1,1000)
    return float(upper)


def small_checks():
    for m in range(2,7):
        vals = [[(j-2)*UNIT+(i-2)*PAD for j in range(5)] for i in range(m)]
        for t in (-UNIT,0,UNIT):
            lo,hi,n = bounds(vals,t,UNIT,PAD)
            observed = sum(sum(x)<=t for x in itertools.product(*vals))
            assert lo<=observed<=hi and n==5**m


def cdf(book,pos,neg,cut):
    @lru_cache(maxsize=None)
    def fixed(q):
        return round(SCALE*(running.term(q,29,pos)-running.term(q,29,neg)-cut))
    results = {}
    for r in range(17,26):
        v = book[r]
        terms = [fixed(q) if any(j in v.boundaries for j in (i+1,i+2,i+3)) else 0
                 for i,q in enumerate(base.quads(base.ranks(v.text)))]
        prefix = list(itertools.accumulate(terms,initial=0))
        values = [[b-a for a,b in zip(prefix,prefix[n-3:])] for n in LENGTHS]
        lo,hi,total = bounds(values,0,UNIT,PAD)
        assert 0<=lo<=hi<=total==math.prod(len(v.text)-n+1 for n in LENGTHS)
        results[r] = [lo,hi,total]
    return results


def main():
    t = time.monotonic()
    tail = tail_bound()
    small_checks()
    books,pool = books_and_tables()
    _,pos,neg = training(books,pool)
    score = judge("FI",pos,neg)
    samples = []
    for i in range(N):
        g,r,x,cuts = sample(books["FI"],"FI","tolerance",i)
        samples.append(score(permute(cuts,g)))
    low = sorted(samples)[RANK-1]
    print("order statistic",low,time.monotonic()-t,flush=True)
    stats = cdf(books["FI"],pos["FI"],neg["FI"],low)
    probs = [sum(Fraction(row[k],row[2]) for row in stats.values())/9 for k in (0,1)]
    other = json.loads((OUT/"stability.json").read_text())
    high = other["FI"]["inner"]["hi"]
    assert low<high
    q = other["FI"]["inner"]["cal_counts"][1]/other["n"]-other["epsilon"]
    # Rational binomial probabilities. Use a smaller high-end CDF for safety.
    q = Fraction(math.floor(q*10**10)-1,10**10)
    p = Fraction(math.ceil(probs[1]*10**10),10**10)
    def cumulative(rate,m):
        return sum(math.comb(256,j)*rate**j*(1-rate)**(256-j) for j in range(m+1))
    upper_fail = cumulative(q,26)
    good = cumulative(p,25)-upper_fail
    report = dict(tail_upper=tail,rank=RANK,n=N,low=low,high=high,starts=stats,
                  cdf=list(map(float,probs)),high_fail=float(upper_fail),
                  pass_lower=float(good),robust=good>Fraction(95,100),seconds=time.monotonic()-t)
    write("tolerance.json",report)
    print(report["cdf"],report["pass_lower"],report["seconds"])


if __name__=="__main__":
    main()
