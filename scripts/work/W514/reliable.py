"""Exact union closure for any number of fixed binary predictions."""
from design import *
from operator import or_
from functools import reduce

def solve(split):
    start=perf_counter()
    s,rows=load(split)
    y=s[:,a]==s[:,b]
    vote=y.sum(0)>120
    valid=np.flatnonzero((y!=vote).sum(0)<=12)
    loss=defaultdict(list)
    for k in valid:
        loss[sum(1<<int(i) for i in np.flatnonzero(y[:,k]!=vote[k]))].append(int(k))
    # Forward closure in increasing question order.
    sets={0}
    for x in sorted(loss):
        sets.update([x|z for z in sets if (x|z).bit_count()<=12])
        if len(sets)>5000000:raise ValueError('state cap')
    # Check closure under every addition. Certify reachability using
    # all generators contained in a state, independently of traversal.
    designs={}
    for z in sets:
        subset=[]
        found=0
        for x,group in loss.items():
            w=x|z
            assert w.bit_count()>12 or w in sets
            if w==z:
                subset.extend(group)
                found|=x
        assert found==z
        designs[z]=sorted(subset)
    # Score as candidate collision sets. Include every retained packet.
    masks=defaultdict(int)
    chunks=[]
    shift=0
    loose=0
    for i,r in enumerate(rows):
        bits=(r.T[a[valid]]==r.T[b[valid]])!=vote[valid,None]
        bits[y[i,valid]!=vote[valid]]=False
        loose+=int(bits.any(0).sum())
        packed=np.packbits(bits,axis=1,bitorder='little')
        chunks.append(packed)
        shift+=packed.shape[1]*8
    for k,row in zip(valid,np.concatenate(chunks,axis=1)):
        masks[k]=int.from_bytes(row,'little')
    assert reduce(or_,masks.values(),0).bit_count()==loose
    d=[x.shape[1]*8 for x in chunks]
    packet=[((1<<n)-1)<<sum(d[:i]) for i,n in enumerate(d)]
    def score(z):
        good=reduce(or_,(masks[k] for k in designs[z]),0)
        while z:
            bit=z&-z
            good&=~packet[bit.bit_length()-1]
            z-=bit
        return good.bit_count()
    def direct(design):
        hits=lost=0
        for i,r in enumerate(rows):
            if np.any(y[i,design]!=vote[design]):
                lost|=1<<i
                continue
            fail=np.zeros(len(r),bool)
            for k in design:fail|=(r[:,a[k]]==r[:,b[k]])!=vote[k]
            hits+=int(fail.sum())
        return lost,hits
    hit={z:score(z) for z in sets}
    profile=[]
    for limit in range(13):
        menu=[z for z in sets if z.bit_count()<=limit]
        best=max(menu,key=lambda z:(hit[z],-z))
        most=max(menu,key=lambda z:(len(designs[z]),-z))
        for z in (best,most):
            assert direct(designs[z])==(z,hit[z])
        profile.append(dict(limit=limit,states=len(menu),kills=hit[best],pairs=designs[best],
                            lost=[i for i in range(240) if best>>i&1],largest=designs[most]))
    result=dict(eligible=len(valid),any_union=loose,states=len(sets),profile=profile,
                D=sum(map(len,rows)),seconds=perf_counter()-start)
    t.save(OUT/f'{split}_reliable.json',result)
    print(split,{k:v for k,v in result.items() if k!='profile'},profile[-1])

if __name__=='__main__':solve(sys.argv[1])
