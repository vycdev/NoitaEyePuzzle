"""Small exact regression for pooled threshold, ties, subset mixing and powers."""
from power import *
from fractions import Fraction as F


def verify():
    ref = load('banks')
    m = ref['medians']
    # Two-point panel laws with ties at the reference median.
    h = [{x-110:1,x:4} for x in m]
    reference = sum(p['total'] for p in load('eyes')['panels'].values())
    for k in (0,)+K:
        rows = model(h,ref,k)
        for count,actual in rows.items():
            laws = [64]*count+[(k or 1)]*(9-count)
            probs = Counter({0:F(1)})
            for d in laws:
                q = F(4,5)**d
                new = Counter()
                for w,p in probs.items():
                    new[w]+=p*q
                    new[w+1]+=p*(1-q)
                probs = new
            expected = Counter()
            for wins,p in probs.items():
                total = sum(m)-110*wins
                if total>=reference:expected['deep']+=p
                if wins>=7:expected['breadth']+=p
                if total<=ref['top']:
                    expected['tails']+=p
                    if wins>=7:expected['both']+=p
            for key,v in actual.items():
                assert abs(float(expected[key])-v)<1e-12
    pooled = conditional(h,m)
    assert pooled['all']['upper']==float(F(4,5)**9) and pooled['all']['p']==1
    print('Exact two-point checks passed')

if __name__=='__main__':verify()
