"""Shared literal declarations ONLY; C independently expands them elsewhere."""
from itertools import product
CELLS=((5,3),(83,27),(83,30))
NAMES=('id','cube')
PRIORS=('uniform','tied','distinct')
LAWS=('ADD','SWAP')
NATIVE=((),(0,),(1,),(2,),(0,1),(0,2))
def catalogue(small=False, only=None):
    out=[]
    for n,a in CELLS[:1] if small else CELLS:
        words=NATIVE if small or n!=5 else tuple(w for k in range(4) for w in product(range(3),repeat=k))
        for name,prior,law in product(NAMES,PRIORS,LAWS):
            if only=='uniform' and prior!='uniform': continue
            if only=='tied' and prior!='tied': continue
            if only=='named' and name!='cube': continue
            ws=tuple(w for w in words if only!='epsilon' or not w)
            if only=='empty':ws=()
            if only=='unchanged': ws=tuple(w for w in words if w==(0,))
            out.append(dict(n=n,a=a,name=name,prior=prior,law=law,words=[list(w) for w in ws]))
    return out
def cid(c): return f"{c['n']}.{c['a']}.{c['name']}.{c['prior']}.{c['law']}"
def rid(c,w): return cid(c)+'/'+(','.join(map(str,w)) if w else 'e')
