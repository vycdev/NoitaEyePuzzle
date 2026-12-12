"""Reproduce dense, horizon and planted-noise decisions via unit-vector maximization."""
import random
from time import perf_counter
import numpy as np
from replay import SEED, read, independent, count, Path, json

H = np.arange(101)*.05
B = np.arange(1,101)*.01
CUT = np.array([16,24,32,48,64,80,96])


def project(y,n,k):
    basis = np.exp(-B[:,None]*np.log(n))
    basis /= np.linalg.norm(basis[:,:k],axis=1)[:,None]
    winners,errors,betas = [],[],[]
    for block in np.array_split(y,20):
        u = basis[:,:k]
        dot = block[:,:k]@u.T
        similarity = dot[:,None,:]-np.outer(H,u.sum(axis=1))
        sim = np.maximum(0,similarity)
        mag = sim.max(axis=-1)
        idx = ((mag[:,:,None]-sim)*(mag[:,:,None]+sim)<=1e-12).argmax(axis=-1)
        coef = np.take_along_axis(sim,idx[:,:,None],axis=-1)[:,:,0]
        pred = H[:,None]+coef[:,:,None]*basis[idx]
        error = abs(pred-block[:,None,:])
        cost = (error[:,:,:k]**2).sum(axis=-1)
        winners.extend((cost<=cost.min(axis=1,keepdims=True)+1e-12).argmax(axis=1))
        errors.append(error[:,:,k:])
        betas.append(B[idx])
    return np.array(winners),np.concatenate(errors),np.vstack(betas)


def check_width(e,num):
    rmse = np.sqrt((e**2).mean(axis=-1))
    ok = rmse<=rmse.min(axis=-1,keepdims=True)+.05
    assert sum(np.ptp(np.where(x)[0])>=20 for x in ok)==num
    return ok


def noise():
    gen = np.random.default_rng(SEED)
    for lang in ('EN','FI'):
        c = np.array(read(lang)['counts'])[:,0,:,:,0].sum(axis=1)/(9*CUT)
        paired = np.column_stack((c[::2,:5],c[1::2,5:]))
        residual = paired-paired.mean(axis=0)
        idx = gen.choice(24,(1999,24))
        for row in read('noise')[lang]['cases']:
            mu = row['h']+(6-row['h'])*(16/CUT)**row['b']
            win,e,b = project(mu+residual[idx].mean(axis=1),CUT,5)
            ok = check_width(e,row['ambiguity'])
            assert ok[:,0].sum()==row['allows_zero']
            assert ok[:,round(20*row['h'])].sum()==row['covers']
            for name,v in [('free',b[np.arange(len(b)),win]),('zero',b[:,0])]:
                np.testing.assert_allclose(np.percentile(v,[2.5,50,97.5]),row[name]['q'])


def horizon():
    gen = np.random.default_rng(SEED+4)
    for lang in ('EN','FI'):
        z = read(lang+'_horizon')
        full = []
        for s in independent(lang).values():
            rows = []
            for i in range(len(s)//3072):
                block = s[3072*i:3072*(i+1)]
                gen.permutation(list(block))
                gen.integers(16,size=len(block),dtype=np.uint8)
                rows.append([count(block[:n])[0]/n for n in z['cuts']])
            full.append(np.mean(rows,axis=0))
        np.testing.assert_allclose(full,np.array(z['curves'])[:,0])
        idx = gen.choice(17,(1999,17))
        for arm,name in enumerate(('verse','null','iid')):
            curves = np.array(z['curves'])[:,arm]
            for mode in ('short','scaled','pooled'):
                for scale,r in z[name+'_'+mode].items():
                    if scale=='1' and mode!='short':
                        continue
                    n = np.array(r['n'])
                    c = curves[:,[z['cuts'].index(v) for v in n]]
                    pairs = np.column_stack((c[::2,:-2],c[1::2,-2:]))
                    _,e,_ = project(pairs[idx].mean(axis=1),n,len(n)-2)
                    ok = check_width(e,r['count'])
                    assert ok[:,80].sum()==r['four']
                    assert ok[:,0].sum()==r['zero']


def dense():
    gen = np.random.default_rng(SEED+2)
    rng = random.Random(SEED+3)
    reg = json.loads(Path('results/work/W424/registration.json').read_text())
    lengths = reg['body_lengths']
    depths = {(i,j):d for i,j,d in reg['pair_depths']}
    for lang in ('EN','FI'):
        book = independent(lang)
        blocks = []
        for packet,(offsets,tries) in enumerate(read(lang+'_disjoint')):
            assert all((packet+r)%2==1 for r,a,t in offsets)
            raw = [book[r][a:a+n] for (r,a,_),n in zip(offsets,lengths)]
            for rep in range(tries+1):
                rows = []
                for i,w in enumerate(raw):
                    d = max([depths[j,i] for j in range(i)],default=0)
                    prefix = next((x[:d] for j,x in enumerate(rows) if depths[j,i]==d),'')
                    tail = list(w[d:])
                    if rep:
                        rng.shuffle(tail)
                    s = prefix+''.join(tail)
                    if any(s[depths[j,i]]==x[depths[j,i]] for j,x in enumerate(rows)):
                        break
                    rows.append(s)
                assert (len(rows)==9)==(rep==0 or rep==tries)
                if rep==0:
                    tree = rows
            blocks.append([[np.mean([count(w[:n])[0]/n for w in arm if len(w)>=n])
                            for n in range(16,137)] for arm in (tree,rows,raw)])
        idx = gen.choice(24,(1999,24))
        for i,name in enumerate(('tree','null','raw')):
            for n in (CUT,np.arange(16,99),np.arange(16,137)):
                k = sum(n<=64)
                c = np.array(blocks)[:,i,n-16]
                pairs = np.column_stack((c[::2,:k],c[1::2,k:]))
                _,e,_ = project(pairs[idx].mean(axis=1),n,k)
                r = read('dense')[lang+name+str(n[-1])]
                ok = check_width(e,r['mean']['count'])
                assert (ok[:,25]&ok[:,60]).sum()==r['mean']['pair']
                if 'uniform' in r:
                    mask = np.all(e<=.05+e.min(axis=1,keepdims=True),axis=2)
                    assert sum(m.any() and np.ptp(np.flatnonzero(m))>=20 for m in mask)==r['uniform']['count']


if __name__=='__main__':
    start = perf_counter()
    for test in (noise,dense,horizon):
        test()
        print(test.__name__,'ok',perf_counter()-start)
