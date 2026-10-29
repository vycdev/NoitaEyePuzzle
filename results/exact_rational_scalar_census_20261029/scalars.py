"""Exact scalar statistics on synthetic packets. None denotes an empty denominator."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
OPENING=(24,24,24,5,9,5,20,20,20)

def flatness(values, alphabet=83):
    c=Counter(values); n=sum(c.values())
    if any(not isinstance(x,int) or x<0 or x>=alphabet for x in c): raise ValueError('label outside alphabet')
    return Fraction(alphabet*sum(x*x for x in c.values())-n*n,n) if n else None

def masked(packet, masks=OPENING):
    if len(packet)!=len(masks) or any(not isinstance(x,int) or x<0 for x in masks): raise ValueError('invalid masks')
    return [s[min(k,len(s)):] for s,k in zip(packet,masks)]

def b(packet, masks=OPENING, alphabet=83):
    return flatness((x for s in masked(packet,masks) for x in s),alphabet)

def c6(packet, masks=OPENING, alphabet=83):
    bodies=masked(packet,masks); hist=[Counter(s) for s in bodies]; ns=[len(s) for s in bodies]; n=sum(ns)
    if not n:return None
    if any(not isinstance(x,int) or x<0 or x>=alphabet for c in hist for x in c):raise ValueError('label outside alphabet')
    # 2B/N times [sum pair dot-products - sum pair length-products/B].
    dots=sum(sum(v*hist[j].get(a,0) for a,v in hist[i].items()) for i,j in combinations(range(len(hist)),2))
    return Fraction(2*(alphabet*dots-sum(ns[i]*ns[j] for i,j in combinations(range(len(ns)),2))),n)

def s2(packet):
    count=opportunities=0
    for a,b in combinations(packet,2):
        end=min(len(a),len(b)); d=next((i for i in range(end) if a[i]!=b[i]),end)
        if d==0 or d==end:continue
        for k in range(1,min(32,end-d-1)+1):
            opportunities+=1;count+=a[d+k]==b[d+k]
    return count,opportunities

def direct_c6(packet,masks=OPENING,alphabet=83):
    bodies=masked(packet,masks); hs=[Counter(s) for s in bodies]; ns=list(map(len,bodies)); n=sum(ns)
    if not n:return None
    return Fraction(alphabet,n)*sum((2*(Fraction(hs[i][a])-Fraction(ns[i],alphabet))*(Fraction(hs[j][a])-Fraction(ns[j],alphabet)) for i,j in combinations(range(len(hs)),2) for a in range(alphabet)),Fraction())
