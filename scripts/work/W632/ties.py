"""Audit exact likelihoods for the sealed coefficient pair only."""
from fractions import Fraction
from itertools import groupby
import math
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import ticket
from physical import rebuild

g,counts,tables = ticket.check()
seal = g.read(ticket.OUT/'seal.json')
assert ticket.pin(ticket.OUT/'sealed.json')==seal['output']
out = g.read(ticket.OUT/'sealed.json')
assert out['offer'] is None
pair, = {tuple(k[:2]) for k in out['winners']}
heads = [k[2] for k in out['winners']]
wire,_,_ = rebuild()
assert g.digest(g.dumps(wire))==g.read(ticket.OUT/'start.json')['wire']
abc = g.running.ABC
tails = [bytes(b[1:]) for b in g.audit.invert(wire,(*pair,0))]
print('All tied initials:', ''.join(abc[h] for h in heads))
def longest(b,n):
    return max((len(list(group)) for valid,group in groupby(b,lambda x:x<n) if valid),default=0)

runs = []
for name,b in zip(ticket.NAMES,tails):
    print(name, ''.join(abc[x] for x in b))
    runs.append([longest(bytes([heads[0]])+b,n) for n in (29,30)])
assert all(h<29 for h in heads)
stats = {}
for lang,(n,freq,ctx) in tables.items():
    def prob(q):
        return Fraction(1+freq[q],n+ctx[q[:3]]) if max(q)<n else Fraction(1,10**9)
    fixed = [prob(b[i:i+4]) for b in tails for i in range(len(b)-3)]
    def opening(h):
        return [prob(bytes([h])+b[:3]) for b in tails]
    def score(h):
        return math.fsum(math.log(float(v)) for v in fixed+opening(h))/1000
    products = [math.prod(opening(h)) for h in range(29)]
    scores = [score(h) for h in range(29)]
    hits = [h for h,s in enumerate(scores) if s==out['best']]
    if hits:
        assert hits==heads
        target = products[heads[0]]
        assert all(v==target if h in heads else v<target for h,v in enumerate(products))
    else:
        assert max(scores)<out['best']
    stats[lang] = dict(tied=hits,opening_eligible=[i for i,b in enumerate(tails) if max(b[:3])<n],
                       penalties=(fixed+opening(heads[0])).count(Fraction(1,10**9)),
                       opening_factors=[str(p) for p in opening(heads[0])],
                       opening_products=list(map(str,products)),score=scores[heads[0]])
    print(lang,{k:v for k,v in stats[lang].items() if k!='opening_products'})
print('longest',runs)
g.write(ticket.OUT/'ties.json',dict(utc=g.utc(),seal=ticket.pin(ticket.OUT/'seal.json'),
          runs=runs,stats=stats))
