"""One independent calibration and control stream per language & depth."""
import time
from base import (np, gen, rng, texts, CELLS, C, A, ranks, count, audit_ranks, roundtrip, EP,
                  EQ, EC, CP, CQ, CC, TMP, dump)


def draw(lang,m,role,n):
    g = rng(role,lang,m,'text')
    bg = gen(role,lang,m,'bits')
    tg = gen(role,lang,m,'tables')
    stats = [0,0]
    rows = []
    t = time.perf_counter()
    for lo in range(0,n,250):
        size = min(n-lo,250)
        x = texts(g,lang,size,stats)
        bits = bg.integers(2,size=(size,A[lang]),dtype=np.int16)
        h = C['hist'](x,'Hb'+str(m),1,bits,A[lang])
        y = ranks(tg,x,h)
        vals = count(y)
        retained = bits[np.arange(size)[:,None],x[:,EP,EC]] == bits[np.arange(size)[:,None],x[:,EQ,EC]]
        miss = (h[:,CP,CC] != h[:,CQ,CC]).sum(1)
        floor = C['count'](C['equal'](x) & C['equal'](h))
        assert (floor <= vals[:,[2,1]]).all() and (vals[:,0] <= miss).all()
        if not lo:
            audit_ranks(x[:100],h[:100],bits[:100],y[:100],m)
        if role=='own':
            roundtrip(y,10)
        elif not lo:
            roundtrip(y[:100],10)
        rows.append(np.column_stack((vals,retained,miss,floor)).astype(np.int16))
    a = np.concatenate(rows)
    assert a.shape == (n,13)
    np.save(TMP/f'{role}-{lang}{m}.npy',a)
    summary = dict(n=n,redraws=stats,retention=a[:,3:10].sum(0),
                   keep_hist=np.bincount(a[:,3:10].sum(1),minlength=8),
                   hist={s:np.bincount(a[:,i]) for i,s in enumerate('MRK')},
                   seconds=round(time.perf_counter()-t,4))
    print(lang,m,role,stats,summary['seconds'],flush=True)
    return summary


if __name__ == '__main__':
    data = {}
    t = time.perf_counter()
    for lang,m in CELLS:
        data[lang+str(m)] = {role:draw(lang,m,role,n) for role,n in
                             [('train',10000),('cal',9999),('own',500)]}
    dump('simulation',dict(cells=data, seconds=time.perf_counter()-t))
