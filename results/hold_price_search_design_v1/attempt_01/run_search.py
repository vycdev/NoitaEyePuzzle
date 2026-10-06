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
    'core': '73b321e26061e254dc4a4af98d202527c696b8f29efa602c75a696bfba7b53dc9',
    'physical': '600934f555d5feb3995436f63e353cc5d01efa9700487b05f14e678cd77356c0',
    'normalizer': '139767b09eb7d75feeda505eebaedb87478c2bba052834acd669d3df5a0cfadf',
}
OUT = Path(__file__).resolve().parent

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

def main():
    start = time.monotonic()
    gm = load(GROUP, 'group_bound', HASHES['group'])
    old = load(OLD, 'occupant', HASHES['old'])
    core = load(CORE, 'priced', HASHES['core'])
    phys = load(PHYS, 'physical', HASHES['physical'])
    norm = phys.load(NORM, HASHES['normalizer'], 'normalizer')
    data = phys.plant(2026100534, [7, 7, 17, 17, 17, 17], norm.normalize)
    times = {int(x): set(ts) for x, ts in data['normalized']['time_sets'].items()}
    prep = core.prepare(times, 8, gm)
    base, _ = old.partition_bound(prep['individual'], 8)
    grouped, path = gm.length_partition(prep['groups'], 8)

    # One path-subgradient candidate. At lambda=0, the grouped path is an
    # active relaxed allocation. Break its filler-identity ties by numeric
    # label; then take one half-step along the restoration-minus-reuse
    # subgradient: +1/2 if unused, -1/2 if reused, 0 if used once.
    usage = {label: 0 for label in prep['light']}
    selections = []
    for length, copies, mask, cost in path:
        m = copies * length - int(mask).bit_count()
        chosen = prep['light'][:m]
        for label in chosen:
            usage[label] += 1
        selections.append({'length': length, 'copies': copies, 'heavy_mask': mask,
                           'filler_slots': m, 'tie_broken_filler_labels': chosen,
                           'transition_cost': cost})
    prices = [Fraction(1, 2) if usage[label] == 0 else
              Fraction(-1, 2) if usage[label] > 1 else Fraction(0)
              for label in prep['light']]
    vector = {str(label): str(price) for label, price in zip(prep['light'], prices)}
    save('candidate.json', {'policy': 'one half-step along 1-usage subgradient of the zero-price grouped path; filler ties broken by ascending label',
                            'usage_counts': {str(x): usage[x] for x in prep['light']},
                            'group_path_selections': selections,
                            'prices': vector, 'baseline': base, 'grouped': grouped,
                            'prepare_seconds': time.monotonic() - start})
    bound, raw = core.evaluate_prepared(prep, prices, scale=1000000)
    elapsed = time.monotonic() - start
    result = {'status': 'PASS_SYNTHETIC_EVALUATION', 'seed': 2026100613,
              'plant_seed': 2026100534, 'partition': [7, 7, 17, 17, 17, 17],
              'support': len(data['normalized_support']), 'events': data['recurrence_checks'],
              'labels': len(times), 'baseline': base, 'unpriced_grouped': grouped,
              'priced_bound': bound, 'fixedpoint_value': str(raw), 'scale': 1000000,
              'policy': 'one half-step along 1-usage subgradient of zero-price grouped path',
              'prices': vector, 'usage_counts': {str(x): usage[x] for x in prep['light']},
              'elapsed_seconds': elapsed,
              'scope': 'Synthetic known-key physical plant only; candidate uses only normalized time sets and zero-price grouped path, not planted support/cycles. Price vector is a heuristic candidate, scored by the exact certified lower-bound evaluator.'}
    if elapsed > 60:
        result['status'] = 'UNKNOWN_CAP'
    save('result.json', result)
    print(json.dumps({'status': result['status'], 'baseline': base, 'grouped': grouped,
                      'priced': bound, 'elapsed_seconds': elapsed}))

if __name__ == '__main__':
    main()

