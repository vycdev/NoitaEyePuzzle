from __future__ import annotations
import hashlib, importlib.util, json, time
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
GROUP = ROOT / 'scripts/hold_length_group_bound.py'
OLD = ROOT / 'scripts/hold_occupant_bound.py'
CORE = ROOT / 'scripts/hold_priced_bound_v3.py'
PHYS = ROOT / 'results/hold_length_group_physical_v1/check.py'
NORM = ROOT / 'scripts/hold_normalized_screen.py'
HASHES = {
    'group': '3e8fc4e0eb6ada9699f8dfbea0670f39257cde3a948acb77fc4f47f903684b29',
    'old': 'beb119a63e88dc66e9840f1e0de443a3a3295cb0997bb04b92c8a3c7dda817d0',
    'core': '73b321e26061e254dc4aaf98d202527c696b8f29efa602c75a696bfba7b53dc9',
    'physical': '600934f555d5feb3995436f63e353cc5d01efa9700487b05f14e678cd77356c0',
    'normalizer': '139767b09eb7d75feeda505eebaedb87478c2bba052834acd669d3df5a0cfadf',
}
OUT = Path(__file__).resolve().parent
UPDATES = 5
PRICE_HALF_CAP = 8
SCALE = 1000000

def load(path, name, expected):
    raw = path.read_bytes()
    got = hashlib.sha256(raw).hexdigest()
    if got != expected:
        raise ValueError(f'dependency hash mismatch: {path} {got}')
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def save(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=2) + '\n', encoding='utf-8')

def freeze_zero_branches(prep, core):
    # Fix exactly one valid lower-bound branch per transition at zero price.
    # Tie order: old group floor, then i_min tangent, then distinct i_max.
    choices = []
    for length in range(1, prep['n'] + 1):
        row = []
        sizes = prep['light_sizes_aligned_by_length'][length]
        for copies, mask, m, old_floor, ih, M, i_min, i_max in prep['records'][length]:
            candidates = [(Fraction(old_floor), 'old', None, None, None, None)]
            xs = [i_min] + ([i_max] if i_max != i_min else [])
            for x0 in xs:
                A, B, D2 = core._moment_tangent_coeffs(x0, M)
                vals = sorted(2 * A * s for s in sizes)[:m]
                value = Fraction(2 * A * ih + 2 * B + sum(vals), 2 * D2)
                candidates.append((value, 'tangent', x0, A, B, D2))
            best = max(range(len(candidates)), key=lambda i: candidates[i][0])
            value, kind, x0, A, B, D2 = candidates[best]
            row.append((copies, mask, m, old_floor, ih, value, kind, x0, A, B, D2))
        choices.append(row)
    return choices

