"""Generate exact-window controls by counting allowed name permutations."""
from collections import Counter
from functools import lru_cache
import math
from conditional import groups,test
from data815 import L,CORE,base,select,detector
from search import cap
from run import save, Timer


def counter(admissible):
    n=len(admissible)
    ALL=(1<<n)-1
    @lru_cache(None)
    def count(k,unused):
        if k==n or admissible[k]==ALL:
            return math.factorial(n-k)
        candidates=unused&admissible[k]
        ways=0
        while candidates:
            mask=candidates&-candidates
            ways+=count(k+1,unused^mask)
            candidates-=mask
        return ways
    return count


def sampler(allowed):
    size=len(allowed)
    full=(1<<size)-1
    order=sorted(range(size),key=lambda j:bin(allowed[j]).count('1'))
    a=[allowed[j] for j in order]
    count=counter(a)
    total=count(0,full)
    assert total>0
    # Invert the direction of the matching as a separate count.
    transpose=sorted([sum(1<<j for j,v in enumerate(a) if v>>k&1)
                      for k in range(size)],key=lambda x:bin(x).count('1'))
    alt=counter(transpose)
    assert alt(0,full)==total
    alt.cache_clear()

    def draw(rng):
        out=[-1]*size
        available=full
        v=rng.randrange(total)
        for k,r in enumerate(order):
            choices=available & a[k]
            while choices:
                mask=choices&-choices
                ways=count(k+1,available^mask)
                if v<ways:
                    out[r]=mask.bit_length()-1
                    available^=mask
                    break
                v-=ways
                choices-=mask
        assert not available and v==0
        return out
    return draw,total


def init(hits):
    sig={}
    controls={}
    for p,c in CORE:
        r=L.EYES[p]
        eq=groups(r[c:c+28])
        for a,b,d,x,y in hits:
            if p==a:
                sig[p,x,y]=groups(r[x:y])
            if p==b:
                sig[p,x+d,y+d]=groups(r[x+d:y+d])
        def valid(source,name):
            for j in source:
                if (j==0 and name==r[c-1]) or (j==27 and name==r[c+28]):
                    return False
                for q,x,y in sig:
                    if p!=q or not x<=c+j<y:
                        continue
                    for t in range(x,y):
                        if c<=t<c+28:
                            continue
                        if (r[t]==r[c+j])!=(r[t]==name):
                            return False
            return True
        controls[p]=[]
        for n in (1,2):
            subset=[v for v in eq if len(v)==n]
            values=[r[c+v[0]] for v in subset]
            edges=[sum(1<<k for k,name in enumerate(values) if valid(v,name)) for v in subset]
            draw,total=sampler(edges)
            controls[p].append((subset,values,draw,total))
    return controls,sig


def run():
    t=Timer()
    hits=detector.enumerate_intervals(L.EYES)
    controls,sig=init(hits)
    ways={L.NAMES[p]:[q[3] for q in rows] for p,rows in controls.items()}
    print(ways,t.end()['cpu'],flush=True)
    count=Counter()
    for attempt in range(200000):
        rng=base.stream('W815','matching',attempt)
        ct=[r[:] for r in L.EYES]
        for p,c in CORE:
            for locs,names,draw,total in controls[p]:
                for a,i in zip(locs,draw(rng)):
                    for j in a:
                        ct[p][c+j]=names[i]
        count['draw']+=1
        if detector.enumerate_intervals(ct)!=hits:
            continue
        assert select(ct)[0]=={CORE:28}
        assert all(groups(ct[p][a:b])==v for (p,a,b),v in sig.items())
        for p,c in CORE:
            assert Counter(ct[p])==Counter(L.EYES[p])
            assert groups(ct[p][c:c+28])==groups(L.EYES[p][c:c+28])
            assert ct[p][c-1]!=ct[p][c] and ct[p][c+27]!=ct[p][c+28]
        ge=test(ct,CORE,1)
        if ge or count['n']<50:
            assert test(ct,CORE,0)==ge
            count['audit']+=1
        count['n']+=1
        count['ge39']+=ge
        if count['n']%500==0:
            print(count,t.end()['cpu'],flush=True)
        if count['n']==1999:
            break
    tail=(count['ge39']+1)/2000 if count['n']==1999 else None
    print(count,tail,flush=True)
    save('matching',dict(ways=ways,counts=count,tail=tail,timing=t.end()))


if __name__=='__main__':
    cap()
    run()
