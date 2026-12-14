"""One 256 MiB bit set. Only the coverage of the documented time product.
No shuffle trials or candidate search.
"""
import json
import random
import time
from history import R,save
from recording import lift,A,P
from coverage import buckets


def census(bits,g,lo,hi):
    half=1<<(bits-1)
    m=half-1
    mask=2*half-1
    n=hi-1-lo
    assert 0<lo<hi<=half
    seen=bytearray((m+7)//8)
    aliases=[]
    invalid=0
    size=0
    for t in range(lo,hi-1):
        x=t*(t+1)&mask
        if x>=half:
            x-=half+1
            if x<0:
                x+=m
        if x==0 or x==m:
            invalid+=1
            continue
        i=x>>3
        b=1<<(x&7)
        if seen[i]&b:
            aliases.append((t,x))
        else:
            seen[i]|=b
            size+=1
    assert size+len(aliases)+invalid==n
    # Distinct half-domain inputs give distinct even products modulo 2^bits.
    # Folding signed inputs modulo m can only alias at the INT_MIN boundary.
    assert len(aliases)<=1 and all(x==m-1 for t,x in aliases)
    def hit(x):
        return (seen[x>>3]>>(x&7))&1
    a=g*g%m
    b=pow(a,-1,m)
    forward=backward=0
    # Second route: adjacent products increase by 2*(t+1), use signed conversion.
    word=lo*(lo+1)&mask
    for t in range(lo,hi-1):
        s=(word^half)-half
        word=(word+2*(t+1))&mask
        u=s*a%m
        v=s*b%m
        forward+=(seen[u>>3]>>(u&7))&1
        backward+=(seen[v>>3]>>(v&7))&1
    assert word==hi*(hi-1)&mask
    for _,x in aliases:
        forward-=hit(x*a%m)
        backward-=hit(x*b%m)
    assert forward==backward
    if bits<32:
        def signed(w):
            w%=half*2
            return w-half*2 if w>=half else w
        base={signed(t*t+t)%m for t in range(lo,hi-1)}-{0}
        shifted={g*(g*x%m)%m for x in base}
        assert len(base)==size and len(base&shifted)==forward
        assert all(hit(x)==(x in base) for x in range(m))
    else:
        rng=random.Random(712)
        ctrl=0
        for i in range(100000):
            s=rng.randrange(1,m)
            out=hit(s)*2+hit(s*b%m)*8
            ctrl+=out==10
            if i<128:
                assert buckets(s,[lo,hi],False)&10==out
        assert ctrl==json.loads((R/'coverage.json').read_text())['both_adjacent']
    return dict(interval=[lo,hi],adjacent_pairs=n,invalid=invalid,aliases=aliases,
                reached=size,intersection=forward,union=2*size-forward,denominator=m-1)


if __name__=='__main__':
    start=time.monotonic()
    checks=0
    for bits in (4,6,8,10,12,14,16):
        limit=1<<(bits-1)
        for t in range(1,limit//2, max(1,limit//32)):
            census(bits,2,t,limit)
            checks+=1
    print('tiny',checks,flush=True)
    lo,hi=json.loads((R/'recording.json').read_text())['window']
    res=census(32,A,lo,hi)
    print(res)
    save(R/'adjacent.json',dict(tiny=checks,**res))
    print('elapsed',time.monotonic()-start)
