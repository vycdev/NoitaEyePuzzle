"""W678: lookup links c_k <-> c_(k-m) through the seeded deck, with three matched nulls.
Usage: python -I w678_links.py messages.json out.json [R]"""
import json, sys
import numpy as np
from decks import deck_from, SEED, P

ORDER = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
NAMES = ['E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5']
POWERS = [1, -1, 2, -2, 3, -3]
GAPS = [1, 2, 3, 4]


def load(path):
    m = json.load(open(path))['messages']
    return [list(m[k]['values']) for k in ORDER]


def power(perm, e):
    perm = np.asarray(perm)
    inv = np.empty_like(perm); inv[perm] = np.arange(len(perm))
    base = perm if e > 0 else inv
    out = np.arange(len(perm))
    for _ in range(abs(e)):
        out = base[out]
    return out


def events(msgs, start, keep_msgs, drop_prefixes_of=None):
    """Deduped (a, b) pairs per gap: a = c_(k-m), b = c_k, k-m >= start. Dedupe by prefix c_start..c_k."""
    w2 = msgs[3]
    out = {}
    for m in GAPS:
        seen = set(); A = []; B = []
        for idx in keep_msgs:
            c = msgs[idx]
            for k in range(start + m, len(c)):
                pref = tuple(c[start:k + 1])
                if pref in seen:
                    continue
                seen.add(pref)
                if drop_prefixes_of is not None:
                    o = msgs[drop_prefixes_of]
                    if len(o) > k and tuple(o[start:k + 1]) == pref:
                        continue
                A.append(c[k - m]); B.append(c[k])
        out[m] = (np.array(A), np.array(B))
    return out


def count_cells(maps, ev):
    """maps: list of 12 arrays (deck x power). returns 48 counts ordered deck, power, gap."""
    res = []
    for M in maps:
        for m in GAPS:
            A, B = ev[m]
            res.append(int((M[B] == A).sum()))
    return res


def chains_batch(Ms, msgs, start, keep_msgs):
    """Ms: (N, 83) stacked maps. Returns (N,) longest mixed-gap chain and (N,) longest gap-1 run."""
    Ms = np.asarray(Ms)
    N = Ms.shape[0]
    bestL = np.ones(N, dtype=int); bestR = np.ones(N, dtype=int)
    for idx in keep_msgs:
        c = np.array(msgs[idx]); n = len(c)
        Mc = Ms[:, c]  # N x n : M[c_k]
        L = np.ones((N, n), dtype=int); R = np.ones((N, n), dtype=int)
        for k in range(start, n):
            for m in GAPS:
                if k - m >= start:
                    hit = Mc[:, k] == c[k - m]
                    L[:, k] = np.where(hit, np.maximum(L[:, k], L[:, k - m] + 1), L[:, k])
                    if m == 1:
                        R[:, k] = np.where(hit, R[:, k - 1] + 1, 1)
        bestL = np.maximum(bestL, L[:, start:].max(1)); bestR = np.maximum(bestR, R[:, start:].max(1))
    return bestL, bestR


def chains(maps, msgs, start, keep_msgs):
    L, R = chains_batch(np.array(maps), msgs, start, keep_msgs)
    return L.tolist(), R.tolist()


def chain_detail(M, msgs, start, keep_msgs, minlen):
    """List chains reaching minlen: (message, positions, symbols)."""
    found = []
    for idx in keep_msgs:
        c = msgs[idx]; n = len(c)
        L = [1] * n; prev = [None] * n
        for k in range(start, n):
            for m in GAPS:
                if k - m >= start and M[c[k]] == c[k - m] and L[k - m] + 1 > L[k]:
                    L[k] = L[k - m] + 1; prev[k] = k - m
        for k in range(start, n):
            if L[k] >= minlen:
                pos = []; j = k
                while j is not None:
                    pos.append(j); j = prev[j]
                pos = pos[::-1]
                found.append((NAMES[idx], pos, [c[p] for p in pos]))
    return found


def maps_from(dr, dt):
    return [power(dr, e) for e in POWERS] + [power(dt, e) for e in POWERS]


def cond_perm(rng, tail):
    rest = np.array([x for x in range(83) if x not in set(tail)])
    rng.shuffle(rest)
    return np.concatenate([rest, np.array(tail)])


def null_maps(kind, rng, real_tails):
    if kind == 'N1':
        return maps_from(rng.permutation(83), rng.permutation(83))
    if kind == 'N2':
        s = int(rng.integers(1, P))
        return maps_from(deck_from(s, 'round')[0], deck_from(s, 'trunc')[0])
    if kind == 'N3':
        return maps_from(cond_perm(rng, real_tails[0]), cond_perm(rng, real_tails[1]))


def upper_p(null_mat, x):
    # null_mat: R x cells; x: cells -> per-cell upper-tail p with +1 correction
    R = null_mat.shape[0]
    return (1 + (null_mat >= x[None, :]).sum(0)) / (R + 1)


