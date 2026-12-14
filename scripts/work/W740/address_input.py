"""Generate numeric addresses and count aliases of the feedback functions."""
from collections import defaultdict
from math import gcd
from random import Random
from core import (bank_list, construct, GEN, save, inverse, Clock, CODES)


def canonical(ids):
    n = len(ids)
    m = min(ids)
    return min(tuple(ids[(a*i+b)%n] for i in range(n))
               for b in range(n) if ids[b]==m
               for a in range(1,n+1) if gcd(n,a)==1)


def make():
    clock = Clock()
    banks,_ = construct()
    aliases = [defaultdict(set) for _ in range(4)]
    index = {}
    seen = set()
    total = 0
    rng = Random(740)
    with (GEN/'holds.bin').open('wb') as fp,(GEN/'address.bin').open('wb') as bankfile, \
         (GEN/'strides.txt').open('w') as examples:
        for w,((row,h,free),base) in enumerate(zip(bank_list(),banks)):
            h = h[::-1]
            fp.write(bytes(h))
            if not free:
                assert (len(set(h))==82)==(row['hold'][1]!=0)
            for by_hold in [0,1]:
                if by_hold and len(set(h))<82:
                    continue
                order = sorted(range(82),key=h.__getitem__) if by_hold else range(82)
                for cyclic in [0,1]:
                    # Unskip the label, then count clockwise from h+1 on 83.
                    q = tuple(bytes(((v+(v>=h[i]))-h[i]-1)%83 for v in base[i])
                              if cyclic else base[i] for i in order)
                    assert all(sorted(v)==list(range(82)) for v in q)
                    for inv in [0,1]:
                        t = inverse(q) if inv else q
                        seen.add(t)
                        bankfile.write(b''.join(t))
                        ids = tuple(index.setdefault(r,len(index)) for r in t)
                        assert len(set(ids))==82
                        aliases[0][canonical(ids)].update(ids)
                        for parity in [0,1]:
                            aliases[1][canonical(ids[parity::2])].update(ids)
                        for i in range(41):
                            aliases[2][tuple(sorted((ids[i],ids[i+41])))].update(ids)
                        for i in ids:
                            aliases[3][i].update(ids)
                        # Four independent nine-panel positive controls per
                        # selected bank, one for each stride image size.
                        if total%17==0:
                            for stride in [rng.choice([x for x in range(82) if gcd(82,x)==1]),
                                           rng.randrange(2,82,2),41,0]:
                                offset,init,fb,ci=rng.randrange(82),rng.randrange(82),rng.randrange(2),rng.randrange(4)
                                print(total,stride,offset,init,fb,[0,1,0,2][ci],file=examples)
                                key = [rng.randrange(82) for _ in range(134)]
                                for L in [96,100,115,99,134,121,116,117,111]:
                                    r=init
                                    events=[]
                                    for k in key[:L]:
                                        z=(rng.choice(CODES[ci])+k)%82
                                        y=t[r][z]
                                        events.append(y)
                                        r=(stride*(z if fb else y)+offset)%82
                                    print(*events,file=examples)
                        total+=1
    assert total==1324
    # Functions here are the full ordered list of 82 next inverse
    # rows, independent of any particular wire. The reset row may
    # be selected from any bank that admits that exact same list.
    counts=[]
    for group,n,mult in zip(aliases,[82,41,2,1],[3280,1640,2,1]):
        counts.append(dict(image=n,classes=len(group),functions=mult*len(group),
                           with_reset=mult*sum(map(len,group.values()))))
    out=dict(variants=total,distinct_banks=len(seen),row_count=len(index),aliases=counts,timing=clock.check())
    save('address_input',out)
    print(out)


if __name__=='__main__':
    make()
