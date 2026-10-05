"""Synthetic controls for grouping equal-length filler-only cycles."""
from __future__ import annotations
import itertools
import json
import math
import random
import time

SEED = 2026100522
CASES = 24


def residue_sets(times, length):
    return {x: {t % length for t in ts} for x, ts in times.items()}


def pair_max(a, b, length):
    if length <= 1:
        return 0
    return max(len(a & {(v + shift) % length for v in b})
               for shift in range(1, length))


def ceil_moment(incidence, pair_upper):
    if incidence == 0:
        return 0
    return (incidence * incidence + incidence + 2 * pair_upper - 1) // (incidence + 2 * pair_upper)


def group_floor(times, labels, length, copies):
    """Floor for copies equal-length cycles on distinct labels within this group."""
    m = copies * length
    if m > len(labels):
        return None
    sets = residue_sets(times, length)
    sizes = {x: len(sets[x]) for x in labels}
    incidence = sum(sorted(sizes.values())[:m])
    need_pairs = copies * (length * (length - 1) // 2)
    pairs = sorted((pair_max(sets[x], sets[y], length)
                    for i, x in enumerate(labels) for y in labels[i + 1:]), reverse=True)
    if need_pairs > len(pairs):
        return None
    upper = sum(pairs[:need_pairs])
    largest = max(sorted(sizes.values())[:m], default=0)
    return max(largest, ceil_moment(incidence, upper)), {
        'labels_used': m, 'incidence_min': incidence, 'pair_count': need_pairs,
        'pair_upper': upper,
    }


def cycle_floor(times, designated, fillers, length):
    h = len(designated)
    m = length - h
    if m < 0 or m > len(fillers):
        return None
    sets = residue_sets(times, length)
    size = {x: len(sets[x]) for x in times}
    small = sorted(size[x] for x in fillers)
    inc_h = sum(size[x] for x in designated)
    hh = sum(pair_max(sets[x], sets[y], length)
             for i, x in enumerate(designated) for y in designated[i + 1:])
    cross_values = sorted((sum(pair_max(sets[x], sets[y], length) for x in designated)
                           for y in fillers), reverse=True)
    filler_pairs = sorted((pair_max(sets[x], sets[y], length)
                           for i, x in enumerate(fillers) for y in fillers[i + 1:]), reverse=True)
    rest_pair_count = m * (m - 1) // 2
    baseline = max(max((size[x] for x in designated), default=0),
                   ceil_moment(inc_h, hh), small[m - 1] if m else 0)
    enhanced = max(baseline,
                   ceil_moment(inc_h + sum(small[:m]),
                               hh + sum(cross_values[:m]) + sum(filler_pairs[:rest_pair_count])))
    return enhanced


def grouped_partition_bound(times, designated_count=2, max_copies=None):
    labels = sorted(times)
    n = len(labels)
    designated = sorted(labels, key=lambda x: (-len(times[x]), x))[:min(n, designated_count)]
    fillers = [x for x in labels if x not in designated]
    k = len(designated)
    full = (1 << k) - 1
    inf = 10**9
    dp = [[inf] * (1 << k) for _ in range(n + 1)]
    dp[0][0] = 0
    for used in range(n):
        for mask in range(1 << k):
            value = dp[used][mask]
            if value == inf:
                continue
            available = full ^ mask
            sub = available
            while True:
                h = sub.bit_count()
                if h:
                    for length in range(max(1, h), n - used + 1):
                        floor = cycle_floor(times, [designated[i] for i in range(k) if sub >> i & 1], fillers, length)
                        if floor is not None:
                            dp[used + length][mask | sub] = min(dp[used + length][mask | sub], value + floor)
                else:
                    for length in range(1, n - used + 1):
                        floor1 = cycle_floor(times, [], fillers, length)
                        for copies in range(1, min((n - used) // length, len(fillers) // length) + 1):
                            if max_copies is not None and copies > max_copies:
                                break
                            grouped = group_floor(times, fillers, length, copies)
                            if grouped is None:
                                continue
                            group_cost, _ = grouped
                            # Both are lower bounds on the same group of cycles.
                            cost = max(group_cost, copies * floor1)
                            dp[used + copies * length][mask] = min(dp[used + copies * length][mask], value + cost)
                if sub == 0:
                    break
                sub = (sub - 1) & available
    return dp[n][full]


def exact_cycle_cost(times, selected):
    length = len(selected)
    best = length
    for tail in itertools.permutations(range(1, length)):
        addresses = (0, *tail)
        used = {(t - a) % length for x, a in zip(selected, addresses) for t in times[x]}
        best = min(best, len(used))
    return best


def exact_partition_oracle(times):
    labels = sorted(times)
    n = len(labels)
    costs = {}
    for subset in range(1, 1 << n):
        selected = [labels[i] for i in range(n) if subset >> i & 1]
        costs[subset] = exact_cycle_cost(times, selected)
    dp = [0] + [n + 1] * ((1 << n) - 1)
    for subset in range(1, 1 << n):
        bit = subset & -subset
        block = subset
        while block:
            if block & bit:
                dp[subset] = min(dp[subset], costs[block] + dp[subset ^ block])
            block = (block - 1) & subset
    return dp[-1]


def exact_group_oracle(times, labels, length, copies):
    m = length * copies
    best = math.inf
    for chosen in itertools.combinations(labels, m):
        def partition(rest, blocks):
            nonlocal best
            if not rest:
                cost = sum(exact_cycle_cost(times, block) for block in blocks)
                best = min(best, cost)
                return
            first = rest[0]
            for tail in itertools.combinations(rest[1:], length - 1):
                block = (first, *tail)
                next_rest = tuple(x for x in rest if x not in block)
                partition(next_rest, (*blocks, block))
        partition(tuple(chosen), ())
    return best


def controls():
    rng = random.Random(SEED)
    cases = []
    for case in range(CASES):
        n = 4 + case % 3
        times = {x: {t for t in range(8) if rng.randrange(3) == 0} for x in range(n)}
        if not any(times.values()):
            times[0].add(case % 8)
        baseline = grouped_partition_bound(times, 2, max_copies=1)
        pairs = grouped_partition_bound(times, 2, max_copies=2)
        all_groups = grouped_partition_bound(times, 2, max_copies=None)
        exact = exact_partition_oracle(times)
        if not (baseline <= pairs <= all_groups <= exact):
            raise AssertionError(('global bound mismatch', case, baseline, pairs, all_groups, exact))
        cases.append({'case': case, 'times': {str(x): sorted(ts) for x, ts in times.items()},
                      'baseline_r1': baseline, 'grouped_r2': pairs, 'all_group_counts': all_groups,
                      'exact': exact})

    # A fixed local example where distinct filler identities strengthen two
    # independent cycle floors: three full residue sets and three singletons.
    local = {0: {0, 1, 2}, 1: {0, 1, 2}, 2: {0, 1, 2},
             3: {0}, 4: {0}, 5: {0}}
    one = group_floor(local, list(local), 3, 1)[0]
    grouped, metadata = group_floor(local, list(local), 3, 2)
    exact_group = exact_group_oracle(local, list(local), 3, 2)
    if not (grouped > 2 * one and grouped <= exact_group):
        raise AssertionError(('local group strengthening failed', one, grouped, exact_group))
    return {'status': 'PASS_SYNTHETIC_ONLY', 'cases': cases,
            'local_example': {'times': {str(x): sorted(ts) for x, ts in local.items()},
                              'length': 3, 'copies': 2, 'single_floor': one,
                              'independent_sum': 2 * one, 'group_floor': grouped,
                              'exact_group_minimum': exact_group, **metadata}}


if __name__ == '__main__':
    start = time.monotonic()
    result = controls()
    result['elapsed_seconds'] = time.monotonic() - start
    print(json.dumps(result, sort_keys=True))
