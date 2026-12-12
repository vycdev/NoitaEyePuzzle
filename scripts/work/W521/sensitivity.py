"""Independent finite-window bounds using subset inversion and packed polynomials."""
import math, json, time, itertools
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from screen import L, OUT, books

@lru_cache(None)
def layout(n,cap,width):
    # Coefficient order is little-endian mixed radix. No intermediate
    # coefficient exceeds the number of tuples of starts.
    base=cap+1
    masks=[]
    for j in range(n):
        shift=width*base**j
        block=((1<<shift)-1)<<(shift*cap)
        repeat=((1<<(width*base**n))-1)//((1<<(shift*base))-1)
        masks.append((block*repeat,shift))
    return masks

def saturated(hist,cap):
    n=len(next(iter(hist[0])))
    den=math.prod(sum(d.values()) for d in hist)
    width=8*((den.bit_length()+7)//8)
    masks=layout(n,cap,width)
    poly=1
    for d in hist:
        @lru_cache(None)
        def shifted(v):
            if not any(v): return poly
            i=next(i for i,x in enumerate(v) if x)
            smaller=v[:i]+(v[i]-1,)+v[i+1:]
            p=shifted(smaller)
            mask,bits=masks[i]
            return (p&mask)+((p&~mask)<<bits)
        poly=sum(m*shifted(v) for v,m in d.items())
        shifted.cache_clear()
    size=width//8
    buf=poly.to_bytes(size*(cap+1)**n,'little')
    ans={}
    for i,v in enumerate(itertools.product(range(cap+1),repeat=n)):
        ans[v[::-1]]=int.from_bytes(buf[i*size:i*size+size],'little')
    assert sum(ans.values())==den
    return ans

def probability(hist,head,rare,alphabet):
    d=len(rare)
    low,r=divmod(83,alphabet)
    choices=math.comb(alphabet,r)
    # Random surplus assignments on the rare subset only.
    assignments=[]
    for flags in itertools.product((0,1),repeat=d):
        u=r-sum(flags)
        if 0<=u<=alphabet-d:
            assignments.append((tuple(low+x for x in flags),math.comb(alphabet-d,u)))
    assert sum(n for _,n in assignments)==choices
    den=math.prod(sum(row.values()) for row in hist)
    @lru_cache(None)
    def beneath(limits):
        idx=[i for i,x in enumerate(limits) if x]
        return math.prod(sum(m for v,m in row.items() if all(v[i]<limits[i] for i in idx)) for row in hist)
    rot=0
    for k,n in assignments:
        for flags in itertools.product((0,1),repeat=d):
            rot+=n*(-1)**sum(flags)*beneath(tuple(a*b for a,b in zip(k,flags)))
    cap=low+1
    adjusted=[]
    for index,row in enumerate(hist):
        out=Counter()
        for v,m in row.items():
            out[tuple(min(cap,x-int(c==head and index>0)) for c,x in zip(rare,v))]+=m
        adjusted.append(out)
    coeff=saturated(adjusted,cap)
    pooled=0
    for k,n in assignments:
        pooled+=n*sum(coeff[v] for v in itertools.product(*(range(x,cap+1) for x in k)))
    assert 0<=rot<=pooled<=choices*den
    return F(rot,choices*den),F(pooled,choices*den)

def tails(p):
    mu=50000*p
    # Multiplicative Chernoff, (e mu / target)^target exp(-mu).
    return dict(bound=p,mean_max=mu,log10_tail_max=(min(0,(512*(1+math.log(mu/512))-mu)/math.log(10))
                if 0<mu<512 else (0 if mu else 'impossible')))

def analyze(lang):
    t=time.monotonic()
    runs=books(lang[:2])[0]
    rare={'FI':'GÖYJ','EN':'ÈXZQJ','ENfold':'XZQJ'}[lang]
    if lang=='ENfold': runs=[s.replace('È','E') for s in runs]
    # Sliding windows update one outgoing and one incoming character.
    heads=Counter(''.join(s[:len(s)-135] for s in runs))
    tab={h:[] for h in heads}
    for length in L:
        for h in heads: tab[h].append(Counter())
        for s in runs:
            v=[s[:length].count(c) for c in rare]
            for i,h in enumerate(s[:len(s)-length+1]):
                if i:
                    a,b=s[i-1],s[i+length-1]
                    if a in rare: v[rare.index(a)]-=1
                    if b in rare: v[rare.index(b)]+=1
                tab[h][-1][tuple(v)]+=1
    ref=None
    if lang!='ENfold':
        ref=json.loads((OUT/(lang+'-bounds.json')).read_text())
    values={}
    totals=[F(0),F(0)]
    feasible=[]
    for h in sorted(heads):
        if any(v[0]>=83//len(heads) for row in tab[h] for v in row): feasible.append(h)
        p=probability(tab[h],h,rare,len(heads))
        values[h]=list(map(float,p))
        for i,k in enumerate(['rotate','pooled']):
            totals[i]+=p[i]*heads[h]/sum(heads.values())
            if ref: assert values[h][i]==ref['by_head'][h][k]
    if ref: assert totals==[F(ref['exact'][a]) for a in ('rotate','pooled')]
    upper=dict(rotate=float(totals[0]),pooled=float(totals[1]))
    if ref:
        for arm in ['prefer','uniform']:
            upper[arm]=min(upper['pooled'],ref['totals'][arm+'_single'])
    ans=dict(rare=rare,eligible_first_rare=feasible,by_head=values,
             best=[max((v[i],h) for h,v in values.items()) for i in range(2)],
             tails={a:tails(p) for a,p in upper.items()},seconds=time.monotonic()-t)
    print(lang,ans['best'],ans['tails'],feasible,ans['seconds'],flush=True)
    (OUT/(lang+'-sensitivity.json')).write_text(json.dumps(ans,indent=2)+'\n')

if __name__=='__main__':
    for lang in ('EN','FI','ENfold'): analyze(lang)
