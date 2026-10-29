from collections import Counter
from fractions import Fraction
from itertools import combinations
from inference_310 import FIELDS, ranks, test
checks=0
for f in FIELDS:
    for n in range(2,7):
        for k in range(n+1):
            rows=[{'language':lang,'onset':i<k,**{g:(i%3 if g in FIELDS[6:] else i%2) for g in FIELDS}} for lang in ('en','fi') for i in range(n)]
            vals=[r[f] for r in rows[:n]]
            if f in FIELDS[6:]:vals=ranks(vals)
            d=Counter(sum(vals[i] for i in c) for c in combinations(range(n),k))
            expect=Fraction(2*k*sum(vals),n);obs=2*sum(vals[:k])
            brute=Fraction(sum(a*b for x,a in d.items() for y,b in d.items() if abs(x+y-expect)>=abs(obs-expect)),sum(d.values())**2)
            assert test(rows,f)==brute
            checks+=1
print(f'{checks} centered-tail comparisons pass')
