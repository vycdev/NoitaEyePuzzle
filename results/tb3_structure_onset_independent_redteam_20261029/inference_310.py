"""Exact conditional association inference, using integer subset polynomials."""
from collections import Counter
from fractions import Fraction
from math import comb
from itertools import combinations
from bisect import bisect_left, bisect_right

FIELDS=('passages','extras','max_offsets','closures','noncommuting','triangle_agreements','b','C6','S2')
def dist_binary(vals,k):
    h=sum(vals); n=len(vals)
    return {x:comb(h,x)*comb(n-h,k-x) for x in range(max(0,k-(n-h)),min(h,k)+1)}

def ranks(vals):
    order=sorted(range(len(vals)),key=vals.__getitem__); out=[0]*len(vals); i=0
    while i<len(vals):
        j=i+1
        while j<len(vals) and vals[order[j]]==vals[order[i]]:j+=1
        for ix in order[i:j]:out[ix]=i+j+1
        i=j
    return out

def dist_rank(vals,k):
    groups=Counter(ranks(vals)); dp=[Counter() for _ in range(k+1)];dp[0][0]=1
    for value,n in groups.items():
        new=[Counter() for _ in range(k+1)]
        for j in range(k+1):
            for s,c in dp[j].items():
                for a in range(min(n,k-j)+1): new[j+a][s+a*value]+=c*comb(n,a)
        dp=new
    return dp[k]

def test(rows,field):
    distributions=[]; observed=0; expectation=Fraction(0); denominator=1
    for lang in ('en','fi'):
        group=[r for r in rows if r['language']==lang]; n=len(group);k=sum(r['onset'] for r in group)
        values=[r[field] for r in group]
        if field in FIELDS[:6]:
            dist=dist_binary(values,k); observed+=sum(v for v,r in zip(values,group) if r['onset']);expectation+=Fraction(k*sum(values),n)
        else:
            rv=ranks(values);dist=dist_rank(values,k);observed+=sum(v for v,r in zip(rv,group) if r['onset']);expectation+=Fraction(k*sum(rv),n)
        assert sum(dist.values())==comb(n,k)
        distributions.append(dist);denominator*=comb(n,k)
    keys=sorted(distributions[1]); prefix=[0]
    for key in keys: prefix.append(prefix[-1]+distributions[1][key])
    extreme=abs(observed-expectation);num=0
    lo=expectation-extreme; hi=expectation+extreme
    low_floor=lo.numerator//lo.denominator; high_ceil=-(-hi.numerator//hi.denominator)
    for x,count in distributions[0].items():
        left=bisect_right(keys,low_floor-x); right=bisect_left(keys,high_ceil-x)
        if lo>=hi: num+=count*prefix[-1]
        else: num+=count*(prefix[left]+prefix[-1]-prefix[right])
    return Fraction(num,denominator)

def inference(rows):
    p={f:test(rows,f) for f in FIELDS}; order=sorted(FIELDS,key=lambda x:(p[x],FIELDS.index(x))); adjusted={};prev=Fraction(0)
    for i,f in enumerate(order):
        prev=max(prev,min(Fraction(1),p[f]*(len(order)-i))); adjusted[f]=prev
    return {f:{'p':str(p[f]),'holm':str(adjusted[f]),'reject':adjusted[f]<=Fraction(1,100)} for f in FIELDS}

def controls():
    for n in range(1,9):
        for k in range(n+1):
            for vals in ([i%2 for i in range(n)],[i//2 for i in range(n)],[0]*n):
                rank=ranks(vals)
                brute=Counter(sum(rank[i] for i in subset) for subset in combinations(range(n),k))
                assert dist_rank(vals,k)==brute
                if max(vals)<=1: assert dist_binary(vals,k)==Counter(sum(vals[i] for i in subset) for subset in combinations(range(n),k))
    rows=[{'language':l,'onset':False,**{f:0 for f in FIELDS}} for l in ('en','fi') for _ in range(4)]
    assert all(v['p']=='1' and not v['reject'] for v in inference(rows).values())
    return 'PASS'
if __name__=='__main__':print(controls())
