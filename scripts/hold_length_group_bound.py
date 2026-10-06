"""Fixed-hold support bounds with one transition for all cycles of each length."""
from __future__ import annotations
import argparse
from array import array
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
OLD_PATH = ROOT / 'scripts/hold_occupant_bound.py'
OLD_SHA = 'beb119a63e88dc66e9840f1e0de443a3a3295cb0997bb04b92c8a3c7dda817d0'
SEED = 2026100530


def load_old():
    if hashlib.sha256(OLD_PATH.read_bytes()).hexdigest() != OLD_SHA:
        raise ValueError('Reviewed per-cycle dependency changed')
    spec = importlib.util.spec_from_file_location('occupant', OLD_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def prefix(values, descending=False):
    out = [0]
    for value in sorted(values, reverse=descending):
        out.append(out[-1] + value)
    return out


def moment(incidence, pair_upper):
    denominator = incidence + 2 * pair_upper
    return (incidence * incidence + denominator - 1) // denominator if incidence else 0


def tables(times, designated_count=8):
    labels = sorted(times)
    n = len(labels)
    heavy = sorted(labels, key=lambda x: (-len(times[x]), x))[:min(designated_count, n)]
    light = [x for x in labels if x not in heavy]
    order = heavy + light
    k, u, width = len(heavy), len(light), 1 << len(heavy)
    inf = n + 1
    individual = [[None] * width for _ in range(n + 1)]
    groups = [None] * (n + 1)
    for length in range(1, n + 1):
        bits = [sum(1 << r for r in {t % length for t in times[x]}) for x in order]
        sizes = [mask.bit_count() for mask in bits]
        rotations = [[((mask << d) | (mask >> (length - d))) & ((1 << length) - 1)
                      for d in range(1, length)] for mask in bits]
        overlap = [[0] * n for _ in range(n)]
        if length > 1:
            for i in range(n):
                for j in range(i + 1, n):
                    overlap[i][j] = overlap[j][i] = max((bits[i] & v).bit_count() for v in rotations[j])
        light_sizes = sorted(sizes[k:])
        small = prefix(light_sizes)
        pair_top = prefix([overlap[i][j] for i in range(k, n) for j in range(i + 1, n)], True)
        incidence, pairs, largest = [0] * width, [0] * width, [0] * width
        cross = [[0] * u for _ in range(width)]
        cross_top = []
        for mask in range(width):
            if mask:
                bit = mask & -mask
                i, prev = bit.bit_length() - 1, mask ^ bit
                incidence[mask] = incidence[prev] + sizes[i]
                pairs[mask] = pairs[prev] + sum(overlap[i][j] for j in range(k) if prev >> j & 1)
                largest[mask] = max(largest[prev], sizes[i])
                cross[mask] = [cross[prev][j] + overlap[i][k + j] for j in range(u)]
            cross_top.append(prefix(cross[mask], True))
            m = length - mask.bit_count()
            if 0 <= m <= u:
                old = max(largest[mask], moment(incidence[mask], pairs[mask]), light_sizes[m - 1] if m else 0)
                floor = max(old, moment(incidence[mask] + small[m],
                                        pairs[mask] + cross_top[mask][m] + pair_top[m * (m - 1) // 2]))
                if not 0 <= floor <= length:
                    raise ValueError('Invalid single-cycle floor')
                individual[length][mask] = floor
        # Iterative subset convolution: baseline for precisely r cycles of this length.
        previous = [inf] * width
        previous[0] = 0
        length_groups = [None]
        for copies in range(1, n // length + 1):
            baseline = [inf] * width
            current = [None] * width
            for mask in range(width):
                m = copies * length - mask.bit_count()
                # This final group must use distinct fillers; intermediate baselines are relaxed.
                sub = mask
                best = inf
                while True:
                    cost = individual[length][sub]
                    if cost is not None:
                        best = min(best, previous[mask ^ sub] + cost)
                    if sub == 0:
                        break
                    sub = (sub - 1) & mask
                baseline[mask] = best
                if not 0 <= m <= u or best == inf:
                    continue
                full_cycles, tail = divmod(m, length)
                max_filler_pairs = full_cycles * length * (length - 1) // 2 + tail * (tail - 1) // 2
                pair_upper = pairs[mask] + cross_top[mask][m] + pair_top[max_filler_pairs]
                floor = max(best, moment(incidence[mask] + small[m], pair_upper))
                if not 0 <= floor <= copies * length:
                    raise ValueError('Invalid group floor')
                current[mask] = floor
            length_groups.append(current)
            previous = baseline
        groups[length] = length_groups
    return individual, groups, {'designated': heavy, 'rest': light, 'labels': order}


def length_partition(groups, k):
    n = len(groups) - 1
    width, full, inf = 1 << k, (1 << k) - 1, n + 1
    dp = [inf] * ((n + 1) * width)
    dp[0] = 0
    traces = [None]
    for length in range(1, n + 1):
        # Snapshot is essential: transitions cannot chain through this same length.
        following = dp.copy()
        choices = array('H', [0]) * len(dp)
        for covered in range(n):
            max_copies = (n - covered) // length
            if not max_copies:
                continue
            offset = covered * width
            for used in range(width):
                value = dp[offset + used]
                if value == inf:
                    continue
                available = full ^ used
                sub = available
                while True:
                    target_mask = used | sub
                    for copies in range(1, max_copies + 1):
                        addition = groups[length][copies][sub]
                        if addition is None:
                            continue
                        target = (covered + length * copies) * width + target_mask
                        total = value + addition
                        if total < following[target]:
                            following[target] = total
                            choices[target] = copies * width + sub
                    if not sub:
                        break
                    sub = (sub - 1) & available
        traces.append(choices)
        dp = following
    value = dp[n * width + full]
    if value == inf:
        raise ValueError('No complete relaxed cycle partition')
    covered, mask, path = n, full, []
    for length in range(n, 0, -1):
        code = traces[length][covered * width + mask]
        if code:
            copies, sub = divmod(code, width)
            path.append([length, copies, sub, groups[length][copies][sub]])
            covered -= length * copies
            mask ^= sub
    if covered or mask or sum(row[3] for row in path) != value:
        raise ValueError('Partition trace does not reconstruct the bound')
    return value, list(reversed(path))


def evaluate(times, designated_count=8, include_tables=True):
    old = load_old()
    individual, groups, meta = tables(times, designated_count)
    baseline, baseline_path = old.partition_bound(individual, len(meta['designated']))
    enhanced, path = length_partition(groups, len(meta['designated']))
    if enhanced < baseline:
        raise ValueError('Grouped bound below single-cycle relaxation')
    result = {'individual_bound': baseline, 'grouped_bound': enhanced,
              'individual_path': baseline_path, 'group_path': path, **meta}
    if include_tables:
        result.update(individual_tables=individual, group_tables=groups)
    return result


def controls():
    old = load_old()
    rng = random.Random(SEED)
    cases = []
    for index in range(36):
        n = 2 + index % 6
        times = {x: {t for t in range(10) if rng.randrange(3) == 0} for x in range(n)}
        result = evaluate(times, 2)
        reference = old.evaluate(times, 2)
        exact = old.exact_oracle(times)
        if result['individual_tables'] != reference['enhanced_cycle_table']:
            raise ValueError('Single-cycle tables changed')
        if not reference['enhanced'] == result['individual_bound'] <= result['grouped_bound'] <= exact:
            raise ValueError('Tiny oracle disagreement')
        cases.append({'case': index, 'times': {str(x): sorted(ts) for x, ts in times.items()},
                      'individual': result['individual_bound'], 'grouped': result['grouped_bound'], 'exact': exact})
    # Independently found finite-search witness supplied before this source was frozen.
    witness = {0: set(), 1: {1}, 2: {0}, 3: {0, 2}}
    strict = evaluate(witness, 2)
    exact = old.exact_oracle(witness)
    if not (strict['individual_bound'] == 1 and strict['grouped_bound'] == exact == 2):
        raise ValueError('Strict global improvement witness failed')
    return {'status': 'PASS_SYNTHETIC_ONLY', 'seed': SEED, 'cases': cases,
            'strict_global_witness': {'times': {str(x): sorted(ts) for x, ts in witness.items()},
                                      'individual': 1, 'grouped': 2, 'exact': 2}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['controls'])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    source_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    started = {'started_utc': datetime.now(timezone.utc).isoformat(), 'source_sha256': source_hash,
               'dependency_sha256': OLD_SHA, 'actual_input_access': False, 'seed': SEED,
               'menu': '36 n2..7 cases with2designated, time subsets0..9 includingempty; fixed strict witness [empty,{1},{0},{0,2}] from independent finite search; same per-cycle tables and exact oracle.',
               'timeout_seconds': 60}
    (args.output / 'STARTED.json').write_text(json.dumps(started, indent=2) + '\n', encoding='utf-8')
    begun = time.monotonic()
    result = controls()
    result['elapsed_seconds'] = time.monotonic() - begun
    if result['elapsed_seconds'] > 60:
        raise TimeoutError('Synthetic control cap exceeded')
    raw = (json.dumps(result, indent=2) + '\n').encode()
    (args.output / 'result.json').write_bytes(raw)
    (args.output / 'COMPLETION.json').write_text(json.dumps({'status': result['status'], 'source_sha256': source_hash,
        'result_sha256': hashlib.sha256(raw).hexdigest(), 'elapsed_seconds': result['elapsed_seconds']}, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': result['status'], 'cases': len(result['cases']), 'strict': [1, 2, 2], 'elapsed_seconds': result['elapsed_seconds']}))


if __name__ == '__main__':
    main()
