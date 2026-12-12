"""Independent FI R dual bound via site enumeration and significand truncation."""
from screen525 import *
from fractions import Fraction
from collections import defaultdict
from itertools import product,combinations
import audit
from functools import lru_cache

def extract(row):
    ctx=[]
    code=[]
    v='_'+''.join('S' if c.isdigit() else c for c in row)+'_'
    for j,c in enumerate(row):
        if c.isdigit():
            ctx.append((v[j],v[j+2]))
            code.append(c)
    return ''.join(code),tuple(ctx)

def ways(raw,pairs):
    if not pairs:return 1
    n=len(raw)
    v='_'+raw+'_'
    prev=None
    for t,(left,right) in enumerate(pairs):
        touching=left=='S'
        if touching!=(t>0 and pairs[t-1][1]=='S'):return 0
        dp=[0]*n
        total=0
        for i in range(n):
            if t and i>=2:total+=prev[i-2]
            if left!='S' and v[i]!=left:continue
            if right!='S' and v[i+2]!=right:continue
            if not t:dp[i]=1
            elif touching:dp[i]=prev[i-1] if i else 0
            else:dp[i]=total
        prev=dp
    return sum(prev) if pairs[-1][1]!='S' else 0

def test():
    checked=0
    for n in range(1,9):
        for v in product('VC',repeat=n):
            raw=''.join(v)
            for k in range(n+1):
                freq=Counter()
                for hit in combinations(range(n),k):
                    w=''.join('1' if i in hit else c for i,c in enumerate(v))
                    freq[extract(w)[1]]+=1
                    checked+=1
                for pairs,x in freq.items():assert ways(raw,pairs)==x
    return checked

def source():
    head,tail=audit.separate('FI')
    freq=Counter(head)
    lex=sorted(freq,key=lambda x:(-freq[x],x))[:6]
    raw=[''.join('V' if c in 'AEIOUYÄÖ' else 'C' for c in x) for x in tail]
    w=[str(lex.index(x)) if x in lex else y for x,y in zip(tail,raw)]
    def at(v):
        text=''.join(v)
        offset=0
        for word in v[:len(v)-135]:
            yield text[offset:offset+136]
            offset+=len(word)
    return list(zip(at(raw),at(w)))

def panel(starts,n,mask):
    raw=defaultdict(list)
    obs=Counter()
    for a,b in starts:
        bag=''.join(sorted(x for x in b[:n] if x.isdigit()))
        raw[bag].append(a)
        key=tuple(extract(b[l:h]) for l,h in mask)
        obs[bag,key]+=1
    free=sum(h-l for l,h in mask)
    rates=Counter()
    @lru_cache(None)
    def mass(bag,contexts):
        keep=[(l,h,c) for (l,h),c in zip(mask,contexts) if c]
        if not keep:return len(raw[bag])
        z=0
        for text in raw[bag]:
            count=1
            for l,h,c in keep:
                count*=ways(text[l:h],c)
                if not count:break
            z+=count
        return z
    for (bag,key),p in obs.items():
        numerator=mass(bag,tuple(q for signs,q in key))
        # Sample an ordered injection. Assign distinct copies to requested
        # labels, then assign all unused copies to excluded sites.
        remaining=Counter(bag)
        for signs,q in key:
            for c in signs:
                numerator*=remaining[c]
                remaining[c]-=1
        numerator*=math.perm(n-free,sum(remaining.values()))
        denominator=p*math.perm(n,len(bag))
        rates[Fraction(numerator,denominator)]+=p
    assert sum(rates.values())==len(starts)
    assert sum(q*p for q,p in rates.items())<=len(starts)
    return len(obs),rates

def floor9(m,a,b):
    # Return bits and exponent so 256<=bits<512, product rounded down.
    y=m*a
    e=y.bit_length()-b.bit_length()-8
    c=y<<max(0,-e)
    d=b<<max(0,e)
    if c<256*d:c*=2;e-=1
    bits=c//d
    assert 256<=bits<512 and bits*d<=c<(bits+1)*d
    return bits,e

def dual(laws):
    # Drop exact zero prices and extreme partial states. Charge their
    # whole P mass in the final bound (zero contribution to the saving).
    v={256:{-8:1}}
    den=1
    for law in laws:
        den*=sum(law.values())
        w=defaultdict(lambda:defaultdict(int))
        for m,tab in v.items():
            mult=Counter()
            for q,c in law.items():
                if q:mult[floor9(m,q.numerator,q.denominator)]+=c
            for (r,scale),c in mult.items():
                dest=w[r]
                for e,x in tab.items():
                    j=e+scale
                    if -32<=j<=16:dest[j]+=x*c
        v=w
        print(len(law),sum(len(t) for t in v.values()),flush=True)
    save=sum(x*min(1<<32,m<<(33+e)) for m,t in v.items() for e,x in t.items())
    ub=Fraction(19,16)-Fraction(save,den<<32)
    return dict(upper=float(ub),below=ub<Fraction(3,4),exact=str(ub))

if __name__=='__main__':
    start=time.perf_counter()
    res={'tiny':test()}
    starts=source()
    tabs=[];numbers=[]
    for n,m in zip(s.L,s.MASK):
        z,v=panel(starts,n,m)
        numbers.append(z)
        tabs.append(v)
        print(n,z,time.perf_counter()-start,flush=True)
    assert numbers==json.loads((OUT/'names.json').read_text())['id']['support']
    res.update(dual(tabs))
    res.update(seconds=time.perf_counter()-start,support=numbers)
    print(res)
    (OUT/'dual.json').write_text(json.dumps(res)+'\n')
