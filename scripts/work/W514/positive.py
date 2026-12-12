"""Price positive equality answers after revealing all correct differences."""
from design import *
from audit import endpoints
from functools import reduce
from operator import or_
from heapq import nlargest

def union(xs):
    return reduce(or_,xs,0)

def maxima(menu,cap=2000000):
    # Tie on smallest pair id. Eliminate duplicates before testing domination.
    owner={v:k for k,v in sorted(menu.items(),reverse=True) if v}
    masks=[]
    for v in sorted(owner,key=lambda x:(-x.bit_count(),owner[x])):
        if not any((u&v)==v for u in masks):masks.append(v)
    ceiling=union(masks).bit_count()
    calls=0
    selected=[]
    out=[]
    greedy=[]
    g=0
    for size in range(10):
        if size and g.bit_count()<ceiling:
            v=max(masks,key=lambda v:(g|v).bit_count())
            g|=v
            greedy.append(v)
        best=g.bit_count()
        witness=greedy[:]
        if size and selected[-1]<ceiling:
            prev=[menu[k] for k in out[-1]['witness']]
            base=union(prev)
            extra=max(masks,key=lambda v:(base|v).bit_count())
            if (extra|base).bit_count()>best:
                witness=prev+[extra]
                best=(extra|base).bit_count()
        def visit(covered,chosen,available,left):
            nonlocal calls,best,witness
            calls+=1
            if calls>cap:raise TimeoutError
            # Re-sort each suffix by marginal gain. Disjoint bound holds
            # throughout the suffix since future gains can only shrink.
            here=covered.bit_count()
            if here>best:
                best=here
                witness=chosen
            if left==0 or best==ceiling:return
            ranked=sorted([((m&~covered).bit_count(),m) for m in available],reverse=True)
            window=sum(k for k,_ in ranked[:left])
            if here+window<=best:return
            for i,(delta,v) in enumerate(ranked):
                if not delta or here+window<=best:break
                if left==1:
                    best=here+delta
                    witness=chosen+[v]
                    return
                visit(covered|v,chosen+[v],[m for k,m in ranked[i+1:] if k],left-1)
                window-=delta
                if i+left<len(ranked):window+=ranked[i+left][0]
        upper=min(ceiling,sum(m.bit_count() for m in masks[:size]))
        if best<upper and calls<=cap:
            try:
                visit(0,[],masks,size)
                upper=best
            except TimeoutError:pass
        selected.append(best)
        assert len(witness)<=size and union(witness).bit_count()==best<=upper
        out.append(dict(lower=best,upper=upper,witness=[owner[v] for v in witness],greedy=g.bit_count()))
    return out,calls,len(masks)

def packet(src,r,rng):
    # Distinct site-letter associations count both collision types.
    def distinct(v):
        return 1+(np.diff(np.sort(v,axis=1),axis=1)!=0).sum(1)
    names=distinct(128*r.astype(int)+src)
    separate=names>len(set(src))
    merge=names>distinct(r)
    assert np.all(separate|merge)
    same=src[a]==src[b]
    assert np.array_equal(merge,(r.T[a[~same]]==r.T[b[~same]]).any(0))
    x=r[~merge]
    equal=np.flatnonzero(same)
    diff=x.T[a[equal]]!=x.T[b[equal]]
    assert diff.any(0).all()
    masks={int(k):int.from_bytes(row,'little') for k,row in zip(equal,np.packbits(diff,axis=1))}
    trace,calls,count=maxima(masks)
    small=rng.sample(sorted(masks),10)
    brute=[max(union(masks[k] for k in ss).bit_count() for ss in combinations(small,j)) for j in range(10)]
    assert [v['lower'] for v in maxima({k:masks[k] for k in small})[0]]==brute
    for line in trace:
        ids=line['witness']
        assert line['lower']==int((x[:,a[ids]]!=x[:,b[ids]]).any(1).sum())
    ep=endpoints(src)
    e=[idx[edge(*g)] for g in ep]
    ends=[union(masks[k] for k in e[:j]).bit_count() for j in range(10)]
    assert all(v<=w['upper'] for v,w in zip(ends,trace))
    return dict(D=len(r),merge=int(merge.sum()),separate=int(separate.sum()),endpoints=ends,
                calls=calls,maximal=count,trace=trace)

def run(split):
    start=perf_counter()
    rng=Random(51490)
    rec=[]
    for i,(s,r) in enumerate(zip(*load(split))):
        rec.append(packet(s,r,rng))
        if i%20==19:print(i+1,round(perf_counter()-start,2),flush=True)
    total={k:sum(z[k] for z in rec) for k in ['D','merge','separate','calls']}
    for k in ['lower','upper','greedy','endpoints']:
        total[k]=[total['merge']+sum(z['endpoints'][j] if k=='endpoints' else z['trace'][j][k] for z in rec) for j in range(10)]
    total['caps']=sum(z['calls']>2000000 for z in rec)
    total['seconds']=perf_counter()-start
    t.save(OUT/f'{split}_positive.json',dict(total=total,records=rec))
    print(total)
if __name__=='__main__':run(sys.argv[1])
