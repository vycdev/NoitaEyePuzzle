"""Cross-check compact summaries, full table support, aliases and regenerated scopes."""
import json
import time
import numpy as np
from base import (A, C, CELLS, CP, CC, LANG, OUT, TMP, LEN, X, dump,
                  gen, rng, texts, ranks, count)
from decide import get
from fresh import SIZES
from replay_forget import DIFF
from forget import PAT
from condition import OBS
from verify import rebuild, replay, large


def data(name):
    return json.loads((OUT/(name+'.json')).read_text())


class FullTables:
    """Complete the observed practice entries on first use in W772 panel order."""
    def __init__(self,x,h,y,b,a):
        self.a = a
        self.bits = iter(b.tolist())
        self.tables = {}
        for j,n in enumerate(LEN):
            for c in range(1,n):
                row = self.tables.setdefault((c,int(h[j,c])),{})
                u,v = int(x[j,c]),int(y[j,c])
                assert row.setdefault(u,v)==v
        self.source = iter(self.tables.values())

    def randrange(self,n):
        assert n==2
        return next(self.bits)

    def sample(self,domain,n):
        assert n==self.a
        row = next(self.source)
        other = iter(sorted(set(domain)-set(row.values())))
        full = [row[i] if i in row else next(other) for i in range(n)]
        assert len(set(full))==n
        return full


def support(lang,m):
    args = ('train',lang,m)
    x = texts(rng(*args,'text'),lang,250,[0,0])
    b = gen(*args,'bits').integers(2,size=(250,A[lang]),dtype=np.int16)
    h = C['hist'](x,'Hb'+str(m),1,b,A[lang])
    y = ranks(gen(*args,'tables'),x,h)
    ref = get('train',lang+str(m))[:250]
    assert np.array_equal(count(y),ref[:,:3])
    total = 0
    for i in range(100):
        g = FullTables(x[i],h[i],y[i],b[i],A[lang])
        old,bits = X.hist_letters(x[i],1,('Hb',m),g,A[lang])
        assert bits==b[i].tolist()
        assert (old[x[i]>=0]==h[i][x[i]>=0]).all()
        rebuilt = X.random_tables_y(g,x[i],old,1,A[lang])
        assert np.array_equal(rebuilt,y[i]) and next(g.source,None) is None
        assert X.count_eq(rebuilt)==ref[i,2]
        total += len(g.tables)
    return total


def packets(key):
    out = data('simulation')['cells'][key]
    for stage,n in [('train',10000),('cal',9999),('own',500)]:
        a = get(stage,key)
        assert len(a)==n
        assert a[:,3:10].sum(0).tolist()==out[stage]['retention']
        assert np.bincount(a[:,3:10].sum(1),minlength=8).tolist()==out[stage]['keep_hist']
        assert (a[:,0]<=a[:,10]).all() and (a[:,[2,1]]>=a[:,11:13]).all()
        assert np.load(TMP/f'large-{key}-{stage}.npy',mmap_mode='r').shape==(SIZES[stage],9)
    rec = data('aware_'+key)
    for policy in ('last','suffix'):
        a = np.load(TMP/f'aware-{key}-{policy}.npy')
        d = rec['cells'][policy]
        for label,x in [('total',a),('raw',a[a[:,4]>0])]:
            r = d[label]
            assert len(x)==r['n']
            assert int((x[:,0]==0).sum())==r['zero_M']
            assert int((x[:,1]<=1).sum())==r['le_one_R']
            assert int(((x[:,1]<=1)&(x[:,2]<=56)).sum())==r['also_le56_K']
        assert [np.bincount(col).tolist() for col in a.T]==d['hist']
        if policy=='suffix':
            assert not a[:,0].any()


def independent_summaries():
    for lang in LANG:
        proj = data('designer_'+lang)
        assert proj['maxima']==data('recheck_'+lang)['maxima']
        assert not np.array(proj['caps']).any()
        v = np.load(TMP/f'partition-{lang}.npy')
        assert len(v)==10000 and np.all(v>=0)
        assert (v[:,:,:,2]>=v[:,:,:,1]).all()
        assert (v[:,:,:,0]>=v[:,:,:,2]).all()
        for m in (2,3,4):
            a = data('forget_'+lang+str(m))
            b = data('replay_'+lang)[str(m)]
            assert a['minima']==b['minima'] and a['dropout']==b['physical']
            assert a['any_and_wider']==b['union']
        weighted = data('condition_'+lang)['data']
        for d in weighted.values():
            a = np.array(d['batches'])
            assert a.shape==(20,8) and d['n']==500000
            assert np.allclose(a[:,2:4].sum(0)/a[:,0].sum(),d['conditional'])
            assert np.isclose(a[:,0].sum()**2/a[:,1].sum(),d['eff'])
            assert d['eff']>=500
    for lang,m in CELLS:
        d = data('visible_'+lang+str(m))
        a = np.array(d['batches'])
        assert a.shape==(20,15)
        assert np.allclose(a[:,3:9].sum(0)/a[:,0].sum(),d['conditional'])
        assert np.isclose(a[:,0].sum()**2/a[:,1].sum(),d['eff'])
        assert np.array_equal(a[:,9:].sum(0),d['contributing'])
        assert (a[:,3]+a[:,4]<=a[:,0]+1e-12).all()
        assert (a[:,5]+a[:,6]<=a[:,7]+1e-12).all()
        assert (a[:,8]<=a[:,5]+1e-12).all()
        f = data('focus_'+lang)[str(m)]
        v = np.array(f['batches']).reshape(20,2,3)
        assert d['n']==f['n']==3000000
        assert (v[:,1,:]<=v[:,0,:]+1e-12).all()
        for j,s in enumerate(v.transpose(1,2,0)):
            total,squares,contributions = s.sum(1)
            assert contributions==f['contributing'][j]
            ess = total**2/squares if squares else 0
            assert np.isclose(ess,f['eff'][j]) and ess<=contributions+1e-9
            ratio = s[0].mean()/a[:,0].mean()
            se = np.hypot(s[0].std(ddof=1),ratio*a[:,0].std(ddof=1))
            se /= np.sqrt(20)*a[:,0].mean()
            np.testing.assert_allclose([ratio,se],[f['prob'][j],f['se'][j]],rtol=1e-10)


if __name__ == '__main__':
    t = time.perf_counter()
    x = rebuild()
    assert replay(x)==data('verified')['fixed']
    assert large(x)==data('verified')['fresh_ranks_checked']
    assert np.array_equal(PAT,DIFF)
    assert np.array_equal(DIFF.sum(1),19+x[:,0])
    positions = [t-25 if p==0 else t-21+25 for p,t in zip(CP,CC)]
    for j,key in enumerate(data('eyes')['readers']):
        assert np.array_equal(DIFF[j,positions],OBS.get(key,OBS['D.'+key.split('.')[1]]))
    totals = {}
    for lang,m in CELLS:
        key = lang+str(m)
        packets(key)
        totals[key] = support(lang,m)
    independent_summaries()
    result = dict(confirmed=True,W772_complete=totals,seconds=time.perf_counter()-t)
    dump('audit',result)
    print(result)
