"""Calibrate M,R with and without the placement statistic on full practice packets."""
from collections import Counter
import json
import time
import sys
import numpy as np
from scipy.stats import beta
from shared import B, TMP, OUT
from selection import batch
from compare import SIZES
from interiors import PAIRS, EDITED, INTERIOR


def per_side(h,m,masks,interior):
    """Fixed letter-difference mask. Dynamic program over ages, then direct enumeration."""
    p,q,l,r = PAIRS[h]
    change = sum(1<<(c-l) for c in EDITED[h]) ^ interior
    states = np.full((m+1,len(masks)),99,np.int16)
    states[m] = 0
    for d in range(r-l+1):
        differing = (change>>d)&1
        obs = (masks>>d)&1
        states[:m] += 1-obs
        states[m,obs!=differing]=99
        first = states.min(0) if differing else 99
        last = np.minimum(states[m],states[m-1])
        states[1:m] = states[:m-1]
        states[0]=first
        states[m]=last
    cost = np.minimum(99,states.min(0))

    # Check every mask without ages. Each differing letter may turn on the next m places.
    active = {0}
    for c in EDITED[h]:
        if (change>>(c-l))&1:
            active |= {v|(((1<<m)-1)<<(c-l+1)) for v in active}
    hist = np.array(sorted({v&((1<<(r-l+1))-1) for v in active}),np.int32)
    for start in range(0,len(masks),500):
        ranks = masks[start:start+500,None]
        viable = ((ranks^change)&~hist)==0
        fees = np.where(viable,np.bitwise_count(hist&~ranks),99)
        assert np.array_equal(fees.min(1),cost[start:start+500])
    return cost


def table(h,m,masks,weights):
    p,q,l,r = PAIRS[h]
    totals = Counter()
    for i,w in enumerate(weights):
        key = sum(1<<(c-l) for d,(a,c) in enumerate(INTERIOR) if p==a and i>>d&1)
        totals[key]+=w
    # Denominator common to all observed masks. Integers keep even the smallest differences.
    num = [0]*len(masks)
    for interior,w in totals.items():
        costs = per_side(h,m,masks,interior)
        lookup = {i:0 if i==99 else w*82**(r-l+1-i) for i in set(costs.tolist())}
        num = [a+lookup[z] for a,z in zip(num,costs.tolist())]
    return np.array(num,dtype=object),sum(weights)*82**(r-l+1)


