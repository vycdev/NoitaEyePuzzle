"""Assignment upper bounds only. No chart, plaintext or key output."""
from time import monotonic
from itertools import combinations
import json
import numpy as np
from scipy.optimize import linear_sum_assignment
from sun import ORDERS, OUT, T, NAMES, SEG, ABC, rng, load, books, forward, locations


def bound(w):
    # Reindex columns so the diagonal has the proposed maximum weight.
    _,p = linear_sum_assignment(w,maximize=True)
    z = w[:,p]
    delta = z-z.diagonal()[:,None]
    price = np.zeros(len(z),dtype=int)
    for _ in range(len(z)):
        nxt = (price[:,None]+delta).max(axis=0)
        if np.array_equal(nxt,price):
            break
        price = nxt
    row = z.diagonal()-price
    assert (row[:,None]+price>=z).all()
    assert row.sum()+price.sum()==np.trace(z)
    return int(row.sum()+price.sum())


def panel_counts(rows,paths):
    weights,ranks = [],[]
    for row in rows:
        counts = np.zeros((len(row),83),dtype=int)
        counts[np.arange(len(row)),row] = 1
        weights.append(counts.T @ (paths[:len(row)]<30))
        ranks.append(np.bincount(paths[np.arange(len(row)),row],minlength=83))
    return np.stack(weights),np.stack(ranks)


def check():
    for bi,K in enumerate(books()):
        for i in range(12):
            seg = ORDERS[i*10]
            f = forward(seg)[i%2]
            inv = locations(seg)[i%2]
            r = rng('ceiling',bi*12+i)
            label = np.array(r.sample(range(83),83))
            rows = [label[f[np.arange(T),list(v[:T])]] for v in K[:9]]
            weights,_ = panel_counts(rows,inv)
            assert bound(weights.sum(axis=0))==9*T
            # At one clock replace a correct card by an outside card.
            rows[0][i] = label[f[i,30]]
            damaged,_ = panel_counts(rows,inv)
            assert int(damaged.sum(axis=0)[label,np.arange(83)].sum())==9*T-1
            assert 9*T-1<=bound(damaged.sum(axis=0))<=9*T
    w = np.eye(83,dtype=int)*30
    w[0,0] -= 1
    w[0,1] += 1
    assert bound(w)==83*30-1


def run():
    start = monotonic()
    check()
    rows = [r[1:] for r in load().values()]
    sizes = np.array(list(map(len,rows)))
    triples = np.array(list(combinations(range(9),3)))
    lens = sizes[triples].sum(axis=1)
    result = []
    for words in ORDERS:
        for path,f in zip(locations(words),forward(words)):
            w,h = panel_counts(rows,path)
            direct = np.zeros_like(w)
            for i,row in enumerate(rows):
                for t,c in enumerate(row):
                    direct[i,c,f[t,:30]] += 1
                assert h[i].tolist()==np.bincount([list(f[t]).index(c) for t,c in enumerate(row)],
                                                 minlength=83).tolist()
            assert np.array_equal(direct,w)
            a = np.array([bound(m) for m in w])
            b = np.array([bound(w[g].sum(axis=0)) for g in triples])
            c = bound(w.sum(axis=0))
            assert (b<=a[triples].sum(axis=1)).all() and c<=a.sum()
            assert (b+sizes.sum()-lens>=c).all()
            def top(x):
                return np.sort(x,axis=-1)[...,-30:].sum(axis=-1)
            result.append(dict(initial=[c,a.tolist(),b.tolist()],
                               ranks=[int(top(h.sum(axis=0))),top(h).tolist(),
                                      top(h[triples].sum(axis=1)).tolist()]))
    out = dict(seconds=monotonic()-start,lengths=sizes.tolist(),triples=triples.tolist(),
               counts=result)
    (OUT/'ceilings.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    print(out['seconds'])
    for field in ('initial','ranks'):
        for group in (result[:1],result[1:2],result[2:]):
            c,a,b = map(np.array,zip(*(v[field] for v in group)))
            print(field,'shared',c.max(),'independent',a.sum(axis=1).max(),
                  'solo',np.max(a/sizes),'triple',np.max(b/lens),
                  'independent triple',np.max(a[:,triples].sum(axis=-1)/lens),
                  'counts',[(b*100>=q*lens).sum().item() for q in (90,95,100)])


if __name__=='__main__':
    run()
