"""What can two prior-reliable predictions do to the two finite D menus?"""
from reverse import *

def grade(split,designs):
    src,rows=load(split)
    lookup=sorted(set(k for group in designs for k in group))
    loc={k:i for i,k in enumerate(lookup)}
    lut=np.array([[loc[k] for k in ds]+[len(lookup)]*(2-len(ds)) for ds in designs])
    counts=np.zeros(len(lut),int)
    retained=counts.copy()
    pos=t.load(OUT/f'{split}_positive.json')['records']
    for i,(s,r) in enumerate(zip(src,rows)):
        err=np.r_[s[a[lookup]]==s[b[lookup]],False]
        keep=~err[lut].any(1)
        retained+=keep
        collisions=np.vstack((r.T[a[lookup]]==r.T[b[lookup]],np.zeros((1,len(r)),bool)))
        bits=np.packbits(collisions,axis=1)
        c=np.bitwise_count(bits[lut[:,0]]|bits[lut[:,1]]).sum(1,dtype=np.int64)
        counts+=c*keep
        # A partial function from read sites to source symbols rules out
        # every false equality in one pass through the representative cells.
        chosen=np.arange(len(r))
        name=np.full((len(r),83),-1)
        merged=np.zeros(len(r),bool)
        for x in nodes:
            old=name[chosen,r[:,x]]
            merged|=(old>=0)&(old!=s[x])
            name[chosen,r[:,x]]=s[x]
        pure=r[~merged]
        rec=pos[i]
        assert int(merged.sum())==rec['merge']
        singles=[int((pure[:,x]!=pure[:,y]).sum()) for x,y in pairs if s[x]==s[y]]
        assert max(singles)==rec['trace'][1]['upper']
        witness=rec['trace'][2]['witness']
        assert all(s[a[k]]==s[b[k]] for k in witness)
        assert sum(any(row[a[k]]!=row[b[k]] for k in witness) for row in pure)==rec['trace'][2]['lower']
    def direct(index):
        ds=designs[index]
        value=truth=0
        for s,r in zip(src,rows):
            if all(s[a[k]]!=s[b[k]] for k in ds):
                truth+=1
                value+=int((r[:,a[list(ds)]]==r[:,b[list(ds)]]).any(1).sum())
        assert (value,truth)==(counts[index],retained[index])
        return [value,truth]
    return counts,direct

def main():
    start=perf_counter()
    res=t.load(OUT/'law.json')
    ids=res['eligible']
    assert t.load(OUT/'threshold.json')[2]['lower']>.05+1e-7
    m=np.load(TMP/'law.npy')
    matrix=np.load(TMP/'joints.npy')
    loss={():0.}
    loss.update({(k,):float(m[k]) for k in ids})
    for i,j in combinations(range(len(ids)),2):
        x,y=ids[i],ids[j]
        loss[x,y]=float(m[x]+m[y]-matrix[i,j])
    designs=sorted(ds for ds in loss if loss[ds]<=.05+1e-7)
    tr,te=[grade(split,designs) for split in ('train','test')]
    result=dict(menu=len(designs),borderline=sum(abs(y-.05)<=1e-7 for y in loss.values()))
    for split,(scores,_) in [('train',tr),('test',te)]:
        k=int(scores.argmax())
        ds=designs[k]
        other=1-float(np.mean([survival(text,ds) for _,text in runes[24:]]))
        assert abs(other-loss[ds])<1e-10
        result[split]=dict(ids=ds,loss=loss[ds],train=tr[1](k),test=te[1](k))
    result['seconds']=perf_counter()-start
    t.save(OUT/'benefit.json',result)
    print(result)
if __name__=='__main__':main()