def ordered(a,m,weights):
    # Compress exact rational values to ordered integers. Does not estimate anything from eyes.
    inv,tbl = [],[]
    den = 1
    for h in (0,1):
        masks,idx = np.unique(a[:,3+h],return_inverse=True)
        assert (masks>=0).all()
        scores,d = table(h,m,masks,weights)
        den*=d
        inv.append(idx)
        tbl.append(scores)
    size = len(tbl[1])
    links,rows = np.unique(inv[0]*size+inv[1],return_inverse=True)
    joint = tbl[0][links//size]*tbl[1][links%size]
    values,code = np.unique(np.concatenate(([0],joint)),return_inverse=True)
    assert values[0]==0
    q = code[1:][rows]
    return q,dict(unique_masks=list(map(len,tbl)),unique_pairs=len(links),q_levels=len(values),
        eye_q=[int(values[i])/den for i in q[-6:]])


def probability(nums):
    def interval(x):
        k,n = int(x)-1,SIZES['cal']
        return [float(beta.ppf(.025,k,n-k+1)) if k>0 else 0,
                float(beta.ppf(.975,k+1,n-k)) if k>=0 else 0]
    return [interval(i) for i in nums]


def calibrated(matrix,spans,cols):
    train = matrix[spans['train'],:cols]
    marginal = np.stack([np.searchsorted(np.sort(tr),col,'right')
                        for tr,col in zip(train.T,matrix.T)],axis=1)
    product = marginal.prod(axis=1)
    if cols==3:
        product[matrix[:,2]==0]=-1
    cal = np.sort(product[spans['cal']])
    assert cal[0]>=0
    num = 1+np.searchsorted(cal,product,'right')
    # Separate replay via training histograms, integer multiplies and calibration tie-block endpoints.
    b = np.ones(len(matrix),np.int64)
    for tr,col in zip(train.T,matrix.T):
        b *= np.cumsum(np.bincount(tr,minlength=int(col.max())+1))[col]
    if cols==3:
        b[matrix[:,2]==0]=-1
    vals,ix = np.unique(b,return_inverse=True)
    counts = np.bincount(ix[spans['cal']],minlength=len(vals))
    assert np.array_equal(num,1+counts.cumsum()[ix]) and np.array_equal(product,b)
    num[product<0]=0
    return num,dict(zero_products=int((cal==0).sum()),boundary=cal[1998:2001],
        eye_tails=marginal[spans['eye']])


def evaluate(lang,mode,m,misc):
    t = time.perf_counter()
    a = {role:np.load(TMP/f'{mode}_{lang}{m}_{role}.npy') for role in SIZES}
    for role,n in SIZES.items():
        assert a[role].shape==(n,5)
    for role in ('zero','NC50'):
        a[role]=np.load(TMP/f'{mode}_{lang}_{role}.npy')
    a.update(misc)
    rows = []
    spans = {}
    lo = 0
    for role,raw in a.items():
        valid = raw[...,0]>=0
        x = raw[valid]
        spans[role] = slice(lo,lo+len(x))
        lo+=len(x)
        rows.append(x)
    data = np.vstack(rows)
    assert np.array_equal(data[-6:],misc['eye'][0])
    weights = json.loads((OUT/('interior_'+lang+'.json')).read_text())['laws'][mode]['weights']
    q,info = ordered(data,m,weights)
    assert q[:spans['own'].stop].min()>0
    matrix = np.column_stack((data[:,:2],q))
    summary = dict(info=info,train_median=np.median(a['train'][:,:3],axis=0))
    mx = []
    for cols,key in [(2,'MR'),(3,'MRQ')]:
        p,rec = calibrated(matrix,spans,cols)
        for role,raw in a.items():
            if role in ('train','cal'):
                continue
            valid = raw[...,0]>=0
            v = np.full(valid.shape,-1,int)
            v[valid] = p[spans[role]]
            if role=='eye':
                rec['eye'] = v[0]
                rec['intervals'] = probability(v[0])
            else:
                flags = ((v>=0)&(v<=2000)).sum(axis=0)
                rec[role] = dict(valid=np.asarray(valid.sum(0)),flags=np.asarray(flags),
                                 impossible=np.asarray((v==0).sum(0)))
                if role=='matched':
                    mx.append(v.max(axis=1))
                if role in ('labels','decks'):
                    rec[role]['p_num']=v
        rec['power']=(rec['own']['flags']<=50)&(rec['NC50']['flags']>=2000)
        rec['all'] = bool((rec['power']&(rec['eye']<=2000)).all())
        print(mode,lang,m,key,int(rec['own']['flags']),rec['NC50']['flags'][:3],rec['eye'],flush=True)
        summary[key]=rec
    summary['seconds'] = time.perf_counter()-t
    return summary,np.array(mx)


def sampling(lang,mode):
    docs = [json.loads((OUT/f'source_{mode}_{lang}{m}.json').read_text()) for m in B.DEPTH]
    rows = [r for d in docs for r in d['roles'].values()]
    n = sum(r['n'] for r in rows)
    words = np.sum([r['words'] for r in rows],axis=0)/n
    sd = np.sqrt(np.diag(np.sum([r['word_cross'] for r in rows],axis=0))/n-words**2)
    ref = json.loads((OUT/('interior_'+lang+'.json')).read_text())['laws'][mode]
    mean = np.array([s['mean_words'] for s in ref['sides']])
    counts = np.sum([r['interior'] for r in rows],axis=0)
    expected = np.array([w/sum(ref['weights']) for w in ref['weights']])
    assert (counts[expected==0]==0).all() and counts.sum()==n
    p = expected[0]
    return dict(n=n,words=words,expected=mean,z=(words-mean)*np.sqrt(n)/sd,mask_tv=np.abs(counts/n-expected).sum()/2,
                no_interior_agreement=counts[0]/n,expected_none=p,max_abs_z=float(np.max(np.abs([r['bit']['check_z'] for r in rows]))),
                seconds=sum(d['seconds'] for d in docs))


def run(mode):
    t = time.perf_counter()
    misc = dict(matched=np.load(TMP/'matched.npy'),**batch())
    mx = []
    cells = {}
    for lang in B.LANG:
        for m in B.DEPTH:
            cells[lang+str(m)],a = evaluate(lang,mode,m,misc)
            mx.append(a)
    results = {}
    for h,name in enumerate(('MR','MRQ')):
        peak = int(max(max(v[name]['eye']) for v in cells.values()))
        largest = np.stack(mx).max(0)[h]
        lower = int((largest<=peak).sum())
        results[name]=dict(peak=peak,lower=lower,adjusted=min(1.,6*(1+lower)/20000),
                simultaneous=int((largest<=2000).sum()),quantiles=np.percentile(largest,[1,5,50,95,99]))
    B.dump('scores_'+mode,dict(cells=cells,summary=results,sampling={l:sampling(l,mode) for l in B.LANG},
                               seconds=time.perf_counter()-t))
    print(mode,results,time.perf_counter()-t,flush=True)


if __name__=='__main__':
    run(sys.argv[1])
