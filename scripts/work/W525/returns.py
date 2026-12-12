"""Lag-two return mechanisms on K. Exact W,D, Bonferroni R bounds."""
from screen525 import *
import re,itertools
from collections import defaultdict
from bisect import bisect_left
from fractions import Fraction as F
from math import comb,perm
from joint import add

def emit(digits):
    a=[]
    for c in digits:
        a.append('!' if c.isdigit() and a and a[-1]==c else c)
    return a

def special(v,start):
    # rank of last occurrence in its identical run determines spare
    def code(i):
        j=i
        while j and v[j-1]==v[i]:j-=1
        return '!' if (i-j)%2 else v[i]
    return v[start].isdigit() and v[start+2].isdigit() and code(start)==code(start+2)

def possible(n,m):
    return [j for l,h in m for j in range(l,h-2)]

def quantities(n,sites,t,ss2,ss3,ss22,ordinary):
    # All probabilities in m=(n)_6 units. Ordinary positions here
    # already have an eligible two-slot pool.
    m=perm(n,6)
    p2=ss2*(m//perm(n,2))
    p3=ss3*(m//perm(n,3))
    p22=ss22*(m//perm(n,4))
    a=len(sites)
    b=a-(0 in sites)
    same=sum(j+2 in sites for j in sites)
    first=a*p2+len(ordinary)*perm(n-t,3)*(m//perm(n,3))
    cross=same*p3+(comb(a,2)-same)*p22
    for i,k in enumerate(ordinary):
        for j in ordinary[:i]:
            u=3+min(3,abs(j-k))
            cross+=perm(n-t,u)*(m//perm(n,u))
        count=a-sum(x in sites for x in range(k-2,k+3))
        cross+=count*ss2*perm(n-t,3)*(m//perm(n,5))
    return max(0,first-cross-b*p3),min(m,first+b*p22)

def moments(counts):
    a=sum(perm(k,2) for k in counts)
    b=sum(perm(k,3) for k in counts)
    c=a*a+sum(perm(k,4)-perm(k,2)**2 for k in counts)
    return a,b,c

def tiny():
    tested=0
    for n in range(6,9):
        counts=Counter()
        for row in itertools.product('01A',repeat=n):
            v=emit(row)
            for i in range(n-2):
                assert special(row,i)==(row[i].isdigit() and v[i]==v[i+2])
            for sites in (set(range(n-2)),set(range(1,n-2))):
                for ordinary in ([],list(sites)):
                    key=(tuple(sites),tuple(ordinary),row.count('0'),row.count('1'))
                    counts[key,any(v[j]==v[j+2] and (v[j].isdigit() or v[j]=='!' or
                                        j in ordinary and v[j+1]=='A') for j in sites)]+=1
                    tested+=1
        for key in set(k for k,y in counts):
            sites,ordinary,a,b=key
            lo,hi=quantities(n,set(sites),a+b,*moments([a,b]),ordinary)
            u=counts[key,True]
            assert lo<=F(u*perm(n,6),u+counts[key,False])<=hi
    return tested

def events(book,masks):
    # raw candidate ordinary starts and potential special endpoint pairs
    tab={}
    for arm,(text,pos) in book.streams.items():
        marks=[m.start() for m in re.finditer(r'(?=([^0-9])\1\1|[0-9].[0-9])',text)]
        tab[arm]=marks
    ordinary=sorted({text[i] for arm,(text,pos) in book.streams.items()
                         for i in tab[arm] if not text[i].isdigit()})
    size=len(book.letters)
    two=sum(len(range(i,76,size))==2 for i in range(size))
    if two==0:ordinary=[]
    pools=[]
    for k in range(min(two,len(ordinary))+1):
        for p in itertools.combinations(ordinary,k):
            pools.append((set(p),comb(size-len(ordinary),two-k)))
    assert sum(v for _,v in pools)==comb(size,two)
    def hits(arm,k,n,sites):
        text,pos=book.streams[arm]
        j=pos[k]
        a=tab[arm]
        out=[]
        for i in a[bisect_left(a,j):bisect_left(a,j+n-2)]:
            if i-j in sites:
                if text[i].isdigit():
                    if special(text[j:j+n],i-j):return None
                elif two:out.append((i-j,text[i]))
        return tuple(out)
    wc=[];dc=[];rc=[]
    for n,mask in zip(s.L,masks):
        sites=set(possible(n,mask))
        w=Counter();d=Counter();r=Counter()
        for arm,c in [('W',w),('D',d)]:
            text,pos=book.streams[arm]
            for k,j in enumerate(pos):
                digits=re.findall('[0-9]',text[j:j+n])
                t=len(digits)
                event=hits(arm,k,n,sites)
                c[t,event]+=1
                if arm=='W':
                    raw=hits('R',k,n,sites)
                    r[(t,*moments(Counter(digits).values()),raw)]+=1
        wc.append(w);dc.append(d)
        rc.append((n,sites,r))
    return pools,wc,dc,rc

def poly(rows,pool=None):
    v=Counter({0:1})
    for row in rows:
        part=Counter()
        for (t,event),m in row.items():
            if pool is None or (event is not None and not any(c in pool for j,c in event)):
                part[t]+=m
        v=add(v,part)
    return v

def rates(b,mask):
    pools,w,d,r=events(b,mask)
    W,D=poly(w),poly(d)
    assert D==b.dp[0]
    ok=set(W)&set(D)
    den=sum(W[t] for t in ok)
    total=sum(x for _,x in pools)*den
    safeW=safeD=safeLo=safeHi=0
    cache={}
    for pool,weight in pools:
        wp=poly(w,pool)
        dp=poly(d,pool)
        safeW+=weight*sum(wp[t] for t in ok)
        safeD+=weight*sum(F(W[t]*dp[t],D[t]) for t in ok)
        lower=upper=Counter({0:1})
        scale=1
        for n,sites,row in r:
            lo=Counter();hi=Counter()
            unit=perm(n,6)
            scale*=unit
            for (t,a,c,e,event),m in row.items():
                pos=tuple(i for i,x in event if x in pool)
                key=n,t,a,c,e,pos
                if key not in cache:cache[key]=quantities(n,sites,t,a,c,e,pos)
                low,high=cache[key]
                lo[t]+=m*(unit-high)
                hi[t]+=m*(unit-low)
            lower=add(lower,lo)
            upper=add(upper,hi)
        safeLo+=weight*F(sum(lower[t] for t in ok),scale)
        safeHi+=weight*F(sum(upper[t] for t in ok),scale)
    return [float(1-F(x,total)) for x in (safeW,safeD,safeHi,safeLo)]

if __name__=='__main__':
    start=time.perf_counter()
    res={'tiny':tiny()}
    for lang in s.BOOK:
        b=s.Book(lang)
        for tag,mask in [('A',s.MASK),('full',[[(0,n)] for n in s.L])]:
            res[lang+tag]=rates(b,mask)
            print(lang,tag,res[lang+tag],flush=True)
    res['seconds']=time.perf_counter()-start
    (OUT/'returns.json').write_text(json.dumps(res)+'\n')
