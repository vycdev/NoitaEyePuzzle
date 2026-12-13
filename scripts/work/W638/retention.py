from draws import *
import math,time
from collections import Counter
from itertools import product


def bareiss(matrix):
    a=[v[:] for v in matrix]
    prev=1
    for i in range(len(a)):
        p=a[i][i]
        assert p>0
        for j in range(i+1,len(a)):
            for k in range(i+1,len(a)):
                q,r=divmod(a[j][k]*p-a[i][k]*a[j][i],prev)
                assert r==0
                a[j][k]=q
        prev=p
    return prev


def modular(seq,p):
    names=sorted(set(seq)-{seq[-1]},reverse=True)
    loc={x:i for i,x in enumerate(names)}
    a=[[0]*len(names) for _ in names]
    for x,y in zip(seq,seq[1:]):
        if x in loc:
            a[loc[x]][loc[x]]+=1
            if y in loc:a[loc[y]][loc[x]]-=1
    det=1
    for i in range(len(a)):
        pivot=next((j for j in range(i,len(a)) if a[j][i]%p),None)
        if pivot is None:return 0
        if pivot!=i:
            a[i],a[pivot]=a[pivot],a[i]
            det=-det
        det=det*a[i][i]%p
        inv=pow(a[i][i],-1,p)
        for j in range(i+1,len(a)):
            if not a[j][i]:continue
            t=a[j][i]*inv%p
            a[j]=[(v-t*w)%p for v,w in zip(a[j],a[i])]
    return det


def paths(seq):
    root=seq[-1]
    names=sorted(set(seq)-{root})
    degree=Counter(seq[:-1])
    edges=Counter(zip(seq,seq[1:]))
    trees=bareiss([[degree[x] if x==y else -edges[x,y] for y in names] for x in names])
    if len(seq)>8:
        for p in (1000000007,1000000009,998244353):
            assert modular(seq,p)==trees%p
    count,rem=divmod(trees*math.prod(math.factorial(degree[x]-int(x!=root)) for x in set(seq)),
                     math.prod(math.factorial(m) for m in edges.values()))
    assert not rem and count>0
    return count


def main():
    start=time.process_time()
    tiny=0
    for n in range(2,9):
        groups=Counter()
        for seq in product(range(3),repeat=n):
            if all(x!=y for x,y in zip(seq,seq[1:])):
                groups[seq[0],seq[-1],tuple(sorted(zip(seq,seq[1:])))] += 1
        for (x,y,edges),num in groups.items():
            left=Counter(edges)
            def walk(v,prefix):
                nonlocal tiny
                if len(prefix)==n:
                    assert v==y and paths(prefix)==num
                    tiny+=1
                    return
                for w in range(3):
                    if left[v,w]:
                        left[v,w]-=1
                        walk(w,prefix+[w])
                        left[v,w]+=1
            walk(x,[x])
    assert tiny==762
    data=[]
    for i,c in enumerate(generate(sources()[0],'development',False)):
        w=c['wire']
        counts=[paths(b[24:]) for b in w]
        coeff=[1]
        for m in counts:
            coeff=[u*(m-1)+v for u,v in zip(coeff+[0],[0]+coeff)]
        total=math.prod(counts)
        assert sum(coeff)==total
        samplers=[samples.EulerSampler(b[24:]) for b in w]
        distances=[]
        for j in range(256):
            rng=rng_for('W638','retention',i,j)
            alt=[b[:24]+s.draw(rng) for b,s in zip(w,samplers)]
            distances.append(hamming(w,alt))
        hits=sum(d>=199 for d in distances)
        p=sum(coeff[3:])/total
        upper=p/((.05/4)**(1/256)-1/total) if hits==256 else None
        print(i,counts,hits,min(distances),p,upper,flush=True)
        data.append(dict(counts=counts,frequencies=coeff,accepted=hits,minimum=min(distances),
                         unconditional=p,upper=upper))
    write(OUT/'retention.json',dict(cpu=time.process_time()-start,tiny=tiny,data=data))


if __name__=='__main__':main()
