"""Exact spacing distribution for a supplied class, conditional on segment counts."""
import json
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from math import comb
from source import L, MASK, OUT
from check import expected, load_cases
import math

FULL = [[(0,n)] for n in L]
POST = [[(24,n)] for n in L]

def C(n,k):
    return comb(n,k) if n>=k>=0 else 0

@lru_cache(None)
def law(n,k):
    # k-1 interior spaces, two edges, n-k free blanks. Specify j successes.
    if k<=1:
        return (comb(n,k),)
    m = [comb(k-1,j)*sum((-1)**u*comb(j,u)*C(n-2*j-7*u,k) for u in range(j+1))
         for j in range(k)]
    a = tuple(sum((-1)**(j-i)*comb(j,i)*m[j] for j in range(i,k)) for i in range(k))
    assert min(a)>=0 and sum(a)==C(n,k)
    assert Fraction(sum(i*z for i,z in enumerate(a)),sum(a))==expected(n,k)
    return a

def convolve(a,b):
    if len(b)==1:
        return a  # cancels from probability
    z = [0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b):
                z[i+j]+=x*y
    return z

def calc(hits,mask):
    hist = Counter()
    dist = [1]
    exp = 0.
    st = []
    for row,runs in zip(hits,mask):
        for l,r in runs:
            x = [i for i in row if l<=i<r]
            k = len(x)
            hist.update(j-i for i,j in zip(x,x[1:]))
            exp += float(expected(r-l,k))
            dist = convolve(dist,law(r-l,k))
            st.append((r-l,k))
    g = sum(hist.values())
    b = sum(hist[d] for d in range(3,10))
    return dict(g=g,b=b,e=exp,p=sum(dist[b:])/sum(dist),hist=hist,st=st)

def positions(packet,cls):
    return [[i for i,x in enumerate(row) if x in cls] for row in packet]

def measurements(hits):
    for frame,mask in zip(('A','post','full','all'),(MASK,POST,FULL,FULL)):
        start = 0 if frame=='all' else 4
        fit = sum(max(0,sum(i<=x<j for x in row)-1)
                  for row,runs in zip(hits[:start],mask[:start]) for i,j in runs)
        test = calc(hits[start:],mask[start:])
        yield frame,fit,test

def aggregate(rows):
    a = Counter()
    h = Counter()
    for fit,z in rows:
        a['n']+=1
        a['train']+=fit>=6
        a['held']+=z['g']>=10
        a['both']+=fit>=6 and z['g']>=10
        a['positive']+=z['b']>z['e']
        sig = z['p']<=.05 and z['b']>z['e']
        a['sig']+=sig
        a['strict']+=sig and fit>=6 and z['g']>=10
        for key in 'gbe':
            a[key]+=z[key]
        h.update(z['hist'])
    return dict(**a,hist=[h[i] for i in range(1,13)]+[sum(v for k,v in h.items() if k>12)])

def exhaustive():
    for n in range(1,14):
        for k in range(n+1):
            c = Counter(sum(3<=j-i<=9 for i,j in zip(x,x[1:])) for x in combinations(range(n),k))
            assert tuple(c[i] for i in range(max(k,1)))==law(n,k)

def run():
    exhaustive()
    keys = json.loads((OUT/'cases.json').read_text())
    tab = defaultdict(list)
    for (arm,i),(packet,mask,n) in load_cases('plants').items():
        cls = keys[arm[:2]]['cases'][i]['reserved']
        for frame,g,z in measurements(positions(packet,cls)):
            tab[arm+'_'+frame].append((g,z))
    res = {k:aggregate(v) for k,v in tab.items()}
    for k,a in res.items():
        print(k,*(a[x] for x in 'train held both sig strict g b'.split()),round(a['e'],2))
    (OUT/'oracle.json').write_text(json.dumps(res,indent=2)+'\n')

if __name__=='__main__':
    run()
