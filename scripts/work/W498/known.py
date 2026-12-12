"""Conditional registration. Count the left gap with a compressed alphabet.
Count the right suffix separately, with no named classes after its first tile.
"""
from functools import lru_cache
import itertools
from collections import Counter
import json
import time
from four import STARTS, OUT, read, draw, rng, scores, returns
from screen import signature, events, evaluate, FACT


def ticks(y):
    ev=events(0,y,signature(y)[1])
    return [i for i,d in ev if sum(aa==d and j<=i for j,aa in ev)<=2][:7]==[5,9,11,16,22,26,29] and evaluate(ev)[1].startswith('ULD')


def criterion(y):
    return len(set(y[:3]))==3 and not set(y[:3]).intersection(y[3:23])


def patterns(y):
    base=sorted(set(y[3:32]))
    seen=matches=0
    def visit(z):
        nonlocal seen,matches
        if len(z)==3:
            if z[-1]!=y[3]:
                t=z+y[3:32]
                # Independent lookup of dth distinct symbol, then its first two indices.
                tab=sorted(set(t),key=t.index)
                times=[[j for j,v in enumerate(t) if v==tab[i]][:2] for i in [5,10,15,20]]
                ok=times==[[5,9],[11],[16,29],[22,26]]
                assert ok==criterion(t)==ticks(t)
                seen+=1
                matches+=int(ok)
            return
        novel=len(set(z)-set(base))
        for v in base+list(range(100,101+novel)):
            if not z or z[-1]!=v:
                visit(z+[v])
    visit([])
    return seen,matches


def dec(h,j):
    t=list(h)
    t[j]-=1
    t[j-1]+=1
    t[0]=0
    return tuple(t)


@lru_cache(None)
def ways(h,p):
    if not any(h):
        return 1
    return sum((n-(p==j))*ways(dec(h,j),j-1) for j,n in enumerate(h) if n>(p==j))


def solve(pool,first,post,target,nright,leads):
    # Three tracked letters: next fixed after gap, last fixed before tail, target R.
    # An overlap of the two seam labels uses only the first slot.
    size=max(Counter(pool).values())+1
    @lru_cache(None)
    def gap(n,h,s,p,same):
        if not n:
            if p==-1:
                return 0,0,0
            t=list(h)
            for c in s:
                if c:
                    t[c]+=1
            q=ways(tuple(t),s[0 if same else 1])
            r=s[2]
            return q,q if r else 0,ways(dec(t,r),r-1) if r else 0
        den=hit=imm=0
        for j,c in enumerate(h):
            m=c-(p==j)
            if m>0:
                a,b,d=gap(n-1,dec(h,j),s,j-1,same)
                den+=m*a
                hit+=m*b
                imm+=m*d
        for j,c in enumerate(s):
            if c and p!=-1-j:
                a,b,d=gap(n-1,h,s[:j]+(c-1,)+s[j+1:],-1-j,same)
                den+=a
                hit+=b
                imm+=d
        return den,hit,imm
    groups=Counter()
    for before,remove in leads:
        c=Counter(pool)
        c.subtract(remove)
        spec=(before,post,target)
        assert before!=target and post!=target
        s=tuple(c.pop(v,0) for v in spec)
        p=-1-spec.index(first) if first in spec else c[first]
        hh=Counter(c.values())
        h=(0,)+tuple(hh[j] for j in range(1,size))
        groups[len(pool)-len(remove)-nright,h,s,p,before==post]+=1
    ans=Counter()
    for state,mult in groups.items():
        for j,c in enumerate(gap(*state)):
            ans[j]+=mult*c
    gap.cache_clear()
    return [ans[j] for j in range(3)]


def tiny():
    for post in (0,1):
        for first in range(5):
            for pool in ([0,1,1,2,2,3],[2,2,3,4,4,4]):
                t=[0,0,0]
                for a in set(itertools.permutations(pool)):
                    z=(first,)+a[:3]+(0,5,post)+a[3:]
                    if all(i!=j for i,j in zip(z,z[1:])):
                        t[0]+=1
                        t[1]+=2 in a[3:]
                        t[2]+=a[3]==2
                assert t==solve(pool,first,post,2,3,[(0,[])])
    print('20 tiny controls passed',flush=True)


def main():
    start=time.monotonic()
    tiny()
    p=read()
    prior=json.loads((OUT/'four.json').read_text())
    for k,a in STARTS.items():
        x=p[k]
        y=x[a:]
        counts=solve(x[24:a]+y[32:],x[23],y[31],y[11],len(y)-32,[(y[0],[])])
        assert counts==prior['panels'][k]['counts']
    x=p['E3']
    y=x[58:]
    pat=patterns(y)
    print('pattern enumeration',pat,flush=True)
    pool=x[24:61]+y[32:]
    def count(lead):
        return solve(pool,x[23],y[31],y[11],len(y)-32,lead)
    den=count([(y[3],[])])[0]
    allowed=sorted(set(pool)-set(y[3:23]))
    num=count((z[0],z) for z in itertools.permutations(allowed,3))
    probs=[v/den for v in num]
    print('exact',probs,flush=True)
    hist=[Counter() for _ in range(3)]
    known=Counter()
    for i in range(9999):
        r=rng('known',i)
        w=[]
        for k,a in STARTS.items():
            t=draw(p[k],a+(3 if k=='E3' else 0),a+32,r)[a:]
            w.append(returns(t))
            if k=='E3':
                assert criterion(t)==ticks(t[:32])
                if criterion(t):
                    known['ticks']+=1
                    known['ticks_R']+=w[0]==FACT
                    known['ticks_immediate']+=t[32]==t[11]
        for j,n in enumerate(scores(w)):
            hist[j][n]+=1
        known['vector']+=w==[FACT,FACT,'ULD','ULD']
    print(known,hist)
    (OUT/'known.json').write_text(json.dumps(dict(patterns=pat,den=den,num=num,probs=probs,mc=known,hist=hist),indent=2)+'\n')
    print(time.monotonic()-start)


if __name__=='__main__':
    main()
