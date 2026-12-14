"""What changes if the two histories consume different numbers of PM calls?"""
import itertools
from math import isqrt,prod
from random import Random
import sys
import time
from common import P,G,FB,ROOT,save,wires,zpair,decks,L,Q
sys.path.insert(0,str(ROOT/'scripts/work/W688'))
import future


def product_phase(a,b):
    # G^(additional E steps - additional W steps) = W product / E product.
    y=prod(b)*pow(prod(a),-1,P)%P
    n=P-1
    assert prod([2,3,3,7,11,31,151,331])==n
    assert all(pow(G,n//q,P)!=1 for q in (2,3,7,11,31,151,331))
    assert pow(G,n,P)==1
    step=isqrt(n)+1
    small={pow(G,k,P):k for k in range(step)}
    v=y
    factor=pow(G,-step,P)
    for i in range(step):
        if v in small:
            exponent=(i*step+small[v])%n
            break
        v=v*factor%P
    else: raise AssertionError()
    assert exponent==future.index(future.S*y%P)
    assert pow(G,exponent,P)==y
    distance=min(exponent,n-exponent)
    assert all(pow(G,k,P)!=y for k in (-1,0,1))
    return distance


def forms(pair,placement,p,g,f):
    # State before c25 and after each event (including any extra draw).
    result=[]
    for i,z in enumerate(pair):
        a,b=1,0
        branch=[(a,b)]
        for t,k in enumerate(z):
            extra=g if placement==(i,t) else 1
            a=a*g*extra%p
            b=(g*b+g**f*k)*extra%p
            branch.append((a,b))
        result.append(branch)
    return result


def decide(pair,place,p,g,f):
    table=forms(pair,place,p,g,f)
    (a,b),(c,d)=[w[13] for w in table]
    # The unique potential point of merger must not be a root of any
    # state polynomial. Compare roots by cross multiplication.
    assert (a-c)%p
    good=all((j*(d-b)+k*(a-c))%p for arr in table for j,k in arr)
    # Independent route, from a common state just BEFORE c38. Push its
    # two images 0,1 backward, then enforce the shared state at c25.
    def reverse(z,i,last):
        for t in reversed(range(13)):
            if (i,t)==place: last=last*pow(g,-1,p)%p
            last=(last-g**f*z[t])*pow(g,-1,p)%p
        return last
    u,v=[[reverse(z,i,x) for x in (0,1)] for i,z in enumerate(pair)]
    # Equal c25 preimages => a linear equation on the common c38 state.
    scale=(u[1]-u[0]-v[1]+v[0])%p
    assert scale
    # Replay scaled values, including all faults. Do not recover a seed.
    val=(v[0]-u[0])%p
    ok=True
    split=[]
    for i,z in enumerate(pair):
        x=(scale*reverse(z,i,0)+val*(reverse(z,i,1)-reverse(z,i,0)))%p
        split.append(x)
        if not x: ok=False
        for t,k in enumerate(z):
            x=(g*x+scale*g**f*k)%p
            if (i,t)==place: x=g*x%p
            if not x: ok=False
            if t==12: assert x==val
    assert split[0]==split[1] and good==ok
    return int(good)


def tiny():
    rng=Random(707)
    count=hits=0
    for p,f,j in itertools.product((89,127,167,251),(0,1),range(12)):
        g=rng.randint(2,p-1)
        pair=[[rng.randint(1,83) for _ in range(25)] for _ in range(2)]
        pair[1][12:]=pair[0][12:]
        place=(rng.randrange(2),rng.randrange(13))
        ref=0
        for s in range(1,p):
            x=y=s
            for t,(a,b) in enumerate(zip(*pair)):
                x=(g*x+g**f*a)%p
                y=(g*y+g**f*b)%p
                if place==(0,t): x=g*x%p
                if place==(1,t): y=g*y%p
                if not x or not y or (t==12 and x!=y): break
            else: ref+=1
        assert ref==decide(pair,place,p,g,f)
        count+=1
        hits+=ref
    return dict(cases=count,hits=hits)


def main():
    start=time.monotonic()
    ctrl=tiny()
    bank=decks()
    data,_=wires()
    out={}
    for code in ('label','D9','D'):
        B=None if code=='label' else bank[code][0]
        pair=zpair(data,B,code)
        out[code+'/mul']=dict(min_difference=product_phase(*[z[:13] for z in pair]))
        for f in (0,1):
            good=sum(decide(pair,place,P,G,f) for place in itertools.product(range(2),range(13)))
            checked=hits=0
            for (name,(_,s)),fs in itertools.product(bank.items(),(1,3)):
                if code!='label' and code!=name.rstrip('+1'): continue
                pre=zpair(data,B,code,fs,25)
                assert pre[0]==pre[1]
                for k in pre[0]:
                    s=L.nxt(G*s%P,k,FB[f])
                    assert s
                for place in itertools.product(range(2),range(13)):
                    paths=forms(pair,place,P,G,f)
                    full=[]
                    for i,z in enumerate(pair):
                        x=s
                        for t,k in enumerate(z):
                            x=Q.advance(Q.step(x),k,FB[f])
                            if place==(i,t): x=Q.step(x)
                            a,b=paths[i][t+1]
                            assert x==(a*s+b)%P and x
                            if t==12: full.append(x)
                    checked+=1
                    hits+=full[0]==full[1]
            out[code+'/'+FB[f]]=dict(placements=26,admitted=good,named_cases=checked,named_hits=hits)
    print(ctrl,out)
    save('phase',dict(tiny=ctrl,streams=out,seconds=round(time.monotonic()-start,4)))


if __name__=='__main__': main()
