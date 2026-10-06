"""Exact-rational filler-priced tangent lower bound for fixed-hold cycles."""
from __future__ import annotations
from fractions import Fraction


def _ceil(q):
    return -((-q.numerator) // q.denominator)


def _moment_tangent_coeffs(x0, pair_upper):
    # Return integer numerator coefficients A,B,D2 for alpha=A/D2, beta=B/D2.
    # When x0=M=0, f is linear and the tangent is exactly I.
    if x0 == 0 and pair_upper == 0:
        return 1, 0, 1
    d = x0 + 2 * pair_upper
    return x0 * (x0 + 4 * pair_upper), -2 * pair_upper * x0 * x0, d * d


def prepare(times, designated_count, group_module):
    """Precompute price-independent group data once for any price grid."""
    individual, groups, meta = group_module.tables(times, designated_count)
    heavy, light = meta['designated'], meta['rest']
    labels = heavy + light
    n, k, u = len(labels), len(heavy), len(light)
    records = [None] * (n + 1)
    for length in range(1, n + 1):
        full = (1 << length) - 1
        bits = [sum(1 << r for r in {t % length for t in times[x]}) for x in labels]
        sizes = [value.bit_count() for value in bits]
        overlap = [[0] * n for _ in range(n)]
        if length > 1:
            rotations = [[((bits[j] << d) | (bits[j] >> (length - d))) & full
                          for d in range(1, length)] for j in range(n)]
            for i in range(n):
                for j in range(i + 1, n):
                    overlap[i][j] = overlap[j][i] = max((bits[i] & rot).bit_count()
                                                         for rot in rotations[j])
        pair_light = sorted((overlap[i][j] for i in range(k, n) for j in range(i + 1, n)), reverse=True)
        prefix_pair = [0]
        for value in pair_light:
            prefix_pair.append(prefix_pair[-1] + value)
        per_length = []
        for mask in range(1 << k):
            hidx = [i for i in range(k) if mask >> i & 1]
            ih = sum(sizes[i] for i in hidx)
            hh = sum(overlap[i][j] for a, i in enumerate(hidx) for j in hidx[a + 1:])
            cross = [sum(overlap[i][k + j] for i in hidx) for j in range(u)]
            cross_sorted = sorted(cross, reverse=True)
            cross_prefix = [0]
            for value in cross_sorted:
                cross_prefix.append(cross_prefix[-1] + value)
            for copies in range(1, n // length + 1):
                m = copies * length - len(hidx)
                old_floor = groups[length][copies][mask]
                if not 0 <= m <= u or old_floor is None:
                    continue
                full, tail = divmod(m, length)
                pairs_k = full * length * (length - 1) // 2 + tail * (tail - 1) // 2
                pair_upper = hh + cross_prefix[m] + prefix_pair[pairs_k]
                light_sizes = sorted(sizes[k:])
                i_min = ih + sum(light_sizes[:m])
                i_max = ih + sum(light_sizes[u - m:]) if m else ih
                per_length.append((copies, mask, m, old_floor, ih, pair_upper, i_min, i_max))
        records[length] = per_length
    light_sizes_aligned = [None] + [[sum(1 << r for r in {t % length for t in times[x]}).bit_count()
                                     for x in light] for length in range(1, n + 1)]
    return {'n': n, 'k': k, 'u': u, 'heavy': heavy, 'light': light,
            'individual': individual, 'groups': groups, 'records': records,
            'light_sizes_aligned_by_length': light_sizes_aligned,
            'light_sizes_by_length': [None] + [
                sorted(len({t % length for t in times[x]}) for x in light)
                for length in range(1, n + 1)]}


def evaluate_prepared(prep, prices, scale=None):
    """Return integer support lower bound and exact rational pre-ceiling value."""
    n, k, u = prep['n'], prep['k'], prep['u']
    if len(prices) != u:
        raise ValueError('One price is required for each nondesignated label')
    prices = [Fraction(x) for x in prices]
    price_halves = []
    for value in prices:
        half = value * 2
        if half.denominator != 1:
            raise ValueError('Prices must be half-integers')
        price_halves.append(half.numerator)
    descending = sorted(prices, reverse=True)
    price_prefix = [Fraction(0)]
    for value in descending:
        price_prefix.append(price_prefix[-1] + value)
    light_order = {x: i for i, x in enumerate(prep['light'])}
    # Cache sorted affine filler costs by (length, tangent slope). The cache
    # gives every m-prefix needed across all groups with that exact slope.
    affine_prefix = {}
    uniform_price = all(value == prices[0] for value in prices) if prices else True
    size_prefixes = {}
    if uniform_price:
        for length in range(1, n + 1):
            prefix = [0]
            for value in prep['light_sizes_by_length'][length]:
                prefix.append(prefix[-1] + value)
            size_prefixes[length] = prefix
    transitions = [None] * (n + 1)
    for length in range(1, n + 1):
        groups_l = [None] + [[None] * (1 << k) for _ in range(n // length)]
        for copies, mask, m, old_floor, ih, M, i_min, i_max in prep['records'][length]:
            vals = []
            for x0 in {i_min, i_max}:
                A, B, D2 = _moment_tangent_coeffs(x0, M)
                if uniform_price:
                    tangent_sum = Fraction(A * size_prefixes[length][m], D2) - m * prices[0]
                    vals.append(Fraction(A * ih + B, D2) + tangent_sum)
                    continue
                key = (length, A, D2)
                prefix = affine_prefix.get(key)
                if prefix is None:
                    sizes = prep['light_sizes_aligned_by_length'][length]
                    affine = sorted(2 * A * sizes[j] - price_halves[j] * D2 for j in range(u))
                    prefix = [0]
                    for value in affine:
                        prefix.append(prefix[-1] + value)
                    affine_prefix[key] = prefix
                vals.append(Fraction(2 * A * ih + 2 * B + prefix[m], 2 * D2))
            adjusted_old = Fraction(old_floor) - price_prefix[m]
            groups_l[copies][mask] = max(adjusted_old, *vals)
        transitions[length] = groups_l
    if scale is not None:
        if any((price * scale).denominator != 1 for price in prices):
            raise ValueError('Price scale does not exactly represent all prices')
        for length in range(1, n + 1):
            for copies in range(1, n // length + 1):
                row = transitions[length][copies]
                if row is None:
                    continue
                for mask, value in enumerate(row):
                    if value is not None:
                        scaled = value * scale
                        row[mask] = scaled.numerator // scaled.denominator
    width, full = 1 << k, (1 << k) - 1
    dp = [None] * ((n + 1) * width)
    dp[0] = Fraction(0) if scale is None else 0
    for length in range(1, n + 1):
        following = dp.copy()
        for covered in range(n):
            max_copies = (n - covered) // length
            if max_copies == 0:
                continue
            offset = covered * width
            for used in range(width):
                value = dp[offset + used]
                if value is None:
                    continue
                available = full ^ used
                sub = available
                while True:
                    for copies in range(1, max_copies + 1):
                        row = transitions[length][copies]
                        if row is None:
                            continue
                        add = row[sub]
                        if add is None:
                            continue
                        target = (covered + length * copies) * width + (used | sub)
                        total = value + add
                        if following[target] is None or total < following[target]:
                            following[target] = total
                    if sub == 0:
                        break
                    sub = (sub - 1) & available
        dp = following
    subtotal = dp[n * width + full]
    if subtotal is None:
        raise ValueError('No relaxed partition')
    if scale is None:
        raw = subtotal + sum(prices, Fraction(0))
        return _ceil(raw), raw
    scaled_prices = sum(prices, Fraction(0)) * scale
    raw_scaled = subtotal + scaled_prices.numerator
    raw = Fraction(raw_scaled, scale)
    return _ceil(raw), raw


def evaluate(times, designated_count, prices, group_module, scale=None):
    prep = prepare(times, designated_count, group_module)
    return evaluate_prepared(prep, prices, scale)
