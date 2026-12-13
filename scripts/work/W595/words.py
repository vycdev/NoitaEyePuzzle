from common import *
from itertools import permutations, product

def literal(k,t):
    blocks=set(permutations(list(range(k))*t))
    L=k*t
    table=Counter()
    for cut in range(L):
        prefixes={()}
        for size in range(9):
            if size:
                start=(cut+size-1)%L
                prefixes=grow(prefixes,blocks,start)
            for w in prefixes:
                table[w]|=1<<cut
    return table

def grow(prefixes,blocks,start):
    out=set()
    for p in prefixes:
        l=min(start,len(p))
        for b in blocks:
            if l==0 or p[-l:]==b[start-l:start]:
                out.add(p+(b[start],))
    return out

def spread(w,k,lead=2):
    for v in product(range(lead+1),repeat=k):
        if min(v): continue
        a=list(v)
        for x in w:
            a[x]+=1
            if max(a)-min(a)>lead: break
        else: return v

def run(k,t):
    start=time.monotonic()
    words=[w for n in range(9) for w in product(range(k),repeat=n)]
    raw=''.join(' '.join(map(str,[k,t,len(w),*w]))+'\n' for w in words)
    masks=list(map(int,subprocess.check_output([BULK/'menu','words'],input=raw.encode()).split()))
    expected=literal(k,t)
    assert len(masks)==len(words)
    counts=Counter()
    first={}
    for w,mask in zip(words,masks):
        assert mask==expected[w],(w,mask,expected[w])
        v=spread(w,k,t)
        assert not mask or v is not None
        for free in (0,1):
            good=bool(mask if free else mask&1)
            assert bool(pads(w,list(range(k)),free,t))==good
            key=f'{free}_{int(good)}_{int(v is not None)}'
            counts[key]+=1
            if key not in first and set(w)==set(range(k)):first[key]=[w,v,mask]
    return dict(k=k,t=t,words=len(words),cuts=len(words)*k*t,counts=counts,first=first,seconds=time.monotonic()-start)

if __name__=='__main__':
    data=[run(k,2) for k in (3,2,1)]
    print(data)
    save('words',data)
