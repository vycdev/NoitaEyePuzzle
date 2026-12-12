"""A necessary spacing bound that uses no particular source order or sign pair."""
from itertools import product
from time import perf_counter
from common import *
from calibrate import plant


def test(y,bound):
    k=bound+1
    support=set(range(83))
    witness=[]
    for a in range(len(y)-2*k+1):
        keep=support.intersection(y[a:a+2*k])
        if keep!=support: witness.append(a)
        support=keep
    gap=next((a for a in range(len(y)-k+1) if support.isdisjoint(y[a:a+k])),None)
    ok=len(support)>=2 and gap is None
    return dict(ok=ok,support_size=len(support),double_starts=witness,empty_single=gap)


def absence(y,allowed):
    positions=[-1]+[i for i,v in enumerate(y) if v in allowed]+[len(y)]
    return max(b-a-1 for a,b in zip(positions,positions[1:]))


def audit(y):
    table={}
    missing=[absence(y,{v}) for v in range(83)]
    for b in range(len(y)+1):
        row=test(y,b)
        dense={i for i,g in enumerate(missing) if g<=2*b+1}
        assert len(dense)==row['support_size']
        assert row['ok']==(len(dense)>=2 and absence(y,dense)<=b)
        if not row['ok']:
            # Verify only the cited windows already suffice.
            left=set(range(83))
            for a in row['double_starts']:
                left.intersection_update(y[a:a+2*b+2])
            at=row['empty_single']
            assert len(left)<2 or (at is not None and left.isdisjoint(y[at:at+b+1]))
        table[b]=row
    first=min(b for b in table if table[b]['ok'])
    assert all(v['ok']==(b>=first) for b,v in table.items())
    return dict(first=first,checks={b:table[b] for b in sorted({first-1,first,15,20})})


def controls(head):
    tiny=planted=0
    for w in range(1,10):
        for wire in product(range(3),repeat=w):
            k=0
            y=[]
            for x in wire:
                y.append(k%2 if x==0 else x+1)
                k+=x==0
            longest=max(map(len,bytes(wire).split(b'\0')))
            assert test(y,longest)['ok']
            tiny+=1
    for n,l in enumerate(BOOKS):
        src=Source(verse(l))
        for case in range(n,24,2):
            good,_,info=plant(src,case,head)
            for y,(r,a,_) in zip(good,info):
                b=max(map(len,src.runos[r-1][a:a+len(y)].split(' ')))
                assert test(y,b)['ok']
                planted+=1
    return tiny,planted


def main():
    t=perf_counter()
    head,packet,_=eyes()
    data=dict(tiny_and_plants=controls(head))
    for p,y in zip(PANELS,packet):
        row=audit(y)
        print(p,row['first'],row['checks'][20])
        data[p]=row
    data['seconds']=perf_counter()-t
    dump('density.json',data)


if __name__=='__main__': main()
