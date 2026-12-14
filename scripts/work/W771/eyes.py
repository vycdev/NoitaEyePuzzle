"""W771 eye run: lag profile E(L), N1 (penalised swap chain) and N3 (Gibbs) nulls, mixing check, fixed decision.
Usage: python -I eyes.py [n_draws] [sweeps]"""
import json
import random
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w771lib as L

Q = lambda a, q: float(np.quantile(a, q))


def ks_p(a, b):
    a, b = np.sort(a), np.sort(b)
    allv = np.concatenate([a, b])
    d = np.max(np.abs(np.searchsorted(a, allv, 'right') / len(a) - np.searchsorted(b, allv, 'right') / len(b)))
    ne = len(a) * len(b) / (len(a) + len(b))
    lam = (np.sqrt(ne) + 0.12 + 0.11 / np.sqrt(ne)) * d
    j = np.arange(1, 101)
    return float(min(1.0, max(0.0, 2 * np.sum((-1) ** (j - 1) * np.exp(-2 * lam ** 2 * j ** 2))))), float(d)


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 9999
    sweeps = float(sys.argv[2]) if len(sys.argv) > 2 else 20
    t0 = time.time()
    rows = L.load_eyes()
    atl, atl_rows = L.atlas_set()
    S = L.Structure(rows, atlas=atl)
    res = dict(n=n, sweeps=sweeps, beta=L.BETA)
    res['structure'] = dict(slots=S.ns, free=len(S.free), permutable=len(S.perm), units=len(S.units),
                            unit_sizes=[len(u) for u in S.units], unit_members=S.unit_members,
                            must_differ_pairs=S.nmust, maxdeg=S.maxdeg)
    idx = {k: S.index_arrays(k) for k in ('prim', 'all', 'raw')}
    V0 = L.with_dummy(S.val, 1)
    eye = {}
    for k in idx:
        E, ev, nc = L.rates(V0, idx[k])
        eye[k] = dict(E=E[0].tolist(), events=ev[0].tolist(), cells=nc.tolist())
    eye['atl_only'] = dict(cells=[len(S.cells[l]['atl']) for l in range(31)],
                           events=[int((S.val[S.cells[l]['atl'][:, 0]] == S.val[S.cells[l]['atl'][:, 1]]).sum())
                                   if len(S.cells[l]['atl']) else 0 for l in range(31)])
    sm = L.summarize(np.array([eye['prim']['E']]))
    eye['prim'].update({k: float(v[0]) for k, v in sm.items()})
    res['eye'] = eye
    # lag-0 events: clocks and panel pairs
    ev0 = []
    for a, b in S.cells[0]['prim']:
        if S.val[a] == S.val[b]:
            ev0.append(dict(c=int(S.clock[a]), glyph=int(S.val[a]), A=sorted(L.SHORT[p] for p in S.mem[a]),
                            B=sorted(L.SHORT[p] for p in S.mem[b])))
    ev0.sort(key=lambda d: (d['c'], d['A'], d['B']))
    res['lag0_events'] = ev0
    # code checks: 8 relabelled packets, 8 random-deck packets
    rr = random.Random(7711)
    same = True
    for _ in range(8):
        perm = list(range(83))
        rr.shuffle(perm)
        rows2 = [[r[0]] + [perm[v] for v in r[1:]] for r in rows]
        S2 = L.Structure(rows2, atlas=atl)
        for k in ('prim', 'all', 'raw'):
            E2, _, _ = L.rates(L.with_dummy(S2.val, 1), S2.index_arrays(k))
            same &= np.allclose(E2[0], eye[k]['E'])
    rd = random.Random(7712)
    D = L.deck()
    for _ in range(8):
        head = D[:74]
        rd.shuffle(head)  # the statistic never reads the deck; the packet keeps the eyes
        S2 = L.Structure([list(r) for r in rows], atlas=atl)
        E2, _, _ = L.rates(L.with_dummy(S2.val, 1), S2.index_arrays('prim'))
        same &= np.allclose(E2[0], eye['prim']['E'])
    res['code_checks_16_packets_identical'] = bool(same)
    print('structure', res['structure']['slots'], res['structure']['permutable'], res['structure']['units'],
          'code checks', same, round(time.time() - t0, 1), flush=True)
    # N1
    rng = np.random.default_rng(771)
    t1 = time.time()
    N1, vshare = L.n1_draws(S, n, sweeps, rng)
    res['n1_valid_share'] = vshare
    res['n1_seconds'] = round(time.time() - t1, 1)
    print('N1 done', res['n1_seconds'], vshare, flush=True)
    out = {}
    for k in ('prim', 'all', 'raw'):
        En, evn, nc = L.rates(N1, idx[k])
        out[k] = En
    En = out['prim']
    sm1 = L.summarize(En)
    e = res['eye']['prim']
    mu, sd = En.mean(0), En.std(0, ddof=1)
    z_eye = (np.array(e['E']) - mu) / sd
    z_null = (En - mu) / sd
    p_scan = float((1 + (z_null.max(1) >= z_eye.max()).sum()) / (n + 1))
    n1 = dict(mean_E=mu.tolist(), sd_E=sd.tolist(), z_eye=z_eye.tolist(),
              E0_q999=Q(sm1['E0'], .999), E0_q999_normal=float(sm1['E0'].mean() + 3.0902 * sm1['E0'].std(ddof=1)),
              S3_q025=Q(sm1['S3'], .025), S3_q975=Q(sm1['S3'], .975),
              S3_normal=[float(sm1['S3'].mean() - 1.96 * sm1['S3'].std(ddof=1)),
                         float(sm1['S3'].mean() + 1.96 * sm1['S3'].std(ddof=1))],
              S3E0_q999=Q(sm1['S3E0'], .999),
              E0_mean=float(sm1['E0'].mean()), E0_sd=float(sm1['E0'].std(ddof=1)),
              p0=float((1 + (sm1['E0'] >= e['E0']).sum()) / (n + 1)),
              p_S3=float((1 + (sm1['S3'] >= e['S3']).sum()) / (n + 1)),
              p_S3E0=float((1 + (sm1['S3E0'] >= e['S3E0']).sum()) / (n + 1)),
              p_scan=p_scan, argmax_z_eye=int(np.argmax(z_eye)),
              Z0_q95=Q(sm1['Z0'], .95), rank0_first_share=float((sm1['rank0'] == 1).mean()),
              p_Z0=float((1 + (sm1['Z0'] >= e['Z0']).sum()) / (n + 1)))
    # flatness of the excess over N1
    ex = np.array(e['E']) - mu
    n1['excess'] = dict(L0=float(ex[0]), L1_3_mean=float(ex[1:4].mean()), L4_30_mean=float(ex[4:].mean()),
                        L4_30_z=float(ex[4:].sum() / np.sqrt((sd[4:] ** 2).sum())))
    for k in ('all', 'raw'):
        Ek = out[k]
        e0 = res['eye'][k]['E'][0]
        n1['p0_' + k] = float((1 + (Ek[:, 0] >= e0).sum()) / (n + 1))
        n1['p0_' + k + '_bonf3'] = min(1.0, 3 * n1['p0_' + k])
        n1['mean_E0_' + k] = float(Ek[:, 0].mean())
    n1['p0_bonf3'] = min(1.0, 3 * n1['p0'])
    res['n1'] = n1
    # decision
    clock = e['E0'] > n1['E0_q999'] and e['rank0'] == 1 and n1['S3_q025'] <= e['S3'] <= n1['S3_q975']
    cursor = e['S3E0'] > n1['S3E0_q999'] and e['rank0'] > 1
    nothing = e['rank0'] > 1 and e['Z0'] < 2
    res['eye_decision'] = 'CLOCK-TIED' if clock else 'CURSOR-LIKE' if cursor else 'NOTHING' if nothing else 'UNCLEAR'
    print('decision', res['eye_decision'], flush=True)
    # mixing check: 2,000 chains at sweeps and 2*sweeps
    rngm = np.random.default_rng(7715)
    A1, _ = L.n1_draws(S, 2000, sweeps, rngm)
    A2, _ = L.n1_draws(S, 2000, 2 * sweeps, rngm)
    mix = {}
    for nm, X in (('B', A1), ('2B', A2)):
        mix[nm] = {k: v for k, v in L.summarize(L.rates(X, idx['prim'])[0]).items()}
    mres = {}
    ok = True
    for k in ('E0', 'S3', 'Z0'):
        a, b = mix['B'][k], mix['2B'][k]
        pk, dk = ks_p(a, b)
        dm = abs(a.mean() - b.mean()) / sm1[k].std(ddof=1)
        mres[k] = dict(mean_B=float(a.mean()), mean_2B=float(b.mean()), diff_in_sd=float(dm), ks_p=pk)
        ok &= dm < 0.1 and pk > 0.01
    disp = float((A1[:, S.perm] != S.val[S.perm]).mean())
    mres['displaced_share_B'] = disp
    mres['passed'] = bool(ok)
    res['mixing'] = mres
    print('mixing', mres, flush=True)
    # N3
    t2 = time.time()
    rng3 = np.random.default_rng(7716)
    N3 = L.with_dummy(S.val, n)
    for k in range(0, n, 2500):
        L.gibbs_sweeps(S, N3[k:k + 2500], sweeps, rng3)
    assert (L.violations(S, N3) == 0).all()
    E3 = L.rates(N3, idx['prim'])[0]
    sm3 = L.summarize(E3)
    res['n3'] = dict(mean_E=E3.mean(0).tolist(), E0_mean=float(sm3['E0'].mean()),
                     p0=float((1 + (sm3['E0'] >= e['E0']).sum()) / (n + 1)),
                     p_S3=float((1 + (sm3['S3'] >= e['S3']).sum()) / (n + 1)),
                     events0_mean=float(E3[:, 0].mean() * res['eye']['prim']['cells'][0]),
                     seconds=round(time.time() - t2, 1))
    res['seconds'] = round(time.time() - t0, 1)
    json.dump(res, open(L.OUT / 'eyes.json', 'w'), indent=1)
    print(json.dumps({k: res[k] for k in ('eye_decision', 'n1_valid_share', 'seconds')}))


if __name__ == '__main__':
    main()
