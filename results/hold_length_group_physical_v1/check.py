"""Fresh physical controls and full-size runtime profile for the grouped bound."""
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import time

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
BOUND = ROOT / 'scripts/hold_length_group_bound.py'
BOUND_SHA = '3e8fc4e0eb6ada9699f8dfbea0670f39257cde3a948acb77fc4f47f903684b29'
NORM = ROOT / 'scripts/hold_normalized_screen.py'
NORM_SHA = '139767b09eb7d75feeda505eebaedb87478c2bba052834acd669d3df5a0cfadf'
RECIPES = [(2026100534, [7, 7, 17, 17, 17, 17]), (2026100535, [2, 3, 5, 7, 11, 13, 17, 24])]


def write(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, indent=2)
        handle.write('\n')


def load(path, expected, name):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError('Frozen dependency changed: ' + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def step(deck, chosen, base, hold):
    card = deck[chosen]
    following = [None] * len(deck)
    for position in range(len(deck)):
        original = hold if position == chosen else chosen if position == hold else position
        following[base[position]] = deck[original]
    return card, following


def plant(seed, lengths, normalize):
    rng = random.Random(seed)
    if sum(lengths) != 82:
        raise ValueError('Bad physical partition')
    base, cycles, next_label = list(range(83)), [], 1
    for length in lengths:
        cycle = list(range(next_label, next_label + length))
        rng.shuffle(cycle)
        for i, label in enumerate(cycle):
            base[label] = cycle[(i + 1) % length]
        cycles.append(cycle)
        next_label += length
    support = {cycle[0] for cycle in cycles}
    support.update(rng.sample(sorted(set(range(1, 83)) - support), 27 - len(support)))
    initial = list(range(83))
    rng.shuffle(initial)
    first_code = min(support)
    at = initial.index(42)
    initial[first_code], initial[at] = initial[at], initial[first_code]
    first_card, post = step(initial, first_code, base, 0)
    if first_card != 42:
        raise ValueError('Planted common prefix failed')
    norm_base = [None] * 83
    for position in range(83):
        norm_base[post[position]] = post[base[position]]
    norm_support = {post[position] for position in support}
    rows, plaintext = [], []
    for index, length in enumerate([115, 115, 114, 114, 114, 114, 114, 114]):
        plain = [first_code] + [rng.choice(sorted(support)) for _ in range(length - 1)]
        deck, cipher = initial.copy(), []
        for position in plain:
            card, deck = step(deck, position, base, 0)
            cipher.append(card)
        rows.append([str(index), cipher])
        plaintext.append(plain)
    norm = normalize(rows, 83)
    if norm['status'] != 'APPLICABLE' or norm['hold'] != 42 or len(norm_support) != 27 or 42 in norm_support:
        raise ValueError('Normalization conditions failed')
    checks, observed = 0, set()
    for i, (_, frame) in enumerate(norm['frames']):
        for t, x in enumerate(frame):
            selected = x
            for _ in range(t):
                selected = norm_base[selected]
            expected = post[plaintext[i][t + 1]]
            if selected != expected or selected not in norm_support:
                raise ValueError('Frame recurrence differs from planted plaintext')
            checks += 1
            observed.add(selected)
    if checks != 906 or observed != norm_support:
        raise ValueError('Physical coverage/recurrence check failed')
    return {'seed': seed, 'partition': lengths, 'physical_hold': 0, 'base': base,
            'cycles': cycles, 'initial': initial, 'support': sorted(support),
            'plaintext': plaintext, 'cipher_rows': rows, 'normalized': norm,
            'normalized_base': norm_base, 'normalized_cycles': [[post[x] for x in cycle] for cycle in cycles],
            'normalized_support': sorted(norm_support), 'recurrence_checks': checks}


def main():
    write('STARTED.json', {'started_utc': datetime.now(timezone.utc).isoformat(),
        'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'bound_sha256': BOUND_SHA, 'normalizer_sha256': NORM_SHA,
        'recipes': RECIPES, 'size': 83, 'support': 27, 'physical_hold': 0, 'first_card': 42,
        'cipher_lengths': [115, 115, 114, 114, 114, 114, 114, 114],
        'menu': 'Two fixed physical plants, common reset and first plaintext, all keys retained. Compare every true length-group floor with observed support and require global individual<=grouped<=27.',
        'timeout_seconds': 60, 'actual_input_access': False})
    bound = load(BOUND, BOUND_SHA, 'group_bound')
    norm = load(NORM, NORM_SHA, 'normalizer')
    results = []
    for index, (seed, lengths) in enumerate(RECIPES):
        begun = time.monotonic()
        data = plant(seed, lengths, norm.normalize)
        write('plant_' + str(index) + '.json', data)
        times = {int(x): set(ts) for x, ts in data['normalized']['time_sets'].items()}
        got = bound.evaluate(times, 8, include_tables=True)
        if not got['individual_bound'] <= got['grouped_bound'] <= 27:
            raise ValueError('Known physical key contradicted')
        by_length = {}
        for cycle in data['normalized_cycles']:
            by_length.setdefault(len(cycle), []).append(cycle)
        groups = []
        for length, cycles in sorted(by_length.items()):
            members = {x for cycle in cycles for x in cycle}
            mask = sum(1 << i for i, x in enumerate(got['designated']) if x in members)
            actual = len(members & set(data['normalized_support']))
            floor = got['group_tables'][length][len(cycles)][mask]
            if floor is None or floor > actual:
                raise ValueError('True group support contradicted')
            groups.append({'length': length, 'copies': len(cycles), 'designated_mask': mask,
                           'floor': floor, 'observed_support': actual})
        if not got['grouped_bound'] <= sum(g['floor'] for g in groups) <= 27:
            raise ValueError('True partition group floor check failed')
        elapsed = time.monotonic() - begun
        if elapsed > 60:
            raise TimeoutError('Physical plant profile cap exceeded')
        summary = {key: got[key] for key in ('individual_bound', 'grouped_bound', 'individual_path', 'group_path', 'designated')}
        summary.update(seed=seed, status='PASS_SYNTHETIC_ONLY', elapsed_seconds=elapsed,
                       observed_support=27, observed_frame_labels=data['normalized']['observed_frame_labels'],
                       true_group_comparisons=groups, recurrence_checks=data['recurrence_checks'])
        write('bound_' + str(index) + '.json', summary)
        results.append(summary)
        print(json.dumps({'plant': index, 'status': summary['status'], 'individual': got['individual_bound'],
                          'grouped': got['grouped_bound'], 'elapsed_seconds': elapsed}), flush=True)
    write('COMPLETION.json', {'status': 'PASS_SYNTHETIC_ONLY', 'actual_input_access': False,
        'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'bound_sha256': BOUND_SHA, 'normalizer_sha256': NORM_SHA, 'results': results,
        'output_hashes': {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in sorted(OUT.glob('*.json'))}})


if __name__ == '__main__':
    main()
