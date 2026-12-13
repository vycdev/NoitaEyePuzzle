from shared import common
from ranks import *
from counts import universal,certify
from itertools import product
from functools import lru_cache
import random

def profiles():
    return [(a,b,c,d,27-a-b-c-d) for a,b,c,d in product(range(28),repeat=4)
            if a+b+c+d<=27 and 4*a+3*b+2*c+d==52]

def lengths(p):
    return [i for i,n in enumerate(p,1) for _ in range(n)]

def options(b):
    rare=[i for i in range(83) if any(w.count(i)>4 for w in b)]
    codes=np.fromfile(BULK/'arm1',dtype='<u8')
    flags=np.fromfile(BULK/'shared.bin',dtype=np.uint8)
    lut=np.zeros(84,dtype=bool)
    lut[np.array(rare)+1]=True
    select=np.zeros(len(codes),dtype=bool)
    for i in range(5):select|=lut[(codes>>(7*i))&127]
    allopts=[]
    for f in (0,1):
        choices={a:[] for a in rare}
        for c in codes[select&(flags>=f)].tolist():
            row=sorted(labels(c))
            for a in row:
                if a in choices:choices[a].append(row)
        allopts.append(choices)
    return rare,allopts

def try_profile(p,rare,menu,b,mode,rng):
    # mode 0 free, 1 common phase, 2 universal
    @lru_cache(None)
    def good(row):
        if mode==2:return all(universal([w.count(a) for a in row],True) for w in b)
        if mode==1:return bool(common([[a for a in w if a in row] for w in b],list(row),False))
        return all(pads(w,list(row),True) for w in b)
    start=time.monotonic()
    for attempt in range(200):
        if time.monotonic()-start>2:break
        remaining=set(range(83))
        sizes=lengths(p)
        cover=[]
        while remaining.intersection(rare):
            pivot=min(remaining.intersection(rare),key=lambda a:(len(menu[a]),a))
            if mode==2:row=[pivot]
            else:
                choices=[r for r in menu[pivot] if len(r) in sizes and remaining.issuperset(r)]
                if not choices:break
                k=rng.choice(sorted({len(r) for r in choices})) if attempt else min(map(len,choices))
                row=rng.choice([r for r in choices if len(r)==k])
            remaining.difference_update(row)
            cover.append(row)
            sizes.remove(len(row))
        if remaining.intersection(rare):continue
        for k in sorted(sizes,reverse=True):
            for _ in range(32):
                row=tuple(sorted(rng.sample(sorted(remaining),k)))
                if good(row):
                    remaining.difference_update(row)
                    cover.append(list(row))
                    break
            else:break
        if not remaining:
            assert sorted(map(len,cover))==lengths(p)
            return cover
    return None

def main():
    start=time.monotonic()
    b=physical_bodies()
    rare,opts=options(b)
    cases=[]
    rng=random.Random(595123)
    totals=Counter()
    for i,p in enumerate(profiles()):
        shared=try_profile(p,rare,opts[1],b,1,rng)
        free=None if shared else try_profile(p,rare,opts[0],b,0,rng)
        uni=try_profile(p,rare,opts[1],b,2,rng) if p[0]>=9 else None
        cases.append([p,shared,free,uni])
        totals['shared']+=bool(shared)
        totals['free']+=bool(shared or free)
        totals['universal']+=bool(uni)
        if i%100==0:print(i,totals,flush=True)
    save('profiles',dict(totals=totals,records=cases,seconds=time.monotonic()-start))
    print(totals)
if __name__=='__main__':main()
