"""One decision function for controls, header and eyes. Numerators are in units of 1/10001."""
from itertools import product, combinations
import json
import time

import numpy as np
from common import (X, E, OUT, TMP, HIST, LANG, READ, SPEC, F, NEXT, grid,
                    score, loops, ref_trace, output)
from nulls import header
from own_plants import physically_encode


def calibrated():
    bands = json.loads((OUT / 'calibration.json').read_text())['bands']
    table = np.zeros((2, 2, 4, len(NEXT)+1), np.int32)
    for fi, li, hi in product(range(2), range(2), range(4)):
        v = bands[f'{HIST[hi]}/{LANG[li]}/{1+2*fi}']['A']
        assert sum(v) == 10000
        table[fi, li, hi] = 1 + np.cumsum(np.pad(v, (0, len(NEXT)+1-len(v))))
    return table


def holm(p):
    rank = np.argsort(p, axis=-1, kind='stable')
    x = np.take_along_axis(p, rank, axis=-1) * np.arange(4, 0, -1)
    return np.minimum(10001, np.take_along_axis(np.maximum.accumulate(x, axis=-1),
                                                np.argsort(rank, axis=-1), axis=-1))


def closed(p):
    """Independent Holm by closed Bonferroni, including ties."""
    out = np.zeros_like(p)
    for n in range(1, 5):
        for subset in combinations(range(4), n):
            value = n * np.min(p[..., list(subset)], axis=-1)
            for i in subset:
                out[..., i] = np.maximum(out[..., i], value)
    return np.minimum(out, 10001)


def decide(counts, table):
    r = counts[..., 1]
    good = r >= 0
    assert good[..., 0].all()
    # lookup by observed R, returning EN27 and FI30 values and all four histories
    p = table.transpose(0, 3, 1, 2)[F, np.maximum(r, 0)]
    p[~good] = 0
    per = p.max(axis=-2)
    raw = per.max(axis=-2)
    adj, local = holm(raw), holm(per)
    assert np.array_equal(adj, closed(raw)) and np.array_equal(local, closed(per))
    return dict(p=p, raw=raw, adj=adj, local=local, flags=20*adj <= 10001,
                reader_flags=(20*local <= 10001) & good[..., None])


def band(a):
    return [int(np.min(a)), *np.percentile(a, [5, 50, 95]).tolist(), int(np.max(a)), round(float(a.mean()), 4)]


def controls():
    t0 = time.perf_counter()
    table = calibrated()
    datasets = np.load(TMP / 'nulls.npz')
    ctl = {}
    for typ, arr in datasets.items():
        d = decide(arr, table)
        ctl[typ] = dict(n=len(arr), flags=d['flags'].sum(0).tolist(),
                        local=d['reader_flags'].sum(0).tolist(), valid=(arr[..., 1]>=0).sum(0).tolist())
    own = np.load(TMP / 'own.npz')
    arr, forced = own['counts'], own['forced']
    false = np.zeros((4, 2, 13), int)
    loc = np.zeros_like(false)
    data = {}
    for h, l in product(range(4), range(2)):
        d = decide(arr[h, l], table)
        for j, name in enumerate(READ):
            false[h, l, j] = d['flags'][j, :, h].sum()
            loc[h, l, j] = d['reader_flags'][j, :, j, h].sum()
            k = arr[h, l, j, :, j]
            assert (k >= forced[h, l, F[j]]).all()
            if name in ('RF', 'D9.c1', 'D9.c3'):
                a = forced[h, l, F[j]]
                data[f'{HIST[h]}/{LANG[l]}/{name}'] = dict(
                    F=band(a[:, 0]), A=band(a[:, 1]), K=band(k[:, 0]), R=band(k[:, 1]),
                    RminusA=band(k[:, 1]-a[:, 1]), joint=k.tolist())
    power = (np.array(ctl['N3']['flags']) >= 160) & (false.max(axis=(1, 2)) <= 25)
    local_power = (np.array(ctl['N3']['local']) >= 160) & (loc.max(axis=1).T <= 25)
    out = dict(histories=HIST, readers=READ, nulls=ctl, own_global=false.tolist(), own_local=loc.tolist(),
               power=power.tolist(), local_power=local_power.tolist(), sec=time.perf_counter()-t0)
    output('controls', out)
    output('own', data)
    print(ctl, 'max false', false.max((1, 2)), 'power', power, flush=True)
    return out


def target():
    t0 = time.perf_counter()
    ctl = json.loads((OUT / 'controls.json').read_text())
    table = calibrated()
    nulls = {**np.load(TMP / 'nulls.npz'), **header()}
    counts = score(grid([E]), audit=1)
    assert counts.shape == (1, 13, 2) and (counts >= 0).all()
    details = {}
    for j, (name, spec) in enumerate(SPEC.items()):
        dn, fr, st = spec
        vals = ref_trace(E, spec)
        assert physically_encode(name, vals[None])[0] == E
        k, events = loops(vals, coords=True)
        short = 'RF' if not dn else ('SD/'+dn if fr.startswith('c') else 'M/'+dn+'/'+fr)
        assert X.EYE_COUNTS[short] == k[0] and counts[0, j].tolist() == k
        details[name] = dict(counts=k, events=events)
    assert details['RF']['counts'] == [67, 0]
    d = decide(counts, table)
    verdict = ['NOTHING' if a and b else 'UNCLEAR' for a, b in zip(d['flags'][0], ctl['power'])]
    result = dict(eyes=details, readers=READ, histories=HIST, eligible_starts=len(NEXT),
                  **{k: v[0].tolist() for k, v in d.items()}, verdict=verdict)
    for typ, null in nulls.items():
        assert (null[:, 0, 0] >= 0).all()
        d0 = decide(null, table)
        summary = {}
        for j, name in enumerate(READ):
            k, a = counts[0, j]
            v = null[:, j]
            v = v[v[:, 0]>=0]
            x, y = v.T
            summary[name] = dict(n=len(x), K=band(x), R=band(y),
                                 geK=int((x>=k).sum()), leR=int((y<=a).sum()),
                                 both=int(((x>=k) & (y<=a)).sum()), zero=int((y==0).sum()))
        result[typ] = dict(flags=d0['flags'].sum(0).tolist(), readers=summary,
                           local=d0['reader_flags'].sum(0).tolist())
        output('joint_'+typ, dict(readers=READ, KR=null.tolist(), global_flags=d0['flags'].astype(int).tolist()))
    result['seconds'] = time.perf_counter()-t0
    output('target', result)
    print(details, result['raw'], result['adj'], verdict)


if __name__ == '__main__':
    import sys
    {'controls': controls, 'target': target}[sys.argv[1]]()
