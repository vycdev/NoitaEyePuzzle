"""Second check ignoring equivalence between subsets."""
from design import *
import subprocess

def check(split):
    start=perf_counter()
    x,rows=load(split)
    y=x[:,a]==x[:,b]
    assert y.sum(0).max()<120
    ids=np.flatnonzero(y.sum(0)<=12)
    d=list(map(len,rows))
    flat=np.concatenate(rows)
    owner=np.repeat(np.arange(len(rows)),d)
    data=d+[len(ids)]
    hit=flat.T[a[ids]]==flat.T[b[ids]]
    union=np.zeros(len(flat),bool)
    for k,h in zip(ids,hit):
        miss=np.flatnonzero(y[:,k])
        keep=h&~y[owner,k]
        union|=keep
        good=np.flatnonzero(keep)
        data+=[k,len(miss),*miss,len(good),*good]
    raw=subprocess.check_output([TMP/'subsets'],input=' '.join(map(str,data)).encode())
    ints=iter(map(int,raw.split()))
    calls,scored=next(ints),next(ints)
    result=[]
    for limit in range(13):
        best=next(ints)
        chosen=[next(ints) for _ in range(next(ints))]
        largest=[next(ints) for _ in range(next(ints))]
        for selection in [chosen,largest]:
            assert y[:,selection].any(1).sum()<=limit
        actual=sum(int((r[:,a[chosen]]==r[:,b[chosen]]).any(1).sum()) for i,r in enumerate(rows)
                   if not y[i,chosen].any())
        assert actual==best
        result.append(dict(limit=limit,kills=best,pairs=chosen,largest=largest))
    counts=[next(ints) for _ in range(241)]
    assert sum(counts)==calls
    nines=np.array([sorted(next(ints) for _ in range(next(ints))) for z in range(counts[9])])
    assert len(set(map(tuple,nines)))==len(nines) and next(ints,None) is None
    np.save(TMP/f'{split}_nine.npy',nines)
    ref=OUT/f'{split}_reliable.json'
    if ref.exists():
        z=t.load(ref)
        assert z['any_union']==int(union.sum())
        for r,q in zip(z['profile'],result):
            assert r['kills']==q['kills'] and len(r['largest'])==len(q['largest'])
    record=dict(profile=result,by_size=counts[:max(i for i,k in enumerate(counts) if k)+1],union=int(union.sum()),subsets=calls,scored=scored,seconds=perf_counter()-start)
    t.save(OUT/f'{split}_subsets.json',record)
    print(split,calls,scored,record['union'],result[-1],record['seconds'])
if __name__=='__main__':check(sys.argv[1])
