"""Cross the two independent table draws with fixed forward texts and partitions."""
from time import perf_counter
import json
import sys
import numpy as np
from shared import B, F, OUT, gen, rng
from interiors import modified
from joint import EP, EQ, EC, conditional_bits


def run(label):
    start=perf_counter()
    s=modified('EN','inside')
    key=('joint',label,'EN','inside')
    g=rng(*key,'texts')
    bg,tg=gen(*key,4,'bits'),gen(*key,4,'tables')
    other=gen(*key,4,'whole_clock')
    batches=np.zeros((24,8))
    valid=0
    for i in range(1200):
        x=s.draws(g,500)
        b,w=conditional_bits(bg,x,len(s.alpha),4,i==0)
        h=F['histories'](x,b,4)
        d=(x[:,EP,EC]!=x[:,EQ,EC]).all(1)
        w*=d
        y=B.ranks(tg,x,h)
        force=B.C['count'](B.C['equal'](32*x+h))[:,1]
        r=B.count(y)[:,1]
        assert (r>=force).all()
        keep=d&(force<=1)
        valid+=int(keep.sum())
        a=x[keep]
        q=h[keep]
        t=w[keep]
        z=F['injections'](other,a,q)
        rr=B.count(z)[:,1]
        assert (rr>=force[keep]).all()
        same=B.C['equal'](q)
        p=np.where(same,B.C['equal'](a)*82,1).astype(np.int32)
        expected=(p[:,B.NEXT]*p[:,B.NEXT+1]).sum(1)/82**2
        first=w@(r<=1)
        second=t@(rr<=1)
        batches[i//50] += (w.sum(),t.sum(),first,second,first-second,
                           t@(r[keep]-expected),t@(rr-expected),t@expected)
    if label=='study':
        ref=json.loads((OUT/'joint_inside_EN.json').read_text())['depths']['4']
        assert np.array_equal(batches[:,:3],np.array(ref['batch_totals'])[:,[6,15,7]])
    batches/=25000
    means=batches.mean(0)
    se=batches.std(0,ddof=1)/np.sqrt(len(batches))
    checks=means[4:7]/se[4:7]
    result=dict(n=600000,valid=valid,columns=['H_D','H_D_F','panel','clock','difference',
        'panel_residual','clock_residual','expected_R_weighted'],mean=means,se=se,checks=checks,
        batches=batches,seconds=perf_counter()-start)
    B.dump('paired_'+label,result)
    print(label,means,se,checks,result['seconds'])
    assert np.abs(checks).max()<5


if __name__=='__main__':
    assert sys.argv[1] in ('study','replicate')
    run(sys.argv[1])
