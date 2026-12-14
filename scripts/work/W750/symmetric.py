"""Follow-up 3. Exact segment search including both endpoints and all ties."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product

from model import P, M, S, Budget, base, save, MENU, shuffle
from geometry import gap


def sections(x,n,p=P,m=M):
    span=gap(x,n,p,m)
    xs=[x*pow(m,-d,p)%p for d in range(span+1)]
    changes=defaultdict(list)
    seq=[]
    for i,y in enumerate(xs):
        # q at zero (R). A switch up or down is the only possible change.
        q=((n-1)*y+p//2)//p
        z=n*y//p
        seq.append(q)
        if q!=z:
            cut=F(2*p*max(q,z)-p-2*(n-1)*y,2*y-p)
            assert 0<cut<1
            changes[cut].append((i,z))
    left=F(0)
    for right in sorted(changes)+[F(1)]:
        yield (left+right)/2,seq,False
        if right<1:
            for i,z in changes[right]:
                seq[i]=max(seq[i],z)
            yield right,seq,True
            for i,z in changes[right]:
                seq[i]=z
        left=right


def dates(seq,n,w):
    # A row ends here if the terminal is new and at least w-1 raw
    # symbols have appeared. Hold a missing or already seen nonterminal.
    seen = {seq[0]:0}
    start=None
    for i,j in enumerate(seq[1:],1):
        if len(seen)>=w-1 and start is None:
            start=i
        if j==seq[0]:
            return (start,i) if start is not None else None
        seen.setdefault(j,i)
    raise TimeoutError('no repeat')


def direct(x,n,w,span,p,m):
    # Use the whole reverse word from direct powers and critical fractions
    # obtained from the fractional part of (n-1)y/p. Include the two ends.
    xs=[x*pow(m,-i,p)%p for i in range(span+1)]
    cuts={F(0),F(1)}
    for y in xs:
        t=F(p-2*((n-1)*y%p),2*y-p)
        if 0<t<1:
            cuts.add(t)
    c=sorted(cuts)
    for a in sorted(c+[(v+u)/2 for v,u in zip(c,c[1:])]):
        r,d=a.numerator,a.denominator
        vals=[(2*((n-1)*d+r)*y+(d-r)*p)//(2*d*p) for y in xs]
        stop=vals.index(vals[0],1)
        # Count distinct labels for each forward word without the terminal.
        old=set()
        lengths=[]
        for k in range(1,stop+1):
            if len(old)>=w-2:
                lengths.append(k)
            old.add(vals[k])
        yield a,vals,(lengths[0],lengths[-1]) if lengths else None


def examine(x,n,w=82,p=P,m=M,brute=False):
    first={}
    tests=ties=peak=0
    check=None
    for a,seq,exact in sections(x,n,p,m):
        if check is None:
            check={u: (v,b) for u,v,b in direct(x,n,w,len(seq)-1,p,m)}
        bounds=dates(seq,n,w)
        tests += 1
        ties += exact
        peak=max(peak,len(set(seq[:seq.index(seq[0],1)])))
        v,b=check.pop(a)
        assert v==seq and b==bounds
        if brute:
            valid=set()
            for y in range(1,p):
                for h in ([None] if n==w else range(n)):
                    for f in (0,1):
                        z=base.forward(y,n,(a,(1-a)/2),f,h,p,m,p-1)
                        if z and z[0]==x:
                            valid.add(z[1])
            assert valid==(set(range(b[0],b[1]+1)) if b else set())
        if bounds is not None:
            for d in range(bounds[0],bounds[1]+1):
                if d in first:
                    continue
                used=set(seq[:d])
                if n==w:
                    h=None
                elif len(used)<w:
                    h=min(set(range(n))-used)
                else:
                    h=min(used-{seq[0]})
                f=w-len(used-{h})
                assert f in (0,1)
                first[d]=(d,n,(a,(1-a)/2),f,h)
    assert set(check)=={F(0),F(1)}
    # R and F are interior to the first and last constant words.
    for a,(seq,b) in check.items():
        assert b==dates(seq,n,w)
        assert all(d in first for d in range(b[0],b[1]+1)) if b else True
    return first,dict(peak=peak,span=len(seq)-1,sections=tests,ties=ties)


def run():
    b=Budget()
    tiny=Counter()
    for p,m in [(7,3),(11,2),(13,2)]:
        assert len({pow(m,i,p) for i in range(p-1)})==p-1
        for w in range(3,min(6,p-1)):
            for x,n in product(range(1,p),(w,w+1)):
                _,s=examine(x,n,w,p,m,True)
                tiny.update(s)
                tiny['checks']+=1
    print('tiny',tiny,flush=True)
    stats=[]
    memo={}
    gaps={m-1+s:(m,s) for *_,m,s in MENU}
    for g,(m,s) in sorted(gaps.items()):
        root=S*pow(M,-g,P)%P
        states={root:[]}
        levels=[]
        for depth in range(1,39):
            nxt={}
            for cur,hist in sorted(states.items()):
                for n in (82,83):
                    if (cur,n) not in memo:
                        if len(memo)>=1000:
                            save('symmetric',dict(tiny=tiny,levels=stats,partial=[g,levels],
                                  subdivisions=len(memo),status='UNKNOWN local cap',time=b.report()))
                            print('UNKNOWN',g,levels,len(memo),b.report())
                            return
                        memo[cur,n]=examine(cur,n)
                        b.report()
                    for d,v in memo[cur,n][0].items():
                        prev=cur*pow(M,-d,P)%P
                        nxt.setdefault(prev,hist+[v])
            levels.append(len(nxt))
            if not nxt:
                break
            if len(nxt)>100000:
                raise TimeoutError('100000 endpoints')
            prev,hist=next(iter(nxt.items()))
            assert base.replay(root,hist)==prev
            assert shuffle(root,m,s)[0]==S
            states=nxt
        stats.append([g,levels])
        print(g,levels,len(memo),b.report(),flush=True)
    checks=[[key,s,base.ranges(v)] for key,(v,s) in memo.items()]
    save('symmetric',dict(tiny=tiny,levels=stats,checks=checks,time=b.report()))


if __name__=='__main__':
    run()
