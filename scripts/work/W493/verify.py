"""Reproduce the original random draws using index permutations and panel counts."""
import hashlib
import json
import math
from fractions import Fraction
from pathlib import Path
import time
import numpy as np
from main import UNITS,OUT
from exact import rebuild
from refined import panels


def random_stream(label):
    return np.random.default_rng(int(hashlib.sha256(label.encode()).hexdigest(),16))


def replay(rng,panels,groups,opening,actual,summary,detail=None):
    eye=detail is not None
    d,n=(499,399) if eye else (99,99)
    x=np.array([sum(panels[i] for i in g) for g in groups])
    obs=int(sum(sum(row)**2 for row in zip(*panels)))
    shams=np.tile(opening,(n,1,1))
    for u,row in enumerate(x):
        for v in sorted(set(row)):
            idx=[j for j in range(83) if not opening[u,j] and row[j]==v]
            k=sum(int(actual[u,j]) for j in idx)
            if 0<k<len(idx):
                a=rng.permuted(np.tile(np.arange(len(idx)),(n,1)),axis=1)
                shams[:,u,idx]=np.argsort(a,axis=1)<k
            elif k:
                shams[:,u,idx]=True
    assert len(set(m.tobytes() for m in shams))==n
    vals=[]
    for j,m in enumerate([opening,actual,*shams]):
        total=np.zeros((d,83),dtype=np.int64)
        if eye:
            assert np.packbits(m).tobytes().hex()==detail['mask_hex'][j]
        for u,g in enumerate(groups):
            free=np.flatnonzero(~m[u])
            order=np.tile(np.arange(83),(d,1))
            order[:,free]=rng.permuted(order[:,free],axis=1)
            for i in g:
                total+=panels[i][order]
        assert total.min()>0
        q=np.sum(total*total,axis=1)
        diff=obs*d-int(q.sum())
        den=d*int(q@q)-int(q.sum())**2
        assert den>0
        signed=Fraction(diff*abs(diff)*(d-1),d*den)
        z=math.copysign(math.sqrt(abs(signed)),diff)
        vals.append(signed)
        if eye:
            assert detail['tail_hits'][j]==int((q>=obs).sum())
            assert abs(detail['z'][j]-z)<1e-10
            assert abs((int(q.sum())*83/(1027*d)-1027)-detail['mean'][j])<1e-10
            assert abs(math.sqrt(den/(d*(d-1)))*83/1027-detail['sd'][j])<1e-10
        if j<2:
            assert abs(z-summary[['opening_z','actual_z'][j]])<1e-10
    p=sum(v<=vals[1] for v in vals[1:])/(n+1)
    assert p==summary['p'] and (p<=.05 and vals[0]>vals[1])==summary['call']
    assert summary['used']==d*(n+2) and summary['max_used']==d
    return (n+2)*d


def controls():
    total=0
    for arm,rows in json.loads((OUT/'controls.json').read_text()).items():
        for case,row in enumerate(rows):
            rng=random_stream(f'W493|{arm}|{case}')
            common=list(rng.permutation(np.arange(83))[:6])
            banks=[]
            locks=[]
            for _ in range(5):
                high=common+list(rng.permutation(sorted(set(range(83))-set(common)))[:14])
                fixed=common if arm=='positive' else list(rng.permutation(high)[:6])
                banks.append(np.array([5 if j in high else 1 for j in range(83)]))
                locks.append([j in fixed for j in range(83)])
            total+=replay(rng,banks,[(i,) for i in range(5)],np.zeros((5,83),bool),np.array(locks),row)
    return total


if __name__=="__main__":
    start=time.perf_counter()
    d=json.loads((OUT/'eye.json').read_text())
    _,op,end=rebuild()
    counts=[np.bincount(w,minlength=83) for w in panels()[0]]
    eyes=replay(random_stream('W493|eye|0'),counts,UNITS,op,end,d['summary'],d)
    print('eye',eyes,flush=True)
    print('controls',controls())
    for path in Path(__file__).parent.glob('*.py'):
        compile(path.read_text(),str(path),'exec')
    sizes=[]
    for path in OUT.glob('*.json'):
        json.loads(path.read_text())
        sizes.append(path.stat().st_size)
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(sizes),max(sizes),sum(sizes),time.perf_counter()-start)
