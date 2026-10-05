"""All-occupant second-moment lower bound for fixed-hold cycle assignments."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path
import random
import time


def rotate(mask, shift, length):
    return ((mask << shift) | (mask >> (length - shift))) & ((1 << length) - 1)


def ceiling_moment(incidence, pair_upper):
    if not incidence:
        return 0
    denominator = incidence + 2 * pair_upper
    return (incidence * incidence + denominator - 1) // denominator


def prefix(values, reverse=False):
    result = [0]
    for value in sorted(values, reverse=reverse):
        result.append(result[-1] + value)
    return result


def cycle_tables(times, designated_count=8):
    labels = sorted(times)
    n = len(labels)
    designated = sorted(labels, key=lambda x: (-len(times[x]), x))[:min(n, designated_count)]
    rest = [x for x in labels if x not in designated]
    order = designated + rest
    k, r = len(designated), len(rest)
    full = (1 << k) - 1
    old = [[None] * (full + 1) for _ in range(n + 1)]
    new = [[None] * (full + 1) for _ in range(n + 1)]
    for length in range(1, n + 1):
        masks = [sum(1 << t for t in {t % length for t in times[x]}) for x in order]
        sizes = [mask.bit_count() for mask in masks]
        rotations = [[rotate(mask, d, length) for d in range(1, length)] for mask in masks]
        overlap = [[0] * n for _ in range(n)]
        if length > 1:
            for i in range(n):
                for j in range(i + 1, n):
                    overlap[i][j] = overlap[j][i] = max((masks[i] & m).bit_count() for m in rotations[j])
        quantiles = sorted(sizes[k:])
        small_sums = prefix(quantiles)
        rest_pair_sums = prefix([overlap[i][j] for i in range(k, n) for j in range(i + 1, n)], reverse=True)
        incidence = [0] * (full + 1)
        pair_sum = [0] * (full + 1)
        largest = [0] * (full + 1)
        cross = [[0] * r for _ in range(full + 1)]
        for subset in range(full + 1):
            if subset:
                bit = subset & -subset
                i, previous = bit.bit_length() - 1, subset ^ bit
                incidence[subset] = incidence[previous] + sizes[i]
                largest[subset] = max(largest[previous], sizes[i])
                pair_sum[subset] = pair_sum[previous] + sum(overlap[i][j] for j in range(k) if previous >> j & 1)
                cross[subset] = [cross[previous][j] + overlap[i][k + j] for j in range(r)]
            h = subset.bit_count()
            m = length - h
            if m < 0 or m > r:
                continue
            baseline = max(largest[subset], ceiling_moment(incidence[subset], pair_sum[subset]),
                           quantiles[m - 1] if m else 0)
            cross_max = sum(sorted(cross[subset], reverse=True)[:m])
            pair_upper = pair_sum[subset] + cross_max + rest_pair_sums[m * (m - 1) // 2]
            incidence_min = incidence[subset] + small_sums[m]
            enhanced = max(baseline, ceiling_moment(incidence_min, pair_upper))
            if not (0 <= baseline <= enhanced <= length):
                raise ValueError(('Invalid cycle floor', length, subset, baseline, enhanced))
            old[length][subset], new[length][subset] = baseline, enhanced
    return old, new, {'designated': designated, 'rest': rest, 'labels': order}


def partition_bound(table, designated_count):
    n = len(table) - 1
    full = (1 << designated_count) - 1
    infinity = n + 1
    dp = [[infinity] * (full + 1) for _ in range(n + 1)]
    prev = {}
    dp[0][0] = 0
    for covered in range(n):
        for assigned, value in enumerate(dp[covered]):
            if value == infinity:
                continue
            available = full ^ assigned
            subset = available
            while True:
                target_mask = assigned | subset
                for length in range(max(1, subset.bit_count()), n - covered + 1):
                    addition = table[length][subset]
                    if addition is None:
                        continue
                    candidate = value + addition
                    if candidate < dp[covered + length][target_mask]:
                        dp[covered + length][target_mask] = candidate
                        prev[covered + length, target_mask] = (covered, assigned, length, subset, addition)
                if not subset:
                    break
                subset = (subset - 1) & available
    result = dp[n][full]
    if result == infinity:
        raise ValueError('No relaxed partition')
    path, key = [], (n, full)
    while key != (0, 0):
        covered, assigned, length, subset, cost = prev[key]
        path.append([length, subset, cost])
        key = covered, assigned
    return result, list(reversed(path))


def evaluate(times, designated_count=8):
    old, new, meta = cycle_tables(times, designated_count)
    baseline, baseline_path = partition_bound(old, len(meta['designated']))
    enhanced, enhanced_path = partition_bound(new, len(meta['designated']))
    if enhanced < baseline:
        raise ValueError('Enhanced bound fell below baseline')
    return {'baseline': baseline, 'enhanced': enhanced, **meta,
            'baseline_path': baseline_path, 'enhanced_path': enhanced_path,
            'baseline_cycle_table': old, 'enhanced_cycle_table': new}


def exact_oracle(times):
    labels = sorted(times)
    n = len(labels)
    costs = {}
    for subset in range(1, 1 << n):
        selected = [labels[i] for i in range(n) if subset >> i & 1]
        length = len(selected)
        best = length
        for tail in itertools.permutations(range(1, length)):
            addresses = (0, *tail)
            used = {(t - a) % length for x, a in zip(selected, addresses) for t in times[x]}
            best = min(best, len(used))
        costs[subset] = best
    dp = [0] + [n + 1] * ((1 << n) - 1)
    for subset in range(1, 1 << n):
        first = subset & -subset
        block = subset
        while block:
            if block & first:
                dp[subset] = min(dp[subset], costs[block] + dp[subset ^ block])
            block = (block - 1) & subset
    return dp[-1]


def controls():
    rng = random.Random(2026100510)
    cases = []
    for case in range(36):
        n = 2 + case % 6
        times = {x: {t for t in range(10) if rng.randrange(3) == 0} for x in range(n)}
        # Designate two labels so the tiny cases actually test nondesignated occupants.
        result = evaluate(times, 2)
        exact = exact_oracle(times)
        if not result['baseline'] <= result['enhanced'] <= exact:
            raise ValueError(('Tiny oracle disagreement', case, result, exact))
        cases.append({'case': case, 'times': {str(x): sorted(ts) for x, ts in times.items()},
                      'baseline': result['baseline'], 'enhanced': result['enhanced'], 'exact': exact})
    negative = evaluate({x: {0} for x in range(12)})
    positive = evaluate({x: {x} for x in range(12)})
    if not (negative['baseline'] == 8 and negative['enhanced'] == 12 and positive['enhanced'] == 1):
        raise ValueError('Singleton controls failed')
    return {'status': 'PASS', 'scope': 'Synthetic only; no actual input', 'tiny_cases': cases,
            'singleton_negative': negative, 'singleton_positive': positive}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['controls'])
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    source_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    started = {'started_utc': datetime.now(timezone.utc).isoformat(), 'source_sha256': source_sha,
               'menu': '36 seeded cases n=2..7, two designated, time subsets0..9, including empty sets; twelve-label singleton negative/positive with eight designated',
               'seed': 2026100510, 'actual_input_access': False, 'timeout_seconds': 60}
    (args.output / 'STARTED.json').write_text(json.dumps(started, indent=2) + '\n', encoding='utf-8')
    t0 = time.monotonic()
    result = controls()
    elapsed = time.monotonic() - t0
    if elapsed > 60:
        raise TimeoutError('Synthetic control budget exceeded')
    result.update(source_sha256=source_sha, elapsed_seconds=elapsed)
    raw = (json.dumps(result, indent=2) + '\n').encode('utf-8')
    (args.output / 'result.json').write_bytes(raw)
    (args.output / 'COMPLETION.json').write_text(json.dumps({'status': 'PASS', 'source_sha256': source_sha,
        'result_sha256': hashlib.sha256(raw).hexdigest(), 'actual_input_access': False}, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': 'PASS', 'source_sha256': source_sha, 'tiny_cases': len(result['tiny_cases']),
                      'negative': [result['singleton_negative']['baseline'], result['singleton_negative']['enhanced']],
                      'positive': result['singleton_positive']['enhanced'], 'elapsed_seconds': elapsed}))


if __name__ == '__main__':
    main()
