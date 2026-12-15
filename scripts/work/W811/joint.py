"""Fair probability of all returns sharing histories, with outside and SD constraints."""
from time import perf_counter
import sys
import numpy as np
from shared import B, F, rng, gen
from practice import Source, graph, components
from interiors import modified, PAIRS, EDITED, RULES
from natural import source as continuous

LABELS = ['H','forced0','forced01','R0','R01','R01K','edit','editR','glyph','glyphR',
          'both','bothR','bothRK','diff','diffR','forced01edit','forced01both']
EP,EQ,EC = np.array([(p,q,c+j) for p,q,c,k in B.EDITS for j in range(k)]).T


def conditional_bits(g,x,n,m,audit):
    a,b = graph(x,m)
    u = np.arange(len(x))
    link = np.tile(np.arange(n,dtype=np.int16),(len(x),1))
    steps = np.zeros(len(x),np.int16)
    for left,right in zip(a.T,b.T):
        i,j = link[u,left],link[u,right]
        steps += i!=j
        np.copyto(link,i[:,None],where=link==j[:,None])
    if audit:
        assert np.array_equal(steps,components(a,b,n,100))
    bit = g.integers(2,size=link.shape,dtype=np.int16)
    return bit[u[:,None],link],np.exp2(-steps.astype(float))


def visible(y):
    # SD with the previous slot skipped. Stop at each end of the chosen regions.
    v = np.zeros((len(y),4),np.int16)
    a = y[:,[0,1,6,8],:]
    ok = np.ones(len(y),bool)
    for c in range(1,50):
        v = a[:,:,c]+(a[:,:,c]>=v)
        if c>=25:
            ok &= (v[:,0]!=v[:,1])==(c in EDITED[0])
        if 21<=c<=42:
            ok &= (v[:,2]!=v[:,3])==(c in EDITED[1])
    return ok


def trial(x,n,m,bg,tg,audit):
    b,w = conditional_bits(bg,x,n,m,audit)
    h = F['histories'](x,b,m)
    assert (h[:,B.CP,B.CC]==h[:,B.CQ,B.CC]).all()
    y = B.ranks(tg,x,h)
    _,r,k = B.count(y).T
    same = B.C['equal'](x)&B.C['equal'](h)
    f = B.C['count'](same)[:,1]
    assert (f<=r).all() and (same<=B.C['equal'](y)).all()
    edit = (y[:,EP,EC]!=y[:,EQ,EC]).all(1)
    diff = (x[:,EP,EC]!=x[:,EQ,EC]).all(1)
    if m==4:
        assert np.array_equal(diff,edit)
    glyph = visible(y)
    if audit:
        s = 100
        assert np.array_equal(np.ones(s),B.count(y[:s])[:,0]==0)
        B.audit_ranks(x[:s],h[:s],b[:s],y[:s],m)
        B.roundtrip(y[:s],3)
        packs = B.physical('D.SD',y[:s])
        for i,pack in enumerate(packs):
            assert bool(glyph[i])==all((pack[p][c]!=pack[q][c])==(c in EDITED[j])
                   for j,(p,q,l,end) in enumerate(PAIRS) for c in range(l,end+1))
            inp = B.C['simple_input'](x[i],b[i],'Hb'+str(m),1)
            assert B.C['loops'](inp)[1]==f[i]
    low = r<=1
    few = low&(k<=56)
    all_ok = edit&glyph
    mask = np.array([np.ones(len(r),bool),f==0,f<=1,r==0,low,few,edit,edit&low,
                     glyph,glyph&low,all_ok,all_ok&low,all_ok&few,diff,diff&low,
                     (f<=1)&edit,(f<=1)&all_ok])
    return np.stack((mask@w,mask@(w*w),mask.sum(1)),1)


def report(vals,n):
    # Batches x depth x event x (sum, squares, contributors)
    a = vals.sum(0)
    out = {}
    for i,m in enumerate(B.DEPTH):
        batches = vals[:,i,:,0]
        u = a[i,:,0]
        p = u/u[0]
        se = (batches-batches[:,[0]]*p).std(0,ddof=1)*np.sqrt(len(vals))/u[0]
        out[m] = dict(joint=u/n,joint_se=batches.std(0,ddof=1)*np.sqrt(len(vals))/n,
                      givenH=p,conditional_se=se,positive=a[i,:,2].astype(int),
                      effective=np.divide(u*u,a[i,:,1],out=np.zeros_like(u),where=u>0),
                      batch_totals=batches)
    return out


def run(lang,n,pilot):
    timing = {}
    for arm in (*RULES,'span','natural'):
        t = perf_counter()
        if arm=='natural':
            s,_ = continuous(lang)
            if s is None:
                continue
        else:
            s = Source(lang,arm) if arm=='span' else modified(lang,arm)
        start = perf_counter()
        key = ('joint','pilot' if pilot else 'study',lang,arm)
        g = rng(*key,'texts')
        streams = {m:(gen(*key,m,'bits'),gen(*key,m,'tables')) for m in B.DEPTH}
        batches = 2 if pilot else 24
        assert n%(500*batches)==0
        record = np.zeros((batches,3,len(LABELS),3))
        for j in range(n//500):
            x = s.draws(g,500)
            for i,m in enumerate(B.DEPTH):
                record[j*batches//(n//500),i]+=trial(x,len(s.alpha),m,*streams[m],j==0)
            if (j+1)%1200==0:
                print(lang,arm,(j+1)*500,round(perf_counter()-start,1),flush=True)
        timing[arm] = perf_counter()-start
        print(lang,arm,n,round(timing[arm],3),flush=True)
        if not pilot:
            B.dump('joint_'+arm+'_'+lang,dict(n=n,seconds=perf_counter()-t,draw_seconds=timing[arm],
                   retries=s.stats,events=LABELS,depths=report(record,n)))
    if pilot:
        B.dump('pilot_'+lang,dict(n=n,timing=timing))


if __name__=='__main__':
    pilot = sys.argv[2]=='pilot'
    run(sys.argv[1],10000 if pilot else int(sys.argv[2]),pilot)