def menu_minp(null_mat, obs):
    R = null_mat.shape[0]
    p_obs = upper_p(null_mat, obs).min()
    # each null replicate's own min p against the remaining replicates (leave-one-out)
    # exchangeable reference: each null replicate is scored against the other R-1 replicates plus the observed
    ge = (null_mat[:, None, :] >= null_mat[None, :, :])  # r, r', cell : null r >= null r'
    cnt = ge.sum(0) - 1 + (obs[None, :] >= null_mat)  # others >= it, plus observed >= it
    p_null = ((1 + cnt) / (R + 1)).min(1)
    return float(p_obs), float((1 + (p_null <= p_obs).sum()) / (R + 1))


def run(msgs, R, out_path):
    dr, _ = deck_from(SEED, 'round'); dt, _ = deck_from(SEED, 'trunc')
    real = maps_from(dr, dt)
    tails = (dr[74:], dt[74:])
    all9 = list(range(9)); eight = [i for i in range(9) if i != 3]
    datasets = {
        'A_eight_c1': (events(msgs, 1, eight, drop_prefixes_of=3), 1, eight),
        'B_all9_c1': (events(msgs, 1, all9), 1, all9),
        'S_all9_c0': (events(msgs, 0, all9), 0, all9),
        'S_eight_c0': (events(msgs, 0, eight, drop_prefixes_of=3), 0, eight),
    }
    cell_names = [f'{d}^{e}_gap{m}' for d in ('Dr', 'Dt') for e in POWERS for m in GAPS]
    result = {'cells': cell_names, 'R': R, 'datasets': {}}
    rng = np.random.default_rng(678)
    null_store = {k: [] for k in ('N1', 'N2', 'N3')}
    for kind in ('N1', 'N2', 'N3'):
        for r in range(R):
            null_store[kind].append(null_maps(kind, rng, tails))
    for name, (ev, start, keep) in datasets.items():
        obs = np.array(count_cells(real, ev))
        L, Rr = chains(real, msgs, start, keep)
        dd = {'n_pairs_by_gap': {m: int(len(ev[m][0])) for m in GAPS},
              'obs_counts': obs.tolist(), 'obs_total': int(obs.sum()),
              'obs_chain_by_map': L, 'obs_run_by_map': Rr,
              'obs_chain_max': max(L), 'obs_run_max': max(Rr), 'nulls': {}}
        for kind in ('N1', 'N2', 'N3'):
            mats = [count_cells(maps, ev) for maps in null_store[kind]]
            stack = np.array(null_store[kind]).reshape(-1, 83)
            lb, rb = chains_batch(stack, msgs, start, keep)
            lb = lb.reshape(R, 12); rb = rb.reshape(R, 12)
            Lmax = lb.max(1).tolist(); Rmax = rb.max(1).tolist()
            Lmaxd = {'Dr': lb[:, :6].max(1).tolist(), 'Dt': lb[:, 6:].max(1).tolist()}
            mat = np.array(mats)
            pmin, pcorr = menu_minp(mat, obs)
            tot = mat.sum(1)
            Lmax = np.array(Lmax); Rmax = np.array(Rmax)
            dd['nulls'][kind] = {
                'mean_counts': mat.mean(0).round(3).tolist(),
                'per_cell_p': upper_p(mat, obs).round(4).tolist(),
                'menu_min_p': pmin, 'menu_corrected_p': pcorr,
                'total_null_mean': float(tot.mean()), 'total_null_sd': float(tot.std()),
                'total_p_upper': float((1 + (tot >= obs.sum()).sum()) / (R + 1)),
                'chain_max_null_hist': {int(v): int((Lmax == v).sum()) for v in np.unique(Lmax)},
                'P_chain_ge_obs': float((1 + (Lmax >= max(L)).sum()) / (R + 1)),
                'P_chain_ge_6': float((1 + (Lmax >= 6).sum()) / (R + 1)),
                'P_chain_ge_6_Dr_only': float((1 + (np.array(Lmaxd['Dr']) >= 6).sum()) / (R + 1)),
                'run_max_null_hist': {int(v): int((Rmax == v).sum()) for v in np.unique(Rmax)},
                'P_run_ge_obs': float((1 + (Rmax >= max(Rr)).sum()) / (R + 1)),
                'P_run_ge_4': float((1 + (Rmax >= 4).sum()) / (R + 1)),
            }
        dd['real_chains_ge4'] = {f'{d}^{e}': chain_detail(real[i], msgs, start, keep, 4)
                                 for i, (d, e) in enumerate([(d, e) for d in ('Dr', 'Dt') for e in POWERS])}
        result['datasets'][name] = dd
    json.dump(result, open(out_path, 'w'), indent=1)
    return result


if __name__ == '__main__':
    msgs = load(sys.argv[1])
    R = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
    res = run(msgs, R, sys.argv[2])
    for name, dd in res['datasets'].items():
        print(name, 'pairs', dd['n_pairs_by_gap'], 'total', dd['obs_total'], 'chain', dd['obs_chain_max'], 'run', dd['obs_run_max'])
        for kind, nd in dd['nulls'].items():
            print('  ', kind, 'minp %.4f corr %.4f | total null %.1f+-%.1f p %.4f | P(L>=obs) %.4f P(L>=6) %.4f | P(run>=obs) %.4f' % (
                nd['menu_min_p'], nd['menu_corrected_p'], nd['total_null_mean'], nd['total_null_sd'], nd['total_p_upper'],
                nd['P_chain_ge_obs'], nd['P_chain_ge_6'], nd['P_run_ge_obs']))
