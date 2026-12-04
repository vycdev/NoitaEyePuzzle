"""Exact eligible-start census and generation-cap bounds for the pinned sources."""

import argparse
import math
import time
from collections import Counter
from functools import lru_cache

from protocol import BULK, CALIBRATION, FRESH, KEYS, MOD, OUT, PAYLOAD, rng_for, utc, write
from cases import load_books
from verify import emit, no_double

ALL = (1 << len(KEYS)) - 1
FIELDS = (CALIBRATION, *FRESH)
RANK_BYTES = (len(KEYS) + 7) // 8


@lru_cache(maxsize=MOD * (MOD + 1))
def line_mask(slope, intercept):
    if slope is None:
        return ((1 << (MOD - 1)) - 1) << ((intercept - 1) * (MOD - 1)) if intercept else 0
    return sum(1 << ((a - 1) * (MOD - 1) + b - 1)
               for a in range(1, MOD) if (b := (a * slope + intercept) % MOD))


def zero_mask(u, v, w):
    """One bit for each nonzero pair with u*a + v*b + w = 0."""
    if v % MOD:
        inverse = pow(v, -1, MOD)
        return line_mask((-u * inverse) % MOD, (-w * inverse) % MOD)
    if u % MOD:
        return line_mask(None, (-w * pow(u, -1, MOD)) % MOD)
    return 0 if w % MOD else ALL


def stationary_bad(verse):
    return [zero_mask(b - c, c - d, a - b)
            for d, c, b, a in zip(verse, verse[1:], verse[2:], verse[3:])]


def startup_bad(verse):
    return [zero_mask(a, 0, b - a) | zero_mask(b - a, a, c - b)
            for a, b, c in zip(verse, verse[1:], verse[2:])]


def interval_or(values):
    levels = [values]
    for scale in (1, 2, 4, 8, 16, 32, 64):
        previous = levels[-1]
        levels.append([left | right for left, right in zip(previous, previous[scale:])])
    return levels


def allowed_start(levels, resets, start, length):
    count = length - 3
    level = count.bit_length() - 1
    span = 1 << level
    block = levels[level]
    return ALL ^ (resets[start] | block[start] | block[start + count - span])


def increment(planes, bits):
    i = 0
    while bits and i < len(planes):
        carry = bits & planes[i]
        planes[i] ^= bits
        bits = carry
        i += 1
    if bits:
        planes.append(bits)


def unpack(planes):
    counts = [0] * len(KEYS)
    for position, plane in enumerate(planes):
        weight = 1 << position
        for index, value in enumerate(plane.to_bytes(RANK_BYTES, "little")):
            while value:
                lowbit = value & -value
                counts[8 * index + lowbit.bit_length() - 1] += weight
                value ^= lowbit
    return counts


def main_census(runes, numbers, label):
    started = time.process_time()
    lengths = sorted(set(PAYLOAD))
    short_planes, long_planes, end_planes = ({length: [] for length in lengths} for _ in range(3))
    window_menu = [(rune, start, length) for rune in numbers for length in lengths
                   for start in range(len(runes[rune]) - length)]
    probes = rng_for("source-support", label, "audit").sample(window_menu, 64)
    del window_menu
    probes_by_rune = {n: [(start, length) for r, start, length in probes if r == n] for n in numbers}
    audited = 0
    for n in numbers:
        verse = runes[n]
        resets = startup_bad(verse)
        levels = interval_or(stationary_bad(verse))
        for length in lengths:
            end = len(verse) - length
            for start in range(end + 1):
                allowed = allowed_start(levels, resets, start, length)
                increment(short_planes[length], allowed)
                if start < end:
                    increment(long_planes[length], allowed & ~levels[0][start + length - 3])
                else:
                    increment(end_planes[length], allowed)
        for start, length in probes_by_rune[n]:
            good_short = allowed_start(levels, resets, start, length)
            good_long = good_short & ~levels[0][start + length - 3]
            snippet = verse[start:start + length + 1]
            observed = [emit(snippet, key) for key in KEYS]
            expected_short = sum(1 << k for k, body in enumerate(observed) if no_double(body[:-1]))
            expected_long = sum(1 << k for k, body in enumerate(observed) if no_double(body))
            expected_final = sum(1 << k for k, body in enumerate(observed) if body[-2] != body[-1])
            assert expected_short == good_short and expected_long == good_long
            assert ALL ^ expected_final == levels[0][start + length - 3]
            audited += len(KEYS)
    counts = {}
    for length in lengths:
        short = unpack(short_planes[length])
        common_short = [total - end for total, end in zip(short, unpack(end_planes[length]))]
        long = unpack(long_planes[length])
        assert all(0 <= lo <= co <= sh for lo, co, sh in zip(long, common_short, short))
        counts[length] = {"short": short, "common_short": common_short, "long": long}
    total_starts = {length: sum(len(runes[rune]) - length + 1 for rune in numbers) for length in lengths}
    return counts, total_starts, {"windows": probes, "window_key_checks": audited,
                                  "cpu_seconds": time.process_time() - started}


