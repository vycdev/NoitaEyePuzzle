"""Upper and lower set certificates on all 2^15 subsets of whole stretches."""
from breaks import *
import hashlib

WIDTH=15
FULL=(1<<WIDTH)-1
ALL=(1<<(FULL+1))-1
# Bits are indexed by subset mask. The i-th filter retains exactly masks
# containing stretch i+1.
FILTER=[(ALL//((1<<(2<<i))-1))*(((1<<(1<<i))-1)<<(1<<i)) for i in range(WIDTH)]
assert all(FILTER[i].bit_length()==FULL+1 for i in range(WIDTH))

def below(mask):
    ans=ALL
    for i in range(WIDTH):
        if not (mask>>i)&1:ans&=~FILTER[i]
    return ans

def above(mask):
    ans=ALL
    for i in range(WIDTH):
        if (mask>>i)&1:ans&=FILTER[i]
    return ans

@functools.lru_cache(None)
def runs(mask):
    e=[(160*p+a+j,160*q+b+j) for i,(p,a,q,b,n) in enumerate(w.SPANS)
       if mask>>i&1 for j in range(n)]
    return geometry(e)

def indices(mask):
    return [i+1 for i in range(WIDTH) if mask>>i&1]

def nbits(m):return bin(m).count('1')

def search(route,rows,decks,deadline,eye):
    start=time.process_time()
    rejected=accepted=skipped=0
    yes=set()
    no=set()
    decisions=0
    order=[9,5,1,0,2,3,4,6,7,8,10,11]
    if route=='events':order=[5,9,1]+order[3:][::-1]
    def decide(mask):
        nonlocal rejected,accepted,skipped,decisions
        if accepted>>mask&1:return True
        if rejected>>mask&1:return False
        if skipped>>mask&1:return None
        spans=runs(mask)
        unknown=False
        for c in order:
            cell=CELLS[c]
            st,fr,inv=cell
            remaining=deadline-time.process_time()
            if remaining<.02:raise TimeoutError
            shifted=[(p,a-fr,q,b-fr,n) for p,a,q,b,n in spans]
            m,tr=solve(route,body(rows,fr),shifted,st,inv,bar(decks[st],fr),
                       budget=min(remaining,1. if eye else .12))
            decisions+=1
            if m['status']<0:unknown=True
            if tr:
                d=replay(rows,decks,cell,tr,ranges=shifted)
                assert not d['failed'] and not d['bars']
                accepted|=below(mask)
                yes.add(mask)
                assert not accepted&rejected
                return True
        if unknown:
            skipped|=1<<mask
            return None
        rejected|=above(mask)
        no.add(mask)
        assert not accepted&rejected
        return False

    drop=list(range(WIDTH))
    if route=='events':drop.reverse()
    trio=sum(1<<(j-1) for j in (9,11,14))
    try:
        # Test all immediate parents of the three indispensable links,
        # their triple and every possible fourth row before deeper tests.
        for j in [9,11,14]:decide(FULL^(1<<(j-1)))
        decide(trio)
        for i in drop:decide(trio|1<<i)
        while True:
            pending=ALL&~(accepted|rejected|skipped)
            if not pending:break
            # This unresolved mask has no larger unresolved superset.
            mask=pending.bit_length()-1
            if decide(mask) is not False:continue
            for i in drop:
                if mask>>i&1 and decide(mask^(1<<i)) is False:
                    mask^=1<<i
    except TimeoutError:
        pass
    small=sorted(x for x in no if all((accepted>>(x^(1<<i)))&1 for i in range(WIDTH) if x>>i&1))
    large=sorted(x for x in yes if all((rejected>>(x|(1<<i)))&1 for i in range(WIDTH) if not x>>i&1))
    # A separate cover by explicit antichains must decide every subset.
    if accepted|rejected==ALL:
        for lst,op,target in [(small,above,rejected),(large,below,accepted)]:
            check=0
            for m in lst:check|=op(m)
            assert check==target
    return dict(passed=nbits(accepted),failed=nbits(rejected),unknown=nbits(ALL^(accepted|rejected)),
                smallest_rejections=[indices(x) for x in small],maximal_passes=[indices(x) for x in large],
                direct_passes=len(yes),direct_rejections=len(no),calls=decisions,
                fourth=[j for j in range(1,16) if j not in (9,11,14) and rejected>>(trio|1<<(j-1))&1],
                digest=hashlib.sha256(accepted.to_bytes(4096,'little')+rejected.to_bytes(4096,'little')).hexdigest(),
                cpu=time.process_time()-start)

def main(route):
    data=packets()
    lib(route)
    out=[]
    for cases,budget in [(data[-1:],300),(data[:8],32)]:
        deadline=time.process_time()+budget
        for j,(tag,rows,decks) in enumerate(cases):
            until=time.process_time()+(deadline-time.process_time())/(len(cases)-j)
            r=search(route,rows,decks,until,tag=='eyes')
            out.append(dict(tag=tag,**r))
            print(route,tag,r['passed'],r['failed'],r['unknown'],len(r['smallest_rejections']),r['calls'],
                  round(r['cpu'],3),r['fourth'],flush=True)
    dump('lattice_'+route+'.json',dict(packets=out,heads='same bar decisions as eyes'))

if __name__=='__main__':main(sys.argv[1])
