"""One inclusive lower-tail decision for all packets. Controls are committed first."""
import json
import sys
import time
from collections import Counter
import numpy as np
from base import TMP, OUT, CELLS, READ, dump, E
from controls import inspect


def get(role,key):
    return np.load(TMP/f'{role}-{key}.npy')


def training(a):
    assert len(a)==10000
    return np.sort(a[:,:2],axis=0).T.copy()


def tails(x,mar):
    return np.stack([np.searchsorted(m,x[...,j],side='right') for j,m in enumerate(mar)],axis=-1)


def model(train,cal):
    mar = training(train)
    assert len(cal)==9999
    ref = np.sort(tails(cal,mar).prod(-1))
    return mar,ref


def evaluate(x,mar,ref):
    t = tails(x,mar)
    return np.where(x[...,0]<0,-1,1+np.searchsorted(ref,t.prod(-1),'right'))


def by_frequency(x,train,cal):
    """Independent inclusive counts, integer products and explicit tie handling."""
    def freq(a):
        return Counter((int(m),int(r)) for m,r in a[:,:2])
    a,b = freq(train),freq(cal)
    left = {u:sum(n for (i,_),n in a.items() if i<=u) for u in range(29)}
    right = {v:sum(n for (_,j),n in a.items() if j<=v) for v in range(max(max(x[...,1].flat),max(v for u,v in b))+1)}
    mass = Counter()
    for (m,r),n in b.items():
        mass[left[m]*right[r]]+=n
    data = {}
    out = []
    for m,r in x[...,:2].reshape(-1,2).tolist():
        if m<0:
            out.append(-1)
            continue
        if (m,r) not in data:
            data[m,r]=1+sum(n for k,n in mass.items() if k<=left[m]*right[r])
        out.append(data[m,r])
    return np.array(out).reshape(x.shape[:-1])


def summarize(p):
    return dict(valid=(p>=0).sum(axis=0),flags=((p>=0)&(p<=100)).sum(axis=0))


def control():
    data = {}
    alt = np.load(TMP/'other.npz')
    t = time.perf_counter()
    for lang,m in CELLS:
        key = lang+str(m)
        tr,ca,own = [get(role,key) for role in ('train','cal','own')]
        mar,ref = model(tr,ca)
        result = {}
        for role in ('own','NC50','zero','N3','N772','labels','decks'):
            if role=='own':
                x = np.repeat(own[:,None,:3],6,axis=1)
            else:
                x = alt[role+lang if role in ('NC50','zero') else role]
            p = evaluate(x,mar,ref)
            assert np.array_equal(p,by_frequency(x,tr,ca))
            result[role]=summarize(p)
            if role in ('labels','decks'):
                result[role]['p_num']=p
            if role == 'own':
                assert (p==p[:,:1]).all()
        power = (result['own']['flags']<=10)&(result['NC50']['flags']>=400)
        for role in ('own','NC50','zero'):
            assert (result[role]['valid']==500).all()
        rec = dict(flags=result, power=power, medians=np.median(tr[:,:3],axis=0),
                   critical=[int(ref[99]),int(ref[100])])
        # Store only sparse joint histograms and sufficient decision receipts.
        for k,a in [('train',tr),('cal',ca),('own',own)]:
            rec[k] = [[u,v,n] for (u,v),n in sorted(Counter(map(tuple,a[:,:2].tolist())).items())]
        data[key]=rec
        print(key,rec['medians'],{r:rec['flags'][r]['flags'].tolist() for r in rec['flags']})
    dump('control_decisions',dict(cells=data,seconds=time.perf_counter()-t))


def target():
    ctrl = json.loads((OUT/'control_decisions.json').read_text())['cells']
    t = time.perf_counter()
    vals,details = inspect([E],details=True)
    x = vals[0]
    assert (x>=0).all()
    print(READ,x,details)
    alt = np.load(TMP/'other.npz')
    for role in ('labels','decks'):
        for j in (1,4):
            good = alt[role][:,j,0]>=0
            assert (alt[role][good,j] == x[j]).all()
    out = {}
    depth = {2:True,3:True,4:True}
    for lang,m in CELLS:
        key = lang+str(m)
        tr,ca = [get(role,key) for role in ('train','cal')]
        mar,ref = model(tr,ca)
        p = evaluate(x,mar,ref)
        assert np.array_equal(p,by_frequency(x,tr,ca))
        stats = tails(x,mar)
        flags = (p<=100)&ctrl[key]['power']
        depth[m] &= bool(flags.all())
        out[key] = dict(tails=stats,p_num=p,powered_flags=flags,
                        rectangle=((ca[:,:2,None]<=x[:,:2].T).all(1)).sum(0))
        print(key,p,flags)
    dump('eyes',dict(readers=READ,counts=x,details=details,decisions=out,excluded=depth,
                     seconds=time.perf_counter()-t))


if __name__ == '__main__':
    {'controls':control,'target':target}[sys.argv[1]]()
