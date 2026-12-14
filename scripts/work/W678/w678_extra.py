"""W678 extras: refined chain rate (more replicates), exploratory deficit check, power control."""
import json, sys
import numpy as np
from decks import deck_from, SEED, P
from w678_links import (load, power, events, count_cells, chains_batch, maps_from, cond_perm, GAPS, POWERS)

msgs = load('messages.json')
dr, _ = deck_from(SEED, 'round'); dt, _ = deck_from(SEED, 'trunc')
real = maps_from(dr, dt)
tails = (dr[74:], dt[74:])
all9 = list(range(9)); eight = [i for i in range(9) if i != 3]
out = {}
rng = np.random.default_rng(6781)


def gen(kind, n):
    res = []
    for _ in range(n):
        if kind == 'N1':
            res.append(maps_from(rng.permutation(83), rng.permutation(83)))
        elif kind == 'N2':
            s = int(rng.integers(1, P))
            res.append(maps_from(deck_from(s, 'round')[0], deck_from(s, 'trunc')[0]))
        else:
            res.append(maps_from(cond_perm(rng, tails[0]), cond_perm(rng, tails[1])))
    return np.array(res)  # n x 12 x 83

# (1) refined chain rate on all nine messages, bodies from c1
NREP = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
CH = 2000
ref = {}
ev9 = events(msgs, 1, all9); ev8 = events(msgs, 1, eight, drop_prefixes_of=3)
deficit = {k: {'B': [], 'A': []} for k in ('N1', 'N2', 'N3')}
for kind in ('N1', 'N2', 'N3'):
    ge6_any = 0; ge6_dr1 = 0; ge6_single_deck = 0; run4_any = 0; n = 0
    lmax_hist = {}
    for start in range(0, NREP, CH):
        stack = gen(kind, CH)
        lb, rb = chains_batch(stack.reshape(-1, 83), msgs, 1, all9)
        lb = lb.reshape(CH, 12); rb = rb.reshape(CH, 12)
        ge6_any += int((lb.max(1) >= 6).sum())
        ge6_dr1 += int((lb[:, 0] >= 6).sum())
        ge6_single_deck += int((lb[:, :6].max(1) >= 6).sum())
        run4_any += int((rb.max(1) >= 4).sum())
        for v in lb.max(1):
            lmax_hist[int(v)] = lmax_hist.get(int(v), 0) + 1
        if start < 2000:  # gap-wise counts for exploratory deficit view, 2000 replicates
            for maps in stack:
                deficit[kind]['B'].append(count_cells(maps, ev9))
                deficit[kind]['A'].append(count_cells(maps, ev8))
        n += CH
    ref[kind] = {'replicates': n, 'chain_ge6_any_of_12_maps': ge6_any, 'rate_any': (1 + ge6_any) / (n + 1),
                 'chain_ge6_under_D^1_slot_only': ge6_dr1, 'chain_ge6_any_power_one_deck': ge6_single_deck,
                 'run_ge4_any_of_12': run4_any, 'rate_run4': (1 + run4_any) / (n + 1), 'chain_max_hist': lmax_hist}
    print(kind, ref[kind], flush=True)
out['refined_chain_all9_c1'] = ref

# (2) exploratory (NOT pre-registered): deficit of links, by gap, summed over the 12 maps, lower tail
obsB = np.array(count_cells(real, ev9)); obsA = np.array(count_cells(real, ev8))
expl = {}
for kind in ('N1', 'N2', 'N3'):
    for ds, obs in (('B', obsB), ('A', obsA)):
        mat = np.array(deficit[kind][ds])  # R x 48, cell order deck, power, gap
        R = mat.shape[0]
        rows = {}
        for gi, m in enumerate(GAPS):
            idx = [di * 24 + pi * 4 + gi for di in range(2) for pi in range(6)]
            o = int(obs[idx].sum()); nl = mat[:, idx].sum(1)
            rows[f'gap{m}'] = {'obs': o, 'null_mean': float(nl.mean()), 'null_sd': float(nl.std()),
                               'p_lower': float((1 + (nl <= o).sum()) / (R + 1))}
        o = int(obs.sum()); nl = mat.sum(1)
        rows['all'] = {'obs': o, 'null_mean': float(nl.mean()), 'null_sd': float(nl.std()),
                       'p_lower': float((1 + (nl <= o).sum()) / (R + 1))}
        expl[f'{kind}_{ds}'] = rows
        print(kind, ds, {k: (v['obs'], round(v['null_mean'], 1), round(v['p_lower'], 4)) for k, v in rows.items()}, flush=True)
out['exploratory_deficit'] = expl

# (3) power control (pre-declared): synthetic no-repeat bodies with planted lookups under a random Q
lens = [len(c) for c in msgs]
prng = np.random.default_rng(6782)
powres = {}
for f in (0.03, 0.06, 0.10):
    det = 0; pvals = []
    for t in range(20):
        Q = prng.permutation(83); Qinv = np.empty(83, int); Qinv[Q] = np.arange(83)
        syn = []
        for L in lens:
            c = [int(prng.integers(83))]
            for k in range(1, L):
                if k >= 2 and prng.random() < f and Qinv[c[-1]] != c[-1]:
                    c.append(int(Qinv[c[-1]]))  # planted link: Q[c_k] = c_(k-1)
                else:
                    x = int(prng.integers(82)); x = x + (x >= c[-1]); c.append(x)
            syn.append(c)
        ev = events(syn, 1, list(range(9)))
        obs = np.array(count_cells(maps_from(Q, prng.permutation(83)), ev))
        nullm = np.array([count_cells(maps_from(prng.permutation(83), prng.permutation(83)), ev) for _ in range(200)])
        Rn = nullm.shape[0]
        p_obs = ((1 + (nullm >= obs[None, :]).sum(0)) / (Rn + 1)).min()
        ge = (nullm[:, None, :] >= nullm[None, :, :]); cnt = ge.sum(0) - 1 + (obs[None, :] >= nullm)
        p_null = ((1 + cnt) / (Rn + 1)).min(1)
        pc = (1 + (p_null <= p_obs).sum()) / (Rn + 1)
        pvals.append(float(pc)); det += pc <= 0.01
    powres[str(f)] = {'detected_at_0.01': int(det), 'of': 20, 'median_corrected_p': float(np.median(pvals))}
    print('power f', f, powres[str(f)], flush=True)
out['power_control'] = powres
json.dump(out, open('extra.json', 'w'), indent=1)
