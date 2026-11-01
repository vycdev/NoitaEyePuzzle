"""Shared literal recipes and schema, not a shared physical implementation."""
from fractions import Fraction as F
from itertools import product
import json

CELLS=((5,3),(83,27),(83,30))
PRIORS=('uniform','tied','distinct')
LAWS=('ADD','SWAP')
NAMES=(0,1)

def prior(a,kind):
    if kind=='uniform': return [F(1,a)]*a
    if kind=='tied':
        w=[2,1,1]+list(range(4,a+1))
    else: w=list(range(a,0,-1))
    return [F(x,sum(w)) for x in w]

def specs(small=False,kind='distinct',name=0,epsilon=False,unchanged=False):
    out=[]
    for n,a in (((5,3),) if small else CELLS):
        words=([()] if epsilon else [(),(0,),(0,0)] if unchanged else [(),(0,1),(0,2)]) if small else (
            [w for k in range(4) for w in product(range(3),repeat=k)] if n==5
            else [(),(0,),(1,),(2,),(0,1),(0,2)])
        for nm in ((name,) if small else NAMES):
            for law in LAWS:
                for p in ((kind,) if small else PRIORS):
                    for w in words:
                        out.append([n,a,nm,law,p,list(w)])
    return out

def rowid(s): return '|'.join(map(str,s[:5]))+'|'+','.join(map(str,s[5]))
def ratio(x): return str(x.numerator)+'/'+str(x.denominator)
def dumps(x): return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n'
def load_entire(raw):
    def pairs(items):
        d={}
        for k,v in items:
            if k in d: raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=pairs)
