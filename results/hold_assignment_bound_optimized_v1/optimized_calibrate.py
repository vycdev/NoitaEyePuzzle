"""Cache pair-overlap data by cycle length; preserve the exact bound formula."""
import hashlib
import importlib.util
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
REFERENCE_PATH = ROOT / 'results' / 'hold_assignment_bound_design_v1' / 'bound_design.py'
PHYSICAL_PATH = ROOT / 'results' / 'hold_assignment_physical_calibration_v1' / 'calibrate.py'
STARTED_PATH = HERE / 'STARTED.json'


def sha(path):
    import hashlib
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def optimized_bound(labels, times, designated_count=8):
    """Equivalent bound; cache label sizes and pair maxima once per length."""
    labels = tuple(labels)
    n = len(labels)
    if n == 0:
        return 0, {'designated': [], 'states': 1, 'cost_entries': 0}
    designated = tuple(sorted(labels, key=lambda x: (-len(times[x]), x))[:min(designated_count, n)])
    rest = tuple(x for x in labels if x not in designated)
    k = len(designated)
    full = (1 << k) - 1
    pair_costs = {}

    for length in range(1, n + 1):
        sets = [frozenset(t % length for t in times[x]) for x in designated]
        sizes = [len(s) for s in sets]
        pairmax = [[0] * k for _ in range(k)]
        for i in range(k):
            for j in range(i + 1, k):
                if length > 1:
                    pairmax[i][j] = max(
                        len(sets[i] & {(r + d) % length for r in sets[j]})
                        for d in range(1, length)
                    )
        incidence = [0] * (full + 1)
        pair_sum = [0] * (full + 1)
        largest = [0] * (full + 1)
        pair_floor = [0] * (full + 1)
        for mask in range(1, full + 1):
            bit = mask & -mask
            i = bit.bit_length() - 1
            prev = mask ^ bit
            incidence[mask] = incidence[prev] + sizes[i]
            largest[mask] = max(largest[prev], sizes[i])
            pair_sum[mask] = pair_sum[prev] + sum(
                pairmax[min(i, j)][max(i, j)]
                for j in range(k) if prev >> j & 1
            )
        quantiles = sorted(len({t % length for t in times[x]}) for x in rest)
        for mask in range(full + 1):
            h = mask.bit_count()
            if h > length:
                continue
            count = incidence[mask]
            if count:
                denom = count + 2 * pair_sum[mask]
                cauchy = (count * count + denom - 1) // denom
                pair_floor[mask] = max(largest[mask], cauchy)
            q = length - h
            if q > len(rest):
                continue
            rest_cost = quantiles[q - 1] if q else 0
            pair_costs[length, mask] = max(pair_floor[mask], rest_cost)

    infinity = n + 1
    dp = {(0, 0): 0}
    for covered in range(n):
        states = [(mask, value) for (pos, mask), value in dp.items() if pos == covered]
        for mask, value in states:
            available = full ^ mask
            sub = available
            while True:
                h = sub.bit_count()
                for length in range(max(1, h), n - covered + 1):
                    cost = pair_costs.get((length, sub))
                    if cost is None:
                        continue
                    key = (covered + length, mask | sub)
                    candidate = value + cost
                    if candidate < dp.get(key, infinity):
                        dp[key] = candidate
                if sub == 0:
                    break
                sub = (sub - 1) & available
    result = dp.get((n, full))
    if result is None:
        raise RuntimeError('optimized DP found no partition')
    return result, {'designated': list(designated), 'states': len(dp), 'cost_entries': len(pair_costs)}


