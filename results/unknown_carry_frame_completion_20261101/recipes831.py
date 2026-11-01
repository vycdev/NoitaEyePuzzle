"""Physical tiny oracle and immutable literal recipes; no local counter imports."""
from itertools import permutations, product
from math import factorial

SHAPES = [(3,2,list(range(7)),211,3376),(3,3,[0,1,2,3,9],247,3952),(4,2,[0,1,2],125,3125)]

def retained(n):
    c=(n-1)*factorial(n-1); t=1<<(c.bit_length()-1)
    return [p for p in permutations(range(n)) if p[0]][:t]

def emit(n, initial, perms):
    carry=initial; out=[]
    for perm in perms:
        frame=[(carry+x)%n for x in perm]
        out.extend(frame); carry=frame[-1]
    return out

def tiny():
    queries=[]; expected={}; stats=[]
    for si,(n,f,lengths,ng,nq) in enumerate(SHAPES):
        bank=retained(n); groups={}; executions=0
        for initial in range(n):
            for ranks in product(range(len(bank)),repeat=f):
                wire=emit(n,initial,[bank[r] for r in ranks]); executions+=1
                for length in lengths:
                    for start in range(n*f-length+1):
                        key=(start,length,tuple(wire[start:start+length]))
                        bucket=groups.setdefault(key,{})
                        for ia in (None,initial):
                            for fa in (None,wire[-1]):
                                pair=(ia,fa)
                                if pair not in bucket: bucket[pair]=[0,[initial,list(ranks),wire]]
                                bucket[pair][0]+=1
        assert len(groups)==ng,(n,f,len(groups),ng)
        first=len(queries)
        for gi,(key,bucket) in enumerate(sorted(groups.items())):
            start,length,crop=key
            for ia in [None,*range(n)]:
                for fa in [None,*range(n)]:
                    ident=f'T{si}:{gi}:{ia}:{fa}'
                    q=dict(id=ident,n=n,f=f,start=start,crop=list(crop),names=list(range(n)),initial=ia,final=fa)
                    queries.append(q)
                    count,witness=bucket.get((ia,fa),(0,None))
                    expected[ident]=(count,witness)
        assert len(queries)-first==nq
        stats.append(dict(n=n,f=f,groups=len(groups),queries=nq,oracle_emissions=executions,
                          full_permutations_scanned=factorial(n)))
    assert len(queries)==10453
    return queries,expected,stats

def unrank_literal(n,r):
    value=r+factorial(n-1); pool=list(range(n)); out=[]
    for size in range(n,0,-1):
        d,value=divmod(value,factorial(size-1)); out.append(pool.pop(d))
    return out

def query(ident,n=3,f=2,start=0,crop=None,initial=None,final=None):
    return dict(id=ident,n=n,f=f,start=start,crop=[] if crop is None else crop,
                names=list(range(n)),initial=initial,final=final)

def fixtures():
    full=emit(3,0,[unrank_literal(3,0)]*2)
    c=18;t=16
    unused=emit(4,0,[unrank_literal(4,t),unrank_literal(4,0)])
    double=full[:]; double[3]=double[2]
    return [query('Xrepeat',crop=[1,1]),query('Xboundary',crop=double,initial=0),
            query('Xfirst',crop=[0],initial=0),query('Xunused',n=4,crop=unused,initial=0),
            query('Xfinal',crop=full,initial=0,final=(full[-1]+1)%3),
            query('Xstart',start=-1),query('Xlabel',crop=[3]),
            query('Xoverflow',start=6,crop=[0])]

def native():
    n=83; wire=emit(n,0,[unrank_literal(n,0)]*2)
    bad=wire[:];bad[1]=bad[0]
    return [query('Nfree',n=n),query('Nfixed',n=n,initial=0,final=1),
            query('Nfull',n=n,crop=wire),query('Nrepeat',n=n,crop=bad)]

def controls():
    full=emit(3,0,[unrank_literal(3,0)]*2)
    return [query('Cfree'),query('Ccorrelated',initial=0,final=0),
            query('Cfull',crop=full,initial=0),*fixtures()[2:4],fixtures()[0]]
