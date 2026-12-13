"""Finite source ambiguity with fixed pair and free initial."""
from collections import defaultdict, Counter
from windows import *
from itertools import product


def occurrences(runos,size):
    loc=defaultdict(list)
    for n,r in runos.items():
        for i in range(len(r)-size+1):
            loc[r[i+1:i+size]].append((r[i],n,i))
    return loc


def candidates(left,right,size):
    out=defaultdict(list)
    for suffix in left.keys() & right.keys():
        for (h,n,i),(k,m,j) in product(left[suffix],right[suffix]):
            if h!=k:
                out[h,k].append((n,i,m,j))
    return out


def longest(source,target):
    # At an optimal length both suffixes share a prefix and differ at the head.
    # A monotone feasibility search and a sorted contiguous prefix grouping.
    def test(d):
        index={}
        for n,r in source.items():
            for i in range(len(r)-d):
                key=r[i+1:i+d+1]
                index.setdefault(key,{})[r[i]]=n,i
        for m,r in target.items():
            for j in range(len(r)-d):
                key=r[j+1:j+d+1]
                if key in index:
                    for h,(n,i) in index[key].items():
                        if h!=r[j]:
                            return [n,i,m,j]
    lo,hi=0,136
    while test(hi): lo,hi=hi,hi*2
    while hi>lo+1:
        mid=(lo+hi)//2
        if test(mid): lo=mid
        else: hi=mid
    n,i,m,j=test(lo)
    assert source[n][i]!=target[m][j]
    assert source[n][i+1:i+1+lo]==target[m][j+1:j+1+lo]
    return lo,[n,i,m,j]


def sorted_scan(all_bands):
    # For each left and right band count differing-head pairs within equal
    # suffix blocks. Repeat with doubled sort keys if a longest tie is censored.
    names=list(all_bands)
    width=136
    while True:
        tuples=sorted((r[i+1:i+width+1],name,r[i]) for name,runos in all_bands.items()
                      for r in runos.values() for i in range(len(r)-1))
        best=Counter()
        previous={name:[] for name in names}
        # Last two distinct heads suffice for the nearest previous different head.
        for s,name,h in tuples:
            for other,ps in previous.items():
                if not ps: continue
                a=ps[0] if ps[0][0]!=h else ps[1] if len(ps)>1 else None
                if a is None: continue
                key=tuple(sorted((name,other)))
                d=best[key]
                if len(s)<=d or len(a[1])<=d or s[:d+1]!=a[1][:d+1]: continue
                while d<min(len(s),len(a[1])) and s[d]==a[1][d]: d+=1
                best[key]=d
            previous[name]=[(h,s)]+[p for p in previous[name] if p[0]!=h][:1]
        if max(best.values())<width: return best
        width*=2


def feasible(choices,left,right,h,k):
    order=sorted(LENGTHS,key=lambda l:len(choices[l][h,k]))
    nodes=0
    used=[]
    def visit():
        nonlocal nodes
        nodes+=1
        if nodes>1000000: raise TimeoutError
        if len(used)==9:
            windows=sorted(used,key=lambda x:LENGTHS.index(x[0]))
            plain=[left[n][i:i+l] for l,n,i,m,j in windows]
            alt=[right[m][j:j+l] for l,n,i,m,j in windows]
            for p in KEYS:
                wire=emit(plain,(*p,h))
                if samples.full(wire):
                    assert audit.forward(alt,(*p,k))==wire
                    return [list(p),windows]
            return
        l=order[len(used)]
        for n,i,m,j in choices[l][h,k]:
            if all((n!=a or i>=b+d or i+l<=b) and (m!=c or j>=e+d or j+l<=e)
                   for d,a,b,c,e in used):
                used.append((l,n,i,m,j))
                w=visit()
                if w:return w
                used.pop()
    try: return visit()
    except TimeoutError:return 'UNKNOWN'


def run():
    start=time.process_time()
    corpora=dict(bands(sources()[0]))
    check=sorted_scan(corpora)
    results={}
    for a,left in corpora.items():
        for b,right in corpora.items():
            if b<a:continue
            longest_match,ex=longest(left,right)
            assert longest_match==check[a,b]
            pool={l:candidates(occurrences(left,l),occurrences(right,l),l)
                  if l-1<=longest_match else {} for l in LENGTHS}
            shared=set.intersection(*(set(d) for d in pool.values()))
            witnesses={f'{h},{k}':feasible(pool,left,right,h,k) for h,k in sorted(shared)}
            row=dict(longest=longest_match,example=ex,common=len(shared),
                     counts=[sum(map(len,d.values())) for d in pool.values()],witnesses=witnesses)
            results[a+'-'+b]=row
            print(a,b,longest_match,len(shared),flush=True)
    write(OUT/'heads.json',dict(cpu=time.process_time()-start,results=results))


if __name__=='__main__': run()
