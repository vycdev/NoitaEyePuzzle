"""Preserve all original detector intervals and their full repeat positions."""
from collections import Counter,defaultdict
from conditional import groups,test
from data815 import L,CORE,base,select,detector
from search import cap
from run import save, Timer


def run():
    t=Timer()
    hits=detector.enumerate_intervals(L.EYES)
    assert len(hits)==18
    spans=defaultdict(set)
    for p,q,d,a,b in hits:
        spans[p].add((a,b))
        spans[q].add((a+d,b+d))
    fixed={}
    blocks={}
    signatures={}
    for p,c in CORE:
        r=L.EYES[p]
        eq=groups(r[c:c+28])
        must=set()
        for a,b in spans[p]:
            signatures[p,a,b]=groups(r[a:b])
            for i in range(max(a,c),min(b,c+28)):
                if any(r[i]==r[j] and not c<=j<c+28 for j in range(a,b)):
                    must.add(r[i])
        fixed[L.NAMES[p]]=sorted(must)
        blocks[p]=[[v for v in eq if len(v)==n and r[c+v[0]] not in must] for n in (1,2)]
    count=Counter()
    for attempt in range(200000):
        count['draw']+=1
        rng=base.stream('W815','windows',attempt)
        ct=[r[:] for r in L.EYES]
        for p,c in CORE:
            for v in blocks[p]:
                for a,b in zip(v,rng.sample(v,len(v))):
                    for j in a:
                        ct[p][c+j]=L.EYES[p][c+b[0]]
        if any(ct[p][c-1]==ct[p][c] or ct[p][c+27]==ct[p][c+28] for p,c in CORE):
            count['boundary']+=1
            continue
        if not all(groups(ct[p][a:b])==sig for (p,a,b),sig in signatures.items()):
            count['pattern']+=1
            continue
        if detector.enumerate_intervals(ct)!=hits:
            count['hits']+=1
            continue
        assert select(ct)[0]=={CORE:28}
        for p,c in CORE:
            assert Counter(ct[p])==Counter(L.EYES[p])
            assert groups(ct[p][c:c+28])==groups(L.EYES[p][c:c+28])
        k=test(ct,CORE,1)
        if k or count['n']<50:
            assert test(ct,CORE,0)==k
            count['audit']+=1
        count['n']+=1
        count['ge39']+=k
        if count['n']%500==0:
            print(fixed,count,t.end()['cpu'],flush=True)
        if count['n']==1999:
            break
    tail=(count['ge39']+1)/2000 if count['n']==1999 else None
    print(fixed,count,tail,flush=True)
    save('windows',dict(fixed=fixed,counts=count,tail=tail,timing=t.end()))


if __name__=='__main__':
    cap()
    run()