def chances(once):
    return -math.expm1(256 * math.log1p(-once)) if once < 1 else 1.0


def distribution(values):
    ordered = sorted(values)
    percentiles = (0, 0.01, 0.1, 0.5, 0.9, 0.99, 1)
    return {str(p): ordered[int(p * (len(ordered) - 1))] for p in percentiles}


def cap_bounds(runes, numbers, records, prefix_packets):
    """Conditional completion bounds over every possible overlap ledger."""
    old_lengths = PAYLOAD * prefix_packets
    lower, upper = [1.0] * len(KEYS), [1.0] * len(KEYS)
    smallest, total_blocked = [1.0] * len(KEYS), []
    for length in PAYLOAD:
        starts = sum(len(runes[n]) - length + 1 for n in numbers)
        blocked = sum(length + other - 1 for other in old_lengths)
        denominator = starts - blocked
        assert denominator > 0 and 2 * blocked < starts
        total_blocked.append((blocked, starts))
        for i, good in enumerate(records[length]["short"]):
            p_min = max(0, good - blocked) / denominator
            p_max = min(1.0, good / denominator)
            # The exact lower formula also multiplies each body by
            # (1 - 256 * (blocked / starts)**10000). It rounds to 1 here.
            lower[i] *= chances(p_min)
            upper[i] *= chances(p_max)
            smallest[i] = min(smallest[i], good / starts)
        old_lengths = (*old_lengths, length)
    weakest = sorted(range(len(KEYS)), key=lambda index: (upper[index], smallest[index], KEYS[index]))[:12]
    return {
        "previous_complete_packets": prefix_packets,
        "max_blocked_vs_starts_by_body": total_blocked,
        "approx_success_lower_quantiles": distribution(lower),
        "approx_success_upper_quantiles": distribution(upper),
        "uniform_key_mean_success_lower": math.fsum(lower) / len(KEYS),
        "uniform_key_mean_success_upper": math.fsum(upper) / len(KEYS),
        "weakest_upper_bound_keys": [[*KEYS[i], lower[i], upper[i], smallest[i]] for i in weakest],
    }


def summarize(runes, numbers, counts, starts, phase):
    categories = Counter()
    for index in range(len(KEYS)):
        short = [counts[length]["short"][index] for length in PAYLOAD]
        common = [counts[length]["common_short"][index] for length in PAYLOAD]
        long = [counts[length]["long"][index] for length in PAYLOAD]
        categories["short_zero_support_some_body"] += not all(short)
        categories["long_zero_support_some_body"] += not all(long)
        categories["short_gains_some_length_on_common_starts"] += any(a > b for a, b in zip(common, long))
        categories["short_has_small_nonzero_pool_some_body"] += any(
            0 < 256 * count < starts[length] for count, length in zip(short, PAYLOAD))
        categories["long_has_small_nonzero_pool_some_body"] += any(
            0 < 256 * count < starts[length] - len(numbers) for count, length in zip(long, PAYLOAD))
    support = {length: {
        "short_starts": starts[length], "common_starts": starts[length] - len(numbers),
        "short_counts": distribution(rows["short"]), "long_counts": distribution(rows["long"]),
        "extra_legal_key_starts_at_same_starts": sum(rows["common_short"]) - sum(rows["long"]),
    } for length, rows in counts.items()}
    bounds = [cap_bounds(runes, numbers, counts, prior) for prior in ((0, 5) if phase == 0 else (0,))]
    return {"counts_by_length": support, "key_categories": dict(categories), "cap_bounds": bounds}


def run():
    started = utc()
    books = load_books()
    results, details = {}, {}
    for language, runes in books.items():
        for index, band in enumerate(FIELDS):
            label = f"{language}-{band[0]}-{band[-1]}"
            counts, starts, audit = main_census(runes, band, label)
            details[label] = {"counts": counts, "starts": starts}
            results[label] = {**summarize(runes, band, counts, starts, index), "audit": audit}
            print(label, results[label]["key_categories"], flush=True)
    bulk_hash = write(BULK / "source_support_counts.json", details)
    write(OUT / "source_capacity.json", {
        "started_utc": started, "finished_utc": utc(), "full_count_sha256": bulk_hash,
        "legal_keys": len(KEYS), "results": results,
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    run()


if __name__ == "__main__":
    main()