def make_physical_fixture(physical):
    rng = random.Random(20261005)
    size, hold = 83, 0
    cycle_lengths = [2, 3, 5, 7, 11, 13, 17, 24]
    order = list(range(1, size))
    rng.shuffle(order)
    base = list(range(size))
    cycles, cursor = [], 0
    for length in cycle_lengths:
        cycle = order[cursor:cursor + length]
        cursor += length
        cycles.append(cycle)
        for a, b in zip(cycle, cycle[1:] + cycle[:1]):
            base[a] = b
    initial = list(range(size))
    rng.shuffle(initial)
    codes = [cycle[0] for cycle in cycles]
    codes.extend(rng.sample([x for x in order if x not in codes], 27 - len(codes)))
    lengths = [114] * 8 + [115]
    ciphertexts = {}
    known_plain = {}
    for i, length in enumerate(lengths):
        name = f'synthetic_message_{i}'
        plain = [rng.choice(codes) for _ in range(length)]
        ciphertexts[name] = physical.encrypt(plain, base, hold, initial)
        known_plain[name] = [initial[q] for q in plain]
    gauged_base, gauged_hold = physical.gauge(base, hold, initial)
    address, true_cycles = physical.addresses(gauged_base, gauged_hold)
    times = {}
    event_checks = 0
    for name, cipher in ciphertexts.items():
        for t, label in enumerate(physical.frame(cipher, gauged_hold, size)):
            if label == gauged_hold:
                raise AssertionError(('forbidden hold selection', name, t))
            times.setdefault(label, set()).add(t)
            decoded = known_plain[name][t]
            cycle = next(c for c in true_cycles if decoded in c)
            if address[decoded] != (address[label] + t) % len(cycle):
                raise AssertionError(('physical recurrence mismatch', name, t))
            event_checks += 1
    if set(times) != set(range(size)) - {gauged_hold}:
        raise AssertionError('synthetic physical fixture did not observe all 82 labels')
    return times, {'hold': gauged_hold, 'event_checks': event_checks,
                   'support': 27, 'cycle_lengths': sorted(cycle_lengths),
                   'body_lengths': lengths}


def main():
    if sys.flags.optimize:
        raise RuntimeError('optimized Python forbidden')
    started = time.perf_counter()
    menu = json.loads(STARTED_PATH.read_text(encoding='utf-8-sig'))
    actual_hashes = {
        'optimized_source_sha256': sha(__file__),
        'reference_bound_source_sha256': sha(REFERENCE_PATH),
        'physical_generator_source_sha256': sha(PHYSICAL_PATH),
    }
    for key, actual in actual_hashes.items():
        if menu[key] != actual:
            raise RuntimeError((key, 'frozen source hash mismatch'))
    reference = load_module('reference_pairwise_bound', REFERENCE_PATH)
    physical = load_module('physical_model_helpers', PHYSICAL_PATH)

    rng = random.Random(menu['seed'])
    abstract_results = []
    abstract_started = time.perf_counter()
    for _ in range(menu['abstract_cases']):
        n = rng.randrange(2, 7)
        labels = list(range(n))
        times = {}
        for x in labels:
            times[x] = {t for t in range(10) if rng.randrange(2)}
            if not times[x]:
                times[x] = {rng.randrange(10)}
        expected, expected_meta = reference.pairwise_distinct_bound(labels, times)
        actual, actual_meta = optimized_bound(labels, times)
        if (actual, actual_meta) != (expected, expected_meta):
            raise AssertionError(('abstract mismatch', labels, expected, actual,
                                  expected_meta, actual_meta))
        abstract_results.append({'n': n, 'bound': actual})
    abstract_seconds = time.perf_counter() - abstract_started

    physical_times, physical_meta = make_physical_fixture(physical)
    labels = sorted(physical_times)
    reference_started = time.perf_counter()
    reference_bound, reference_meta = reference.pairwise_distinct_bound(labels, physical_times)
    reference_seconds = time.perf_counter() - reference_started
    optimized_started = time.perf_counter()
    optimized, optimized_meta = optimized_bound(labels, physical_times)
    optimized_seconds = time.perf_counter() - optimized_started
    expected_designated = [42, 49, 14, 64, 77, 74, 82, 59]
    if reference_bound != 15 or optimized != reference_bound:
        raise AssertionError(('physical bound mismatch', reference_bound, optimized))
    if reference_meta != optimized_meta or optimized_meta['designated'] != expected_designated:
        raise AssertionError(('physical metadata mismatch', reference_meta, optimized_meta))

    elapsed = time.perf_counter() - started
    if elapsed > menu['time_cap_seconds']:
        raise RuntimeError(('time cap exceeded', elapsed))
    result = {
        'status': 'PASS', 'seed': menu['seed'], 'abstract_cases': len(abstract_results),
        'abstract_bit_exact_matches': len(abstract_results),
        'abstract_elapsed_seconds': round(abstract_seconds, 6),
        'physical_synthetic_fixture': {**physical_meta,
            'reference_bound': reference_bound, 'optimized_bound': optimized,
            'designated_labels': optimized_meta['designated'],
            'metadata_bit_exact_match': reference_meta == optimized_meta,
            'reference_seconds': round(reference_seconds, 6),
            'optimized_seconds': round(optimized_seconds, 6),
            'states': optimized_meta['states'], 'cost_entries': optimized_meta['cost_entries']},
        'total_elapsed_seconds': round(elapsed, 6),
        'scope': 'synthetic only; regenerated frozen physical control; no actual, private, corpus, or numeric archive input read',
    }
    (HERE / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
