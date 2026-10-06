from __future__ import annotations
import hashlib, importlib.util, itertools, json, random, time
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[2]
GROUP = ROOT / 'scripts/hold_length_group_bound.py'
ORACLE = ROOT / 'scripts/hold_occupant_bound.py'
GROUP_SHA = '3e8fc4e0eb6ada9699f8dfbea0670f39257cde3a948acb77fc4f47f903684b29'
ORACLE_SHA = 'beb119a63e88dc66e9840f1e0de443a3a3295cb0997bb04b92c8a3c7dda817d0'
SEED = 2026100606
SCALE = 2
GRID = (F(-1, 2), F(0), F(1, 2))

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def load(path, name, expected):
    if digest(path) != expected:
        raise ValueError('dependency source hash mismatch: ' + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module

def ceil_f(value): return -((-value.numerator) // value.denominator)
def floor_scaled(value): return (SCALE * value).numerator // (SCALE * value).denominator

def tangent(x0, overlap):
    den = x0 + 2 * overlap
    if den == 0: return F(1), F(0)
    return x0 * (x0 + 4 * overlap) / den**2, -2 * overlap * x0**2 / den**2

def build_tables(times, k, gm):
    individual, groups, meta = gm.tables(times, k)
    heavy, light = meta['designated'], meta['rest']
    labels = heavy + light
    n = len(labels); nh = len(heavy)
    by_length = {}
    for length in range(1, n + 1):
        residues = [{t % length for t in times[x]} for x in labels]
        sizes = [len(s) for s in residues]
        overlap = [[0] * n for _ in labels]
        for i in range(n):
            for j in range(i + 1, n):
                if length > 1:
                    overlap[i][j] = overlap[j][i] = max(
                        len(residues[i] & {(v + d) % length for v in residues[j]})
                        for d in range(1, length))
        by_length[length] = sizes, overlap
    return individual, groups, meta, by_length

def lower_bound(times, k, prices, gm, fixed):
    individual, groups, meta, data = build_tables(times, k, gm)
    heavy, light = meta['designated'], meta['rest']
    n = len(heavy) + len(light); nh = len(heavy); full = (1 << nh) - 1
    prices = tuple(F(p) for p in prices)
    if len(prices) != len(light) or any(SCALE * p != int(SCALE * p) for p in prices):
        raise ValueError('price vector does not lie on the fixed scale')
    # Each DP entry is scaled integer cost when fixed=True, otherwise exact rational.
    zero = 0 if fixed else F(0)
    dp = {(0, 0): zero}
    for length in range(1, n + 1):
        nxt = dict(dp)
        sizes, ov = data[length]
        light_pairs = sorted((ov[i][j] for i in range(nh, n) for j in range(i + 1, n)), reverse=True)
        for (covered, used), value in tuple(dp.items()):
            available = full ^ used
            sub = available
            while True:
                hidx = [i for i in range(nh) if sub >> i & 1]
                incidence_h = sum(sizes[i] for i in hidx)
                hh = sum(ov[i][j] for a, i in enumerate(hidx) for j in hidx[a + 1:])
                cross = [sum(ov[i][nh + j] for i in hidx) for j in range(len(light))]
                for copies in range(1, (n - covered) // length + 1):
                    m = copies * length - len(hidx)
                    if m < 0 or m > len(light): continue
                    old = groups[length][copies][sub]
                    if old is None: continue
                    overlap_upper = hh + sum(sorted(cross, reverse=True)[:m])
                    pair_count = (m // length) * (length * (length - 1) // 2) + (m % length) * (m % length - 1) // 2
                    overlap_upper += sum(light_pairs[:pair_count])
                    light_sizes = sizes[nh:]
                    low_i = F(incidence_h + sum(sorted(light_sizes)[:m]))
                    high_i = F(incidence_h + (sum(sorted(light_sizes)[-m:]) if m else 0))
                    tangent_floors = []
                    for x0 in sorted(set((low_i, high_i))):
                        alpha, beta = tangent(x0, F(overlap_upper))
                        costs = sorted(alpha * light_sizes[j] - prices[j] for j in range(len(light)))
                        tangent_floors.append(alpha * incidence_h + beta + sum(costs[:m], F(0)))
                    adjusted_old = F(old) - sum(sorted(prices, reverse=True)[:m], F(0))
                    edge = max([adjusted_old] + tangent_floors)
                    edge_value = floor_scaled(edge) if fixed else edge
                    key = (covered + copies * length, used | sub)
                    candidate = value + edge_value
                    if key not in nxt or candidate < nxt[key]: nxt[key] = candidate
                if sub == 0: break
                sub = (sub - 1) & available
        dp = nxt
    price_total = sum(prices, F(0))
    path_cost = F(dp[(n, full)], SCALE) if fixed else dp[(n, full)]
    return ceil_f(path_cost + price_total), path_cost + price_total

def run():
    gm = load(GROUP, 'hold_group_bound', GROUP_SHA)
    oracle = load(ORACLE, 'hold_occupant_oracle', ORACLE_SHA)
    rng = random.Random(SEED)
    records = []
    begun = time.monotonic()
    for case in range(10):
        n = 4
        times = {x: set(rng.sample(range(9), rng.randrange(4))) for x in range(n)}
        exact = oracle.exact_oracle(times)
        checked = 0; best_exact = 0; best_fixed = 0; max_round_gap = F(0)
        # k=2 leaves two independent filler prices; this bounded 3x3 menu is fixed.
        for prices in itertools.product(GRID, repeat=n - 2):
            exact_bound, raw = lower_bound(times, 2, prices, gm, False)
            fixed_bound, raw_fixed = lower_bound(times, 2, prices, gm, True)
            if fixed_bound > exact or exact_bound > exact:
                raise AssertionError({'case': case, 'prices': list(map(str, prices)),
                                      'fractional': exact_bound, 'fixed': fixed_bound,
                                      'oracle': exact})
            if fixed_bound > exact_bound:
                raise AssertionError('fixed-point bound exceeded its exact-rational counterpart')
            max_round_gap = max(max_round_gap, raw - raw_fixed)
            best_exact = max(best_exact, exact_bound); best_fixed = max(best_fixed, fixed_bound)
            checked += 1
        records.append({'case': case, 'time_sets': {str(k): sorted(v) for k, v in times.items()},
                        'exact_support_oracle': exact, 'price_vectors_checked': checked,
                        'best_fractional_bound': best_exact, 'best_fixed_bound': best_fixed,
                        'max_raw_rounding_loss': str(max_round_gap)})
    elapsed = time.monotonic() - begun
    if elapsed > 60: raise TimeoutError(f'control exceeded 60 seconds: {elapsed}')
    return {'status': 'PASS_SYNTHETIC_FIXED_POINT', 'seed': SEED, 'scale': SCALE,
            'price_grid': [str(p) for p in GRID], 'cases': records,
            'total_price_vectors': sum(x['price_vectors_checked'] for x in records),
            'elapsed_seconds': elapsed}

if __name__ == '__main__':
    started = json.loads((HERE / 'STARTED.json').read_text(encoding='utf-8'))
    if started['checker_sha256'] != digest(Path(__file__)):
        raise ValueError('checker source changed after STARTED')
    result = run()
    raw = (json.dumps(result, indent=2) + '\n').encode()
    (HERE / 'result.json').write_bytes(raw)
    (HERE / 'COMPLETION.json').write_text(json.dumps({'status': result['status'],
        'checker_sha256': started['checker_sha256'], 'result_sha256': hashlib.sha256(raw).hexdigest(),
        'cases': len(result['cases']), 'vectors': result['total_price_vectors'],
        'elapsed_seconds': result['elapsed_seconds']}, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': result['status'], 'cases': len(result['cases']),
                      'vectors': result['total_price_vectors'], 'elapsed_seconds': result['elapsed_seconds']}))
