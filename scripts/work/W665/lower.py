"""K: certify forced common strings from counts without graph traversal."""
from collections import Counter
import json
import time
import primary as p
from audit665 import parse
from exchange import grams
from triples import size,trails


def bounds(vertices,edges,h):
    v,e=Counter(vertices),Counter(edges)
    total=0
    values=[]
    # h-3 edges, h-4 interior vertices. Debit all edge tails first,
    # then refund the initial vertex of each tested substring.
    k=h-3
    for j,(a,b) in enumerate(zip(vertices,edges)):
        total+=e[b]-v[a]
        if j>=k:
            total-=e[edges[j-k]]-v[vertices[j-k]]
        if j>=k-1:
            values.append(total+v[vertices[j+1-k]])
    return values


def finite():
    classes=words=0
    for n in (24,32,40,48):
        h=n//4+1
        for i in range(64):
            r=p.rng(f'finite-{n}',i)
            x=''.join(r.choice('ABC') for _ in range(n))
            q=size(x,3)
            if q>1024:
                continue
            v=grams(x,3)
            values=bounds(v,grams(x,4),h)
            required=list(zip(grams(x,h),values))
            for path in trails(v):
                y=x[:2]+''.join(w[-1] for w in path)
                count=Counter(grams(y,h))
                assert all(count[g]>=b for g,b in required)
                words+=1
            classes+=1
    return [classes,words]


def main():
    before=time.process_time()
    tiny=finite()
    first={}
    for line in (p.BULK/'paths0.txt').open():
        if line.startswith('m'):
            _,n,r,seq,_=line.split()
            first[int(n),int(r)]=seq
    by_length={}
    book=parse()
    for n in p.N:
        counts=Counter()
        extra=[]
        for r in range(17,51):
            x=book[r]
            V,E=grams(x,3),grams(x,4)
            for i,c in enumerate(first[n,r]):
                m=max(bounds(V[i:i+n-2],E[i:i+n-3],n//4+1))
                if c=='B':
                    assert m>=1
                    counts['forced']+=1
                elif m>=1:
                    assert c!='Y'
                    counts['additional']+=1
                    extra.append([r,i,m])
                counts['certified']+=m>=1
                counts['multiple']+=m>=2
                counts['total']+=1
        by_length[n]=dict(counts=counts,extra=extra)
        print(n,counts,flush=True)
    p.save(p.OUT/'lower.json',dict(tiny=tiny,results=by_length))
    print('CPU',time.process_time()-before)


if __name__=='__main__':
    main()
