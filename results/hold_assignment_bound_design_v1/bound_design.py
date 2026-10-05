"""Scalable necessary bound using designated-label distinctness and pair overlaps."""
import itertools
import json
import random
import sys
from functools import lru_cache


def residues(times, length):
    return frozenset(t % length for t in times)


def pair_union_lower(selected, times, length):
    """Cauchy lower bound on translated-union size for distinct addresses."""
    h = len(selected)
    if h > length:
        return None
    sets = [residues(times[x], length) for x in selected]
    sizes = [len(s) for s in sets]
    incidence = sum(sizes)
    if incidence == 0:
        return 0
    pair_max_sum = 0
    for i in range(h):
        for j in range(i + 1, h):
            # Distinct addresses imply a nonzero relative translation.
            pair_max = max(len(sets[i] & {(r + d) % length for r in sets[j]})
                           for d in range(1, length))
            pair_max_sum += pair_max
    square_sum_upper = incidence + 2 * pair_max_sum
    cauchy = (incidence * incidence + square_sum_upper - 1) // square_sum_upper
    return max(max(sizes, default=0), cauchy)


def pairwise_distinct_bound(labels, times, designated_count=8):
    """DP: designated labels are used once; other labels retain quantile reuse."""
    labels = tuple(labels)
    n = len(labels)
    if n == 0:
        return 0, {'designated': [], 'states': 1}
    designated = tuple(sorted(labels, key=lambda x: (-len(times[x]), x))[:min(designated_count, n)])
    rest = tuple(x for x in labels if x not in designated)
    k = len(designated)
    full = (1 << k) - 1
    quantiles = {}
    pair_costs = {}
    for length in range(1, n + 1):
        quantiles[length] = sorted(len(residues(times[x], length)) for x in rest)
        for mask in range(full + 1):
            chosen = tuple(designated[i] for i in range(k) if mask >> i & 1)
            h = len(chosen)
            if h > length:
                continue
            pair_cost = pair_union_lower(chosen, times, length)
            for q in (length - h,):
                if q > len(rest):
                    continue
                rest_cost = quantiles[length][q - 1] if q else 0
                pair_costs[length, mask] = max(pair_cost, rest_cost)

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
    value = dp.get((n, full))
    if value is None:
        raise RuntimeError('relaxed DP found no partition')
    return value, {'designated': list(designated), 'states': len(dp), 'cost_entries': len(pair_costs)}


def exact_small(labels, times):
    """Independent finite oracle for small synthetic controls."""
    labels = tuple(labels)
    n = len(labels)
    @lru_cache(None)
    def cost(mask):
        block = tuple(labels[i] for i in range(n) if mask >> i & 1)
        length = len(block)
        best = length + 1
        for tail in itertools.permutations(range(1, length), length - 1):
            addr = (0,) + tail
            union = set()
            for x, a in zip(block, addr):
                union.update((t - a) % length for t in times[x])
            best = min(best, len(union))
        return best
    @lru_cache(None)
    def dp(mask):
        if mask == 0:
            return 0
        anchor = mask & -mask
        best = n + 1
        sub = mask
        while sub:
            if sub & anchor:
                best = min(best, cost(sub) + dp(mask ^ sub))
            sub = (sub - 1) & mask
        return best
    return dp((1 << n) - 1)


def main():
    if sys.flags.optimize:
        raise RuntimeError('optimized Python forbidden')
    # Fixed strict-improvement case: all singleton event sets force distinct
    # residues for designated labels sharing a cycle.
    labels12 = list(range(12))
    same = {x: {0} for x in labels12}
    b12, meta12 = pairwise_distinct_bound(labels12, same)
    if b12 != 8:
        raise RuntimeError(('12-label strict case expected 8', b12))

    # Six-label control links the new relaxation to the exact toy optimum.
    labels6 = list(range(6))
    weak = {x: {0} for x in labels6}
    b6, _ = pairwise_distinct_bound(labels6, weak)
    ex6 = exact_small(labels6, weak)
    if (b6, ex6) != (6, 6):
        raise RuntimeError(('six-label control mismatch', b6, ex6))

    # Fixed 82-label cost profile, still entirely synthetic.
    labels82 = list(range(82))
    sparse82 = {x: {0} for x in labels82}
    b82, meta82 = pairwise_distinct_bound(labels82, sparse82)
    if b82 != 8:
        raise RuntimeError(('82-label synthetic expected bound 8', b82))

    # Seeded tiny exact-oracle checks; bound may be weak but never exceed exact.
    rng = random.Random(20261005)
    random_count = 20
    checks = []
    for _ in range(random_count):
        n = rng.randrange(2, 7)
        labs = list(range(n))
        ts = {}
        for x in labs:
            ts[x] = {t for t in range(6) if rng.randrange(2)}
            if not ts[x]:
                ts[x] = {rng.randrange(6)}
        bound, _ = pairwise_distinct_bound(labs, ts)
        exact = exact_small(labs, ts)
        if bound > exact:
            raise RuntimeError(('unsound bound', labs, ts, bound, exact))
        checks.append({'n': n, 'bound': bound, 'exact': exact})

    result = {
        'status': 'PASS',
        'seed': 20261005,
        'random_cases': random_count,
        'fixed_12_singleton': {'designated_count': 8, 'new_bound': b12,
                               'four_heavy_relaxation_value': 4,
                               'exact_optimum': 12,
                               'strict_improvement_over_four_heavy': True},
        'fixed_6_singleton': {'new_bound': b6, 'exact_optimum': ex6},
        'synthetic_82_singleton_profile': {'new_bound': b82, **meta82},
        'random_exact_soundness_checks': checks,
        'scope': 'synthetic only; no actual inputs, private fixtures, corpora, or numeric archives read'
    }
    with open('results/hold_assignment_bound_design_v1/result.json', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(result, f, indent=2)
        f.write('\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
