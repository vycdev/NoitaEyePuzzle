"""Recompute the aggregate tail without simulation."""
import json,time
from collections import Counter
from fractions import Fraction
import source as s
from audit import exact_tail
from run import write

start=time.monotonic()
rows=json.loads((s.OUT/'direct.json').read_text())['rows']
laws=[]
scores=Counter()
expected=observed=Fraction()
for r in rows:
    a,b=r['margin'],r['final']
    freq={int(k):v for k,v in r['contiguous'].items()}
    assert b['false'] in freq
    mu=Fraction(sum(x*w for x,w in freq.items()),sum(freq.values()))
    scores['variable']+=int(len(freq)>1)
    scores['better' if b['false']<mu else 'equal' if b['false']==mu else 'worse']+=1
    expected+=Fraction(a['false'],a['pairs'])-mu/b['pairs']
    observed+=Fraction(a['false'],a['pairs'])-Fraction(b['false'],b['pairs'])
    laws.append((freq,b['pairs'],b['false']))
result=dict(n=len(rows),scores=scores,observed=float(observed/len(rows)),expected=float(expected/len(rows)),
            tail=exact_tail(laws),seconds=time.monotonic()-start)
print(result)
write('direct_tail.json',result)
