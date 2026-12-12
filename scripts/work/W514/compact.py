"""Independent score of all feasible nines. Remove rows no design can kill."""
from design import *

def compact(split,menu):
    src,rows=load(split)
    active=sorted(set(menu.ravel()))
    column=np.zeros(len(pairs),np.int32)
    column[active]=np.arange(len(active))
    menu=column[menu]
    x,y=a[active],b[active]
    errors=src[:,x]==src[:,y]
    cand=np.concatenate(rows)
    hits=cand[:,x]==cand[:,y]
    any_hit=hits.any(1)
    ids=np.repeat(np.arange(len(rows)),list(map(len,rows)))[any_hit]
    miss=np.packbits(errors.T,axis=1)
    lost=np.packbits(errors.T[:,ids],axis=1)
    pos=np.packbits(hits[any_hit].T,axis=1)
    # Combine bit masks at shared prefixes.
    out=np.empty((len(menu),2),int)
    question=[tuple(int.from_bytes(z,'little') for z in col) for col in zip(miss,lost,pos)]
    stack=[(0,0,0)]
    previous=[]
    for i,design in enumerate(menu.tolist()):
        j=0
        while j<len(previous) and design[j]==previous[j]:j+=1
        del stack[j+1:]
        for k in design[j:]:
            p,q,r=stack[-1]
            f,g,h=question[k]
            stack.append((p|f,q|g,r|h))
        p,q,r=stack[-1]
        out[i]=240-p.bit_count(),(r&~q).bit_count()
        previous=design
    print(split,len(ids),flush=True)
    return out

def main():
    start=perf_counter()
    sets=[np.sort(np.load(TMP/f'{s}_nine.npy'),axis=1) for s in ['train','test']]
    menu=np.vstack([m[np.lexsort(m.T[::-1])] for m in sets])
    n=len(sets[0])
    tr,te=[compact(s,menu) for s in ('train','test')]
    saved=dict(train=n,test=len(menu)-n,both=int((te[:n,0]>=228).sum()))
    assert np.all(tr[:n,0]>=228) and np.all(te[n:,0]>=228)
    for k,i in [('training_best',tr[:n,1].argmax()),('test_best',n+te[n:,1].argmax()),
                ('best_transfer_truth',te[:n,0].argmax()),('best_transfer_kills',te[:n,1].argmax())]:
        saved[k]=dict(ids=menu[i].tolist(),train=tr[i,::-1].tolist(),test=te[i,::-1].tolist())
    saved['seconds']=perf_counter()-start
    t.save(OUT/'compact.json',saved)
    print(saved)
if __name__=='__main__':main()
