"""Necessary constraints, including free seam position."""
from itertools import combinations
from collections import Counter
import json
import time
from log import OUT, data, pattern, tags, cases, rng, NAMES

def mask(v,t):
    # Bits encode possible starts, one autocorrelation per lag.
    bits=(1<<(len(v)-len(t)+1))-1
    bylag={}
    for i,j in combinations(range(len(t)),2):
        if t[i]!=t[j]:
            continue
        lag=j-i
        if lag not in bylag:
            bylag[lag]=sum(1<<p for p,(x,y) in enumerate(zip(v,v[lag:])) if x==y)
        bits&=bylag[lag]>>i
    return [i for i in range(len(v)) if bits>>i & 1]


def windows(v,t):
    pairs=[(i,j) for i,j in combinations(range(len(t)),2) if t[i]==t[j]]
    sites=[s for s in range(len(v)-len(t)+1) if all(v[s+i]==v[s+j] for i,j in pairs)]
    assert sites==mask(v,t)
    exact=[s for s in sites if pattern(v[s:s+len(t)])==pattern(t)]
    return sites,exact


def check(v,t,starts):
    # Verify both directions at every candidate via pairs.
    return [s for s in starts if all((t[i]==t[j])==(v[s+i]==v[s+j])
                                    for i,j in combinations(range(len(t)),2))]


def compute(d):
    v=sum([w[1:] for w in d],[])
    loc=[(n,i) for n,w in zip(NAMES,d) for i in range(1,len(w))]
    w=tags(['LANGUAGE'])
    h=tags(['THINKING'])
    a=tags(['I','WAS','THINKING'])
    b=tags(['AS'])
    u=tags('I WAS THINKING AS I WAS THINKING'.split())
    assert len(a)==12 and len(b)==2
    for l,r in cases().values():
        t=tags(l+r)
        first=''.join(l+r).index('IWASTHINKING')
        assert pattern(t[first:first+len(u)])==pattern(u)
    out={}
    for k,t in [('LANGUAGE',w),('THINKING',h),('IWASTHINKING',a),('AS_repeat',u)]:
        starts,strict=windows(v,t)
        assert strict==check(v,t,starts)
        out[k]=dict(weak=[loc[s] for s in starts],exact=[loc[s] for s in strict],
                    intact=sum(loc[s][0]==loc[s+len(t)-1][0] for s in starts))
    close=[sum(v[s+i]==v[s+14+i] for i in range(12)) for s in range(len(v)-25)]
    streak=Counter()
    for i in range(len(v)-14):
        n=0
        while i+n+14<len(v) and v[i+n]==v[i+14+n]:
            n+=1
        streak[n]+=1
    assert sum(x==12 for x in close)==sum(c for n,c in streak.items() if n>=12)
    out['lag14']=dict(matches=Counter(close),consecutive=streak)
    # Combine the within-word masks independently of any intervening material.
    starts,strict=windows(v,w)
    for lag in (93,126,None):
        pairs=[(i,j) for i,j in combinations(starts,2) if j>=i+8 and (lag is None or j-i==lag)]
        same=[(i,j) for i,j in pairs if v[i:i+8]==v[j:j+8]]
        diff=[(i,j) for i,j in pairs if not set(v[i:i+8])&set(v[j:j+8])]
        row={'weak':len(pairs),'same_weak':len(same)}
        for parity,subset in enumerate((same,diff)):
            ref=w+[(c,parity,f) for c,_,f in w]
            ok=[(i,j) for i,j in pairs if pattern(v[i:i+8]+v[j:j+8])==pattern(ref)]
            assert ok==[(i,j) for i,j in subset if i in strict and j in strict]
            row[['same_exact','opposite_exact'][parity]]=len(ok)
        if lag:
            assert len(pairs)==sum(v[s+1]==v[s+5] and v[s+3]==v[s+6] and
                                   v[s+lag+1]==v[s+lag+5] and v[s+lag+3]==v[s+lag+6]
                                   for s in range(len(v)-lag-7))
        out[str(lag)]=row
    for i,t in enumerate((w,h,a,u)):
        r=rng('anchors',i)
        x=r.sample(range(83),len(t)+1)
        p=[x[j] for j in pattern(t)]
        assert windows(p,t)==([0],[0])
        j=next(j for j,k in enumerate(pattern(t)) if k!=j)
        p[j]=x[-1]
        assert windows(p,t)==([],[])
    return out


if __name__=='__main__':
    start=time.monotonic()
    out=compute(data())
    out['seconds']=time.monotonic()-start
    print(out)
    (OUT/'anchors.json').write_text(json.dumps(out,indent=2)+'\n')
