"""Full support across all 528 clean observations of pair 5 offer 1."""
from collections import Counter
from time import process_time as cpu
from unittest.mock import patch
import sys
import trial,maps,rivals
from inputs import save,out
from solve import timed
from screen640 import data
from multiple import digest,grids,cells
from reverse640 import support
from continuations import observed,canonical,project,packet

def signatures(p,r):
    rows,t=timed(project,p,r['offers'][0])
    sigs=sorted({canonical(raw) for raw,_,_ in rows})
    assert len(sigs)==528 and digest(sigs)==trial.read(out/'continuations.json')['rows']['5']['runs'][0][2]
    return sigs

def masks(base,words):
    for w in words:
        yield sum(1<<i for i,(x,y) in enumerate(zip(base,w)) if x!=y),w

def minimal(counts):
    keep=[]
    for mask in sorted(counts,key=lambda x:(x.bit_count(),x)):
        if not any(mask&k==k for k in keep): keep.append(mask)
    return keep

def main(mode):
    start=cpu()
    p,r=data()[4]
    sigs=signatures(p,r)
    cs=cells(p)
    base=bytes(p['crib'][i][j] for i,j in cs)
    bag=sorted(base)
    runs=[]
    bymask=Counter()
    examples={}
    wt3=[]
    original=None
    for z,sig in enumerate(sigs):
        q=packet(p,sig)
        sets=[]
        record=[]
        for m in r['offers'][:2]:
            if mode=='forward':
                (w,_),t=timed(grids,q,m)
            else:
                d,t=timed(support,q,m,False)
                w=set(d)
            assert len(w)<=1000000
            sets.append(w)
            record.append([len(w),digest(w),t])
        good,bad=sets
        assert base in good
        false=bad-good
        maskcounts=Counter()
        preserve=0
        for mask,w in masks(base,sorted(false)):
            maskcounts[mask]+=1
            bymask[mask]+=1
            examples.setdefault(mask,[z,list(w)])
            if sorted(w)==bag: preserve+=1
            if mask.bit_count()==3:
                wt3.append([z,[[j,t] for j,t in enumerate(w) if t!=base[j]]])
        if sig==observed(p):
            original=dict(index=z,counts=sorted(maskcounts.items()))
        runs.append([record,len(good&bad),preserve,sorted(Counter(x.bit_count() for x,w in masks(base,false)).items())])
        if z%40==0:
            print(mode,z,len(good),len(bad),len(bymask),len(wt3),cpu()-start,flush=True)
        assert cpu()-start<1500
    assert original
    obj=dict(cpu=cpu()-start,runs=runs,original=original,masks=sorted(bymask.items()),
             examples={k:examples[k] for k in minimal(bymask)},three=wt3)
    save('patterns_'+mode+'.json',obj)
    print(mode,cpu()-start,len(wt3),len(bymask),len(obj['examples']))
if __name__=='__main__':
    with patch.object(maps,'components',rivals.faster()): main(sys.argv[1])
