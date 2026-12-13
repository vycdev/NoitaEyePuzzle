"""Exact duals for minimum off-boundary cells at bounded off-boundary pools."""
from bounds import *
from verify import load
from mixed import strict_idx

def make():
    start=time.monotonic()
    rows,masks=table()
    cost=np.array([i.bit_count() for i in range(512)],dtype=np.int64)[masks]
    active=(masks!=0).astype(np.int64)
    picked=(rows[:,2]==0)
    codes=np.fromfile(BULK/'arm1',dtype='<u8')
    for fname in ('target_pools4','residual_cells15'):
        for r in load(fname)['cover']:
            picked[codes==encode(r)]=True
    del codes
    rng=np.random.default_rng(595)
    picked[rng.integers(len(rows),size=2000)]=True
    scale=10**7
    receipts={}
    for q in range(4,12):
        t=time.monotonic()
        best=-1
        for it in range(40):
            ix=np.flatnonzero(picked)
            mat=incidence(rows[ix],True)
            lp=linprog(cost[ix],A_eq=mat,b_eq=np.r_[27,np.ones(83)],
                       A_ub=csc_matrix(active[ix][None,:]),b_ub=[q],method='highs-ds',
                       options={'threads':1,'presolve':False})
            assert lp.success
            weights=np.r_[0,np.rint(lp.eqlin.marginals[1:]*scale).astype(np.int64)]
            tax=max(0,round(-lp.ineqlin.marginals[0]*scale))
            score=maxima(rows,weights)-cost*scale-active*tax
            h=int(score.max())
            num=int(weights.sum())-27*h-q*tax
            if num>best:
                best=num
                cert=dict(q=q,weights=weights[1:].tolist(),tax=tax,capacity=h,scale=scale,
                          numerator=num,lower=-(-num//scale))
            print(q,it,len(ix),round(lp.fun,5),round(num/scale,5),tax,flush=True)
            if lp.fun-num/scale<0.00005:break
            # Keep all supports of current optimum. Add diverse violations.
            if len(ix)>10000:
                picked[ix[(lp.x<1e-8)&(lp.lower.marginals>0.0001)]]=False
            cut=round(-lp.eqlin.marginals[0]*scale)+10
            for j in range(0,len(rows),140000):
                chunk=score[j:j+140000]
                if int(chunk.max())<=cut:continue
                indices=np.argpartition(chunk,-20)[-20:]
                picked[j+indices[chunk[indices]>cut]]=True
        cert['seconds']=time.monotonic()-t
        receipts[q]=cert
        save('pareto',dict(data=receipts,seconds=time.monotonic()-start))

if __name__=='__main__':make()
