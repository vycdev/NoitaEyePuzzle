"""Supplied synthetic controls independent of the Eye input."""
import math
import time
from ports import (KS, DECK, MOD, BASE, WINDOWS, OUT, Random, Struct, Counter, it,
                   alphabet, draw, encode, frame, lib, masks, physical, pick,
                   prose, pyimage, single, states, turns, write)


def boundary(rng):
    word=Struct('I')
    real=Struct('f')
    def shift(v,n):
        return real.unpack(word.pack(word.unpack(real.pack(v))[0]+n))[0]
    def check(history,k,u,want=None):
        h=bytes(history)
        ws=[BASE]*82
        for pos in h:
            ws[pos]=single(ws[pos]*k)
        got=pick(ws,u)
        assert lib.sample82(h,len(h),k,u)==got
        if want is not None:
            assert want==got,(want,got)
        return got
    cases=[]
    def case(name,h,k,u,want):
        cases.append([name,u,check(h,k,u,want)])
    # Two equal remaining slots -> first probability rounds just below .5.
    mass=single(BASE*single(1/single(BASE+BASE)))
    for n in (-1,0,1):
        case('two, first mass %+d ULP'%n,range(2,82),0.,shift(mass,n),int(n==1))
    case('leading zero and u=0',[0],0.,0.,0)
    case('leading zero and positive u',[0],0.,draw(1),1)
    case('uniform maximum',[],1.,draw(MOD-1),81)
    case('positive total exhausted',range(1,82),0.,draw(MOD-1),-1)
    case('zero total',range(82),0.,.75,-2)
    case('repeated half',[0,0],.5,single(.004),1)
    case('single half',[0],.5,single(.004),0)
    case('uniform ignores repeated history',[0]*100,1.,single(.004),0)
    # Check every uniform boundary, plus nonuniform numerical stress.
    x=0.
    for _ in range(82):
        x=single(x+BASE)
    weight=single(BASE*single(1/x))
    for j in range(1,83):
        for delta in (-1,0,1):
            check([],1.,shift(single(j*weight),delta))
    for j in range(4096):
        hist=rng.choices(range(82),k=rng.randrange(151))
        check(hist,rng.choice(KS),draw(rng.randrange(1,MOD)))
    return dict(vectors=cases,uniform_neighbors=246,random_cases=4096)


def repeated():
    counts=Counter()
    for stop,(span,keep),k in it.product([9,82],WINDOWS,KS):
        d,s=DECK[stop]
        # Equal labels nonadjacent. All older copies of the previous label
        # must disappear even when some are inside the requested window.
        body=bytes([7,3,7,4,7,5,7,4,3]*10+[6,3,7,3,5,7,5,7,3])
        for z in [s,1,MOD-1]:
            row=physical(d,body[-1],body,span,keep,k,z)
            assert row==pyimage(d,body[-1],body,span,keep,k,z)
            assert body[-1] not in [v%83 for v in row]
            counts['rows']+=1
            counts['different_from_uniform']+=row!=physical(d,body[-1],body,span,keep,1.,z)
        # Exact ambiguous plant and a missing output in both short alphabets.
        for size,scaled in it.product([27,30],[False,True]):
            for x in range(size):
                r=turns(size,scaled)[x]
                # Choose a start colliding with an adjacent origin by deletion.
                if x+1<size and turns(size,scaled)[x+1]==r+1:
                    prev=d[r]
                    probe=body+bytes([prev]) if prev!=body[-1] else body
                    a=physical(d,prev,probe,span,keep,k,s)
                    assert a==pyimage(d,prev,probe,span,keep,k,s)
                    assert a[r]==a[r+1]
                    counts['forced_collisions']+=1
                    break
            labels=[row[j]%83 for j in turns(size,scaled)]
            unseen=next(j for j in range(83) if j not in labels+[body[-1]])
            mask=sum(1<<j for j,v in enumerate(row) if v%83==unseen)
            assert masks([mask],size,scaled)==[0]
            counts['forced_absent']+=1
    assert counts['different_from_uniform']>0
    return counts


def plants(rng):
    by=Counter()
    for stop,start,(span,keep),k,size,scaled,first in it.product(
            [9,82],[1,3],WINDOWS,KS,[27,30],[False,True],[False,True]):
        spec=stop,span,keep,k,size,scaled
        m=rng.randrange(9)
        prefix=frame(m,start)
        a=alphabet(size,first)
        book=prose(size)
        off=rng.randrange(len(book)//3,2*len(book)//3)
        text=book[off:off+96]+a
        xs=[a.index(c) for c in text]
        line=encode(spec,prefix,xs,True)
        assert encode(spec,prefix,xs,False)==line
        d,seed=DECK[stop]
        inv=[]
        for t,s in enumerate(states(seed,len(xs))):
            j=t+start
            vals=physical(d,line[j-1],line[start:j],span,keep,k,s)
            if t==len(xs)-1:
                assert vals==pyimage(d,line[j-1],line[start:j],span,keep,k,s)
            assert line[j]!=line[j-1]
            inv.append(sum(1<<r for r,y in enumerate(vals) if y%83==line[j]))
        bits=masks(inv,size,scaled)
        assert all(b>>x&1 for b,x in zip(bits,xs))
        by['nonunique']+=any(b&(b-1) for b in bits)
        minimal=[(b&-b).bit_length()-1 for b in bits]
        assert encode(spec,prefix,minimal,False)==line
        by['events']+=len(bits)
        by[str(size)]+=1
    return by


def main():
    before=time.perf_counter()
    rng=Random(689)
    checks=dict(boundary=boundary(rng),repeated=repeated(),plants=plants(rng))
    checks['elapsed_s']=time.perf_counter()-before
    print(checks)
    write('controls.json',checks)


if __name__=='__main__':
    main()
