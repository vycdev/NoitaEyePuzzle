"""Empirical whole-packet ranks for the registered timing sensitivity."""
import time
import numpy as np
from scipy.stats import beta
from base import TMP, E, DK, CELLS, dump
from controls import inspect
from placement import observe, cost, descriptive, INF, exhaustive, dp
from fresh import SIZES


def large(key,role):
    return np.load(TMP/f'large-{key}-{role}.npy',mmap_mode='r')


def mrz(a):
    return a[..., [0,1,3]]


def join(cnt,mask,m):
    z = cost(mask,m)[...,0].sum(-1)
    return np.concatenate((cnt[...,:2],z[...,None]),axis=-1)


def model(train,cal,z,add):
    # Training tails as arrays over each possible M,R,Z.
    u = [np.bincount(train[:,j],minlength=n).astype(np.int64)
         for j,n in enumerate([29,3479,199])]
    u = [u[0].cumsum()+add,u[1].cumsum()+add,u[2][::-1].cumsum()[::-1]+add]
    def score(a):
        s = u[0][a[...,0]] * u[1][a[...,1]]
        if z:
            s = np.where(a[...,2]>=INF,-1,s*u[2][a[...,2]])
        return np.where(a[...,0]<0,-2,s)
    ref = np.sort(score(cal))
    assert ref[0]>=0
    def p(a):
        s = score(a)
        return np.where(s==-2,-1,np.where(s==-1,0,1+np.searchsorted(ref,s,side='right')))
    return score,p,ref


def interval(k,n,alpha=.05):
    return [float(beta.ppf(alpha/2,k,n-k+1)) if k else 0,
            float(beta.ppf(1-alpha/2,k+1,n-k)) if k<n else 1]


def ctl(a):
    valid = a>=0
    flags = valid & (a<=5000)
    return dict(n=valid.sum(0),rejected=flags.sum(0),first500=flags[:500].sum(0))


def audit_masks(a,m):
    # Check every distinct mask by independent enumeration
    for j in (0,1):
        for v in np.unique(a[:,7+j]):
            assert exhaustive(j,m,int(v)) == dp(j,m,int(v))
    assert np.array_equal(a[:,3],cost(a[:,7:9],m,False)[...,0].sum(-1))


def evaluate(lang,m,alt,misc,old,eye):
    key = lang+str(m)
    samples = {}
    for role,n in SIZES.items():
        a = large(key,role)
        assert len(a)==n
        audit_masks(a,m)
        samples[role] = mrz(a)
    targets = dict(own=samples['own'])
    for name in ('NC50','zero'):
        raw = alt[name+lang]
        targets[name] = join(raw[...,:2],raw[...,3:],m)
    for name in misc:
        targets[name] = join(old[name],misc[name],m)
    result = {}
    for z,add in [(False,0),(False,1),(True,0),(True,1)]:
        score,p,ref = model(samples['train'],samples['cal'],z,add)
        info = {name:ctl(p(rows)) for name,rows in targets.items()}
        ok = (info['own']['rejected']<=100)&(info['NC50']['rejected']>=4000)
        x = join(eye[0],eye[1],m)
        k = p(x)
        ci = [interval(int(v)-1,len(ref)) if v else [0,0] for v in k]
        result[('MRZ' if z else 'MR')+str(add)] = dict(
            control=info, power=ok, p_num=k, interval=ci, score=score(x),
            powered_flags=ok&(k<=5000), boundaries=ref[4998:5001],
            z_hist=np.bincount(samples['train'][:,2]))
        print(key,z,add,'own',info['own']['rejected'],'NC',info['NC50']['rejected'][:3],'eye',k,flush=True)
    return result


if __name__ == '__main__':
    t = time.perf_counter()
    alt = np.load(TMP/'more.npz')
    other = np.load(TMP/'other.npz')
    misc = descriptive()
    eye = inspect([E])[0][0],observe([E],DK)[0]
    data = {}
    for lang,m in CELLS:
        data[lang+str(m)]=evaluate(lang,m,alt,misc,other,eye)
    dump('precision',dict(cells=data,checked_masks=exhaustive.cache_info().currsize,
                          seconds=time.perf_counter()-t))
