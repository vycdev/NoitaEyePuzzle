"""Re-enumerate fixed-offset W799 triples, compare marks on overlaps."""
from collections import defaultdict, Counter
from itertools import combinations, permutations,product
from data815 import base, select
from search import cap,table
from run import save, Timer
from census import focus_cases
from joint import patterns
from unrestricted import all_tests


def choices(ct,core,ps):
    # All legal staggered orders and shifts at the supplied offsets.
    # Slice each pair to its overlap so the native tables use local time.
    choices=[[-1]+list(range(s,s+n)) for s,n in zip(base.START,base.WIDTH)]
    for order in permutations(ps):
        origin=[dict(core)[p] for p in order]
        lo=max(50-c-s for c,s in zip(origin,base.START))
        hi=min(len(ct[p])-c-s-n for p,c,s,n in zip(order,origin,base.START,base.WIDTH))
        for shift in range(lo,hi+1):
            loc=tuple((p,c+shift) for p,c in zip(order,origin))
            tabs={}
            for i,j in combinations(range(3),2):
                start=max(base.START[i],base.START[j])
                end=min(base.START[i]+base.WIDTH[i],base.START[j]+base.WIDTH[j])
                u,v=loc[i],loc[j]
                f=table(*(bytes(ct[p][c+start:c+end]) for p,c in (u,v)),alt=1)
                def idx(x):
                    return x-start+1 if start<=x<end else 0
                tabs[i,j]={x:{y for y in choices[j] if (x!=y or x==-1)
                              and f[idx(x)*(end-start+1)+idx(y)]==2} for x in choices[i]}
                if not any(tabs[i,j].values()):
                    break
            else:
                for a in choices[0]:
                    for b in tabs[0,1][a]:
                        for d in tabs[0,2][a]&tabs[1,2][b]:
                            yield loc,(a,b,d)


def encode(loc,cuts):
    return tuple(sorted((p,c+s,c+s+n,c+x) for (p,c),s,n,x in zip(loc,base.START,base.WIDTH,cuts)))


def projected(events,shared):
    return sorted(set(tuple(t for p,s,e,t in v if p in shared) for v in events))


def indices(faces,origins):
    # Forbid by a mark on a covered but unmarked cell in the opposite face,
    # and by two different panels using the same template column.
    masks=[]
    for group in faces:
        marked=defaultdict(int)
        clean=defaultdict(int)
        clock=defaultdict(int)
        for k,r in enumerate(group):
            mask=1<<k
            for p,s,e,t in r:
                marked[p,t]|=mask
                clock[t-origins[p]]|=mask
                for c in range(s,e):
                    if c!=t:
                        clean[p,c]|=mask
        masks.append((marked,clean,clock))
    relations={}
    for i,j in combinations(range(4),2):
        data=[]
        marked,clean,clock=masks[j]
        for r in faces[i]:
            bad=0
            for p,s,e,t in r:
                bad|=clean[p,t]
                bad|=clock[t-origins[p]] & ~marked[p,t]
                for c in range(s,e):
                    if c!=t:
                        bad|=marked[p,c]
            data.append(((1<<len(faces[j]))-1)&~bad)
        relations[i,j]=data
    return relations


def bits(x):
    while x:
        h=x&-x
        yield h.bit_length()-1
        x-=h


def consistent(a,b,origins):
    for p,s,e,t in a:
        for q,u,v,w in b:
            if p==q and t!=w and (s<=w<e or u<=t<v):
                return False
            if p!=q and t-origins[p]==w-origins[q]:
                return False
    return True


def join_all(faces,origins):
    order=sorted(range(4),key=lambda j:len(faces[j]))
    groups=[faces[j] for j in order]
    m=indices(groups,origins)
    counts={}
    for (i,j),rows in m.items():
        key=tuple(sorted((order[i],order[j])))
        size=sum(bin(x).count('1') for x in rows)
        counts[key]=size
        # Independently enumerate the small joins and every empty projection.
        if not size or len(groups[i])*len(groups[j])<100000:
            assert size==sum(consistent(a,b,origins) for a,b in product(groups[i],groups[j]))
    hist=Counter()
    example=None
    for a,row in enumerate(m[0,1]):
        for b in bits(row):
            h=m[0,3][a]&m[1,3][b]
            if not h:
                continue
            for c in bits(m[0,2][a]&m[1,2][b]):
                for d in bits(h&m[2,3][c]):
                    v=[g[q] for g,q in zip(groups,(a,b,c,d))]
                    assert all(consistent(x,y,origins) for x,y in combinations(v,2))
                    n=len({(p,t) for r in v for p,s,e,t in r})
                    hist[n]+=1
                    if n==min(hist):
                        example=v
    return dict(pairs=sorted(counts.items()),hist=hist,example=example)


def run():
    t=Timer()
    data={}
    for name,ct,tx,info in focus_cases():
        core=next(iter(select(ct)[0]))
        faces=list(combinations(sorted(dict(core)),3))
        v=[set(choices(ct,core,x)) for x in faces]
        reference=all_tests(ct,False)[1]
        assert set.union(*v)=={(loc,cuts) for loc in reference for cuts in patterns(ct,loc)}
        groups=[sorted(encode(loc,cuts) for loc,cuts in f) for f in v]
        result=join_all(groups,dict(core))
        if name=='eyes':
            certificate=[projected(groups[i],(4,7)) for i in (0,2)]
            assert set(certificate[0]).isdisjoint(certificate[1])
            result['E3_W4']=certificate
            print('projection',list(map(len,certificate)),flush=True)
        print(name,result['pairs'],result['hist'],t.end()['cpu'],flush=True)
        data[name]=result
        save('overlap',dict(cases=data,timing=t.end()))


if __name__=='__main__':
    cap()
    run()
