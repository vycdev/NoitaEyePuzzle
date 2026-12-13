"""Count directed trails exactly, and lower-bound the distance-qualified set."""
from windows import *
from math import factorial,prod
from collections import Counter
from itertools import combinations,product


def determinant(mat):
    a=[row[:] for row in mat]
    d=1
    for k in range(len(a)-1):
        assert a[k][k]>0
        for i in range(k+1,len(a)):
            for j in range(k+1,len(a)):
                a[i][j]=(a[i][j]*a[k][k]-a[i][k]*a[k][j])//d
        d=a[k][k]
    return a[-1][-1] if a else 1


def check(matrix,p):
    a=[list(r) for r in zip(*matrix)]
    d=1
    while a:
        pivot=next((i for i,r in enumerate(a) if r[-1]%p),None)
        if pivot is None:return 0
        if pivot!=len(a)-1:
            a[-1],a[pivot]=a[pivot],a[-1]
            d=-d
        last=a.pop()
        d=d*last[-1]%p
        inv=pow(last[-1],-1,p)
        for row in a:
            scale=row.pop()*inv%p
            if scale:
                for i in range(len(row)):row[i]=(row[i]-scale*last[i])%p
    return d


def count(seq):
    edges=Counter(zip(seq,seq[1:]))
    labels=sorted(set(seq)-{seq[-1]})
    deg=Counter(seq[:-1])
    mat=[[deg[x]*(x==y)-edges[x,y] for y in labels] for x in labels]
    trees=determinant(mat)
    bound=prod(deg[x] for x in labels)
    assert 1<=trees<=bound
    modulus=1
    for p in (2147483647,1000000007,1000000009,998244353):
        assert check(mat,p)==trees%p
        modulus*=p
        if modulus>bound:break
    assert modulus>bound
    total=trees*prod(factorial(deg[x]-(x!=seq[-1])) for x in set(seq))
    same=prod(factorial(x) for x in edges.values())
    assert total%same==0
    return total//same


def tiny():
    counts=Counter()
    for seq in product(range(3),repeat=8):
        if any(x==y for x,y in zip(seq,seq[1:])): continue
        counts[seq[0],seq[-1],tuple(sorted(zip(seq,seq[1:])))]+=1
    for seq in product(range(3),repeat=8):
        if any(x==y for x,y in zip(seq,seq[1:])): continue
        assert count(seq)==counts[seq[0],seq[-1],tuple(sorted(zip(seq,seq[1:])))]
    return len(counts)


def run():
    start=time.process_time()
    tinyclasses=tiny()
    books=sources()[0]
    cases=generate(books,'development',False)
    results=[]
    grid={tuple(r[:4]):r[4:] for r in read(OUT/'trails.json')['results']}
    for r in read(OUT/'pruned.json')['results']:
        if r[4]!='cap':grid[tuple(r[:4])]=r[4:]
    for i,c in enumerate(cases):
        wire=c['wire']
        p=KEYS.index(tuple(c['key'][:2]))
        counts=[count(row[24:]) for row in wire]
        total=prod(counts)
        pool=[t['wire'] for t in c['twins']]
        for j in range(32):
            rng=rng_for('W623','space',i,j)
            pool.append([r[:24]+samples.EulerSampler(r[24:]).draw(rng) for r in wire])
        lower=0
        example=None
        for j,twin in enumerate(pool):
            dist=[sum(a!=b for a,b in zip(u,v)) for u,v in zip(wire,twin)]
            for mask in range(512):
                if sum(d for k,d in enumerate(dist) if mask>>k&1)>=199:
                    free=prod(c for k,c in enumerate(counts) if not mask>>k&1)
                    if free>lower:
                        lower=free
                        example=[j,mask,dist]
        same=sum(total//prod(counts[k] for k in three) for three in combinations(range(9),3))
        hits=0
        caps=[]
        for q,pair in enumerate(KEYS):
            prefix=audit.invert([r[:25] for r in wire],(*pair,0))
            if max(map(max,prefix))>=29:continue
            summary=grid[i,p,q,29]
            if summary[0]=='cap':
                caps.append(q)
                hits+=total
            else:
                hits+=summary[-1]
        assert lower>1
        row=dict(index=i,p=p,counts=counts,total=total,lower=lower,example=example,
                 letters=hits,caps=caps,three=same,letters_bound=min(1,hits/(lower-1)),
                 intact_bound=min(1,same/(lower-1)))
        results.append(row)
        print(i,example,row['letters_bound'],row['intact_bound'],caps,flush=True)
    write(OUT/'space.json',dict(cpu=time.process_time()-start,tiny=tinyclasses,results=results))


if __name__=='__main__':run()
