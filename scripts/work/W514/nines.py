"""Compare exactly-nine feasible predictive conjunctions."""
from design import *
from operator import or_
from functools import reduce

def verify(y,reference):
    valid=np.flatnonzero(y.sum(0)<=12)
    sets={int(k):sum(1<<int(i) for i in np.flatnonzero(y[:,k])) for k in valid}
    found=set()
    # Increasing, rather than decreasing, error count. At each step
    # every member of an extension must still fit on its own.
    def branch(left,lost,chosen):
        if len(chosen)==9:
            found.add(tuple(sorted(chosen)))
            return
        need=9-len(chosen)
        for i,k in enumerate(left):
            if len(left)-i<need:break
            u=lost|sets[k]
            nxt=[x for x in left[i+1:] if (sets[x]|u).bit_count()<=12]
            if len(nxt)>=need-1:
                branch(nxt,u,chosen+[k])
    branch(sorted(sets,key=lambda k:(sets[k].bit_count(),-k)),0,[])
    assert found==set(map(tuple,reference))
    return sorted(found)

def scores(split,designs):
    src,rows=load(split)
    y=src[:,a]==src[:,b]
    ids=sorted(set(k for group in designs for k in group))
    mapped={k:i for i,k in enumerate(ids)}
    choices=np.array([[mapped[k] for k in g] for g in designs])
    # Record packet scores via packed candidate sets.
    kills=np.zeros(len(designs),int)
    truth=np.zeros_like(kills)
    for i,r in enumerate(rows):
        mask=np.packbits(r.T[a[ids]]==r.T[b[ids]],axis=1)
        good=~y[i,ids][choices].any(1)
        truth+=good
        for start in range(0,len(designs),1024):
            sl=slice(start,start+1024)
            union=np.bitwise_or.reduce(mask[choices[sl]],axis=1)
            kills[sl]+=good[sl]*np.bitwise_count(union).sum(1,dtype=np.int64)
    def direct(index):
        v=list(designs[index])
        total=cnt=0
        for i,r in enumerate(rows):
            if not any(src[i,x]==src[i,z] for x,z in (pairs[k] for k in v)):
                cnt+=1
                total+=int((r[:,a[v]]==r[:,b[v]]).any(1).sum())
        assert (cnt,total)==(truth[index],kills[index])
    return truth,kills,direct

def main():
    start=perf_counter()
    sets=[]
    for split in ('train','test'):
        s,_=load(split)
        sets.append(verify(s[:,a]==s[:,b],np.load(TMP/f'{split}_nine.npy')))
        print(split,len(sets[-1]),perf_counter()-start,flush=True)
    designs=sets[0]+sets[1]
    n=len(sets[0])
    tr,te=[scores(split,designs) for split in ('train','test')]
    assert tr[0][:n].min()>=228 and te[0][n:].min()>=228
    assert (te[0][:n]>=228).sum()==len(set(sets[0])&set(sets[1]))
    def select(i):
        i=int(i)
        tr[2](i)
        te[2](i)
        return dict(ids=designs[i],coords=[[coord(x) for x in pairs[k]] for k in designs[i]],
            train=[int(tr[j][i]) for j in range(2)],test=[int(te[j][i]) for j in range(2)])
    record=dict(train=len(sets[0]),test=len(sets[1]),both=int((te[0][:n]>=228).sum()),
            training_best=select(tr[1][:n].argmax()),test_best=select(n+te[1][n:].argmax()),
            best_transfer_truth=select(te[0][:n].argmax()),
            best_transfer_kills=select(te[1][:n].argmax()),
            seconds=perf_counter()-start)
    t.save(OUT/'nines.json',record)
    print(record)
if __name__=='__main__':main()