def fixed_branch_dp(prep, branches, prices_half):
    n, k, u = prep['n'], prep['k'], prep['u']
    width, full = 1 << k, (1 << k) - 1
    transitions = [None] * (n + 1)
    selected_ids = [None] * (n + 1)
    for length in range(1, n + 1):
        rows = [None] + [[None] * width for _ in range(n // length)]
        ids = [None] + [[None] * width for _ in range(n // length)]
        sizes = prep['light_sizes_aligned_by_length'][length]
        for copies, mask, m, old_floor, ih, zero_value, kind, x0, A, B, D2 in branches[length - 1]:
            if kind == 'old':
                order = sorted(range(u), key=lambda j: (-prices_half[j], prep['light'][j]))
                chosen = order[:m]
                cost = old_floor * SCALE - sum(prices_half[j] for j in chosen) * (SCALE // 2)
            else:
                coeffs = [2 * A * sizes[j] - prices_half[j] * D2 for j in range(u)]
                chosen = sorted(range(u), key=lambda j: (coeffs[j], prep['light'][j]))[:m]
                numerator = 2 * A * ih + 2 * B + sum(coeffs[j] for j in chosen)
                cost = (numerator * SCALE) // (2 * D2)
            rows[copies][mask] = cost
            ids[copies][mask] = chosen
        transitions[length], selected_ids[length] = rows, ids

    dp = [None] * ((n + 1) * width)
    dp[0] = 0
    traces = []
    for length in range(1, n + 1):
        following = dp.copy()
        choices = [0] * len(dp)
        for covered in range(n):
            max_copies = (n - covered) // length
            if not max_copies:
                continue
            offset = covered * width
            for used in range(width):
                value = dp[offset + used]
                if value is None:
                    continue
                available = full ^ used
                sub = available
                while True:
                    target_mask = used | sub
                    for copies in range(1, max_copies + 1):
                        add = transitions[length][copies][sub]
                        if add is None:
                            continue
                        target = (covered + length * copies) * width + target_mask
                        total = value + add
                        if following[target] is None or total < following[target]:
                            following[target] = total
                            choices[target] = copies * width + sub
                    if sub == 0:
                        break
                    sub = (sub - 1) & available
        traces.append(choices)
        dp = following
    covered, mask = n, full
    path = []
    for length in range(n, 0, -1):
        code = traces[length - 1][covered * width + mask]
        if not code:
            raise ValueError('fixed-branch DP path reconstruction failed')
        copies, sub = divmod(code, width)
        path.append((length, copies, sub, selected_ids[length][copies][sub]))
        covered -= length * copies
        mask ^= sub
    if covered or mask:
        raise ValueError('fixed-branch DP path incomplete')
    path.reverse()
    usage = {label: 0 for label in prep['light']}
    for _, _, _, chosen in path:
        for j in chosen:
            usage[prep['light'][j]] += 1
    restored = dp[n * width + full] + sum(prices_half) * (SCALE // 2)
    return restored, path, usage

def main():
    begun = time.monotonic()
    gm = load(GROUP, 'group_bound', HASHES['group'])
    old = load(OLD, 'occupant', HASHES['old'])
    core = load(CORE, 'priced', HASHES['core'])
    phys = load(PHYS, 'physical', HASHES['physical'])
    norm = phys.load(NORM, HASHES['normalizer'], 'normalizer')
    data = phys.plant(2026100534, [7, 7, 17, 17, 17, 17], norm.normalize)
    times = {int(x): set(ts) for x, ts in data['normalized']['time_sets'].items()}
    prep = core.prepare(times, 8, gm)
    base, _ = old.partition_bound(prep['individual'], 8)
    grouped, _ = gm.length_partition(prep['groups'], 8)
    branches = freeze_zero_branches(prep, core)

    prices = [0] * prep['u']
    best_raw = None
    best_prices = None
    best_path = None
    best_usage = None
    history = []
    for iteration in range(UPDATES + 1):
        raw, path, usage = fixed_branch_dp(prep, branches, prices)
        history.append({'iteration': iteration, 'scaled_value': raw,
                        'floor_bound': -((-raw) // SCALE),
                        'min_price_half_units': min(prices, default=0),
                        'max_price_half_units': max(prices, default=0)})
        if best_raw is None or raw > best_raw:
            best_raw, best_prices, best_path, best_usage = raw, list(prices), path, usage
        if iteration == UPDATES:
            break
        for i, label in enumerate(prep['light']):
            gradient = 1 - usage[label]
            if gradient > 0:
                prices[i] = min(PRICE_HALF_CAP, prices[i] + 1)
            elif gradient < 0:
                prices[i] = max(-PRICE_HALF_CAP, prices[i] - 1)

    price_q = [Fraction(v, 2) for v in best_prices]
    candidate = {str(label): str(value) for label, value in zip(prep['light'], price_q)}
    save('search.json', {'policy': 'freeze one zero-price maximizing valid branch per transition (old floor, else lower-incidence endpoint tangent, tie order fixed); maximize this concave branch-only dual with five simultaneous half-grid subgradient updates, price cap +/-4; retain best of six iterates',
                         'fixed_branch_counts': {kind: sum(1 for row in branches for rec in row if rec[6] == kind) for kind in ('old', 'tangent')},
                         'iteration_history': history, 'best_fixed_branch_scaled_value': best_raw,
                         'best_fixed_branch_value': str(Fraction(best_raw, SCALE)),
                         'best_prices': candidate,
                         'best_path': [{'length': l, 'copies': c, 'heavy_mask': msk,
                                        'selected_filler_labels': [prep['light'][j] for j in ids]} for l, c, msk, ids in best_path],
                         'usage_counts': {str(x): best_usage[x] for x in prep['light']},
                         'baseline': base, 'unpriced_grouped': grouped,
                         'search_elapsed_seconds': time.monotonic() - begun})
    bound, raw = core.evaluate_prepared(prep, price_q, scale=SCALE)
    elapsed = time.monotonic() - begun
    result = {'status': 'PASS_SYNTHETIC_EVALUATION' if elapsed <= 60 else 'UNKNOWN_CAP',
              'seed': 2026100613, 'plant_seed': 2026100534,
              'partition': [7, 7, 17, 17, 17, 17], 'support': len(data['normalized_support']),
              'events': data['recurrence_checks'], 'labels': len(times), 'baseline': base,
              'unpriced_grouped': grouped, 'priced_bound': bound,
              'fixedpoint_value': str(raw), 'scale': SCALE,
              'fixed_branch_dual_bound': -((-best_raw) // SCALE),
              'price_policy': 'best of zero plus five half-grid subgradient iterates on a frozen, concave one-branch-per-transition surrogate',
              'prices': candidate, 'elapsed_seconds': elapsed,
              'scope': 'One synthetic known-key physical plant only. Each fixed branch is itself a certified lower bound; the full evaluator dominates it pointwise. The branch search is a heuristic and the selected vector is rescored by the full certified evaluator. No actual input.'}
    if bound > len(data['normalized_support']):
        raise AssertionError('Priced bound exceeds planted support')
    save('result.json', result)
    print(json.dumps({'status': result['status'], 'baseline': base, 'grouped': grouped,
                      'fixed_branch_dual': result['fixed_branch_dual'], 'priced': bound,
                      'elapsed_seconds': elapsed}))

if __name__ == '__main__':
    main()

