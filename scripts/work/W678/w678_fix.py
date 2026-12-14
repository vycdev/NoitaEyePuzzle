"""W678 correction: max-z menu statistic (no rank floor), power control with it, exploratory gap-1 breakdown."""
import json
import numpy as np
from decks import deck_from, SEED, P
from w678_links import load, events, count_cells, maps_from, null_maps, power, GAPS, POWERS

msgs = load('messages.json')
dr, _ = deck_from(SEED, 'round'); dt, _ = deck_from(SEED, 'trunc')
real = maps_from(dr, dt); tails = (dr[74:], dt[74:])
all9 = list(range(9)); eight = [i for i in range(9) if i != 3]
R = 1000
rng = np.random.default_rng(678)  # identical null decks to the main run
store = {k: [null_maps(k, rng, tails) for _ in range(R)] for k in ('N1', 'N2', 'N3')}
out = {'maxz': {}}


def maxz_test(mat, obs):
    mu = mat.mean(0); sd = mat.std(0); sd[sd == 0] = 1
    z_obs = (obs - mu) / sd; z_null = ((mat - mu) / sd).max(1)
    return float(z_obs.max()), int(z_obs.argmax()), float((1 + (z_null >= z_obs.max()).sum()) / (len(mat) + 1))

cells = [f'{d}^{e}_gap{m}' for d in ('Dr', 'Dt') for e in POWERS for m in GAPS]
for ds, ev in (('A_eight_c1', events(msgs, 1, eight, drop_prefixes_of=3)), ('B_all9_c1', events(msgs, 1, all9))):
    obs = np.array(count_cells(real, ev))
    for kind in ('N1', 'N2', 'N3'):
        mat = np.array([count_cells(m, ev) for m in store[kind]])
        z, ci, p = maxz_test(mat, obs)
        out['maxz'][f'{ds}_{kind}'] = {'max_z': z, 'cell': cells[ci], 'obs': int(obs[ci]), 'corrected_p': p}
        print(ds, kind, out['maxz'][f'{ds}_{kind}'], flush=True)

# power control with the max-z statistic (planted gap-1 links under a random Q, Q in the Dr role)
lens = [len(c) for c in msgs]
prng = np.random.default_rng(6783)
pw = {}
for f in (0.01, 0.02, 0.03, 0.06):
    ps = []
    for t in range(20):
        Q = prng.permutation(83); Qinv = np.empty(83, int); Qinv[Q] = np.arange(83)
        syn = []
        for L in lens:
            c = [int(prng.integers(83))]
            for k in range(1, L):
                if k >= 2 and prng.random() < f and Qinv[c[-1]] != c[-1]:
                    c.append(int(Qinv[c[-1]]))
                else:
                    x = int(prng.integers(82)); c.append(x + (x >= c[-1]))
            syn.append(c)
        ev = events(syn, 1, all9)
        obs = np.array(count_cells(maps_from(Q, prng.permutation(83)), ev))
        mat = np.array([count_cells(maps_from(prng.permutation(83), prng.permutation(83)), ev) for _ in range(500)])
        ps.append(maxz_test(mat, obs)[2])
    ps = np.array(ps)
    pw[str(f)] = {'planted_links_expected': round(f * 900, 1), 'detected_p<=0.01': int((ps <= 0.01).sum()), 'of': 20,
                  'median_p': float(np.median(ps))}
    print('power', f, pw[str(f)], flush=True)
out['power_maxz'] = pw

# exploratory: gap-1 counts per map, early (k<=40) vs late (k>40), data set A, N2 decks
ev_full = {}
w2 = msgs[3]
for part, lo, hi in (('early', 2, 40), ('late', 41, 10**6)):
    A = []; B = []; seen = set()
    for idx in eight:
        c = msgs[idx]
        for k in range(max(2, lo), min(len(c), hi + 1)):
            pref = tuple(c[1:k + 1])
            if pref in seen or (len(w2) > k and tuple(w2[1:k + 1]) == pref):
                continue
            seen.add(pref); A.append(c[k - 1]); B.append(c[k])
    ev_full[part] = (np.array(A), np.array(B))
names = [f'{d}^{e}' for d in ('Dr', 'Dt') for e in POWERS]
expl = {}
for part, (A, B) in ev_full.items():
    o = np.array([int((M[B] == A).sum()) for M in real])
    mat = np.array([[int((M[B] == A).sum()) for M in maps] for maps in store['N2']])
    tot = mat.sum(1)
    expl[part] = {'pairs': int(len(A)), 'per_map_obs': dict(zip(names, o.tolist())),
                  'per_map_null_mean': float(mat.mean()), 'sum_obs': int(o.sum()), 'sum_null_mean': float(tot.mean()),
                  'sum_p_lower': float((1 + (tot <= o.sum()).sum()) / (R + 1))}
    print('expl', part, expl[part], flush=True)
out['exploratory_gap1_split_N2'] = expl
json.dump(out, open('fix.json', 'w'), indent=1)
