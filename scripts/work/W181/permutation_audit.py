"""Count constrained multiset orders and run a separate unprotected shape null."""

import json
import random
import time
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations_with_replacement, permutations
from math import comb, factorial, log2, prod

from audit import REPEAT_PAIRS, independently_protected, kernel, no_double
from run import ROOT, read_atlas, read_ciphertext
from scan import CUT, NAMES, TRAIN, WIDTH, motif

OUTPUT = ROOT / "results/work/W181/permutations.json"
SECONDARY_TRIALS = 4095
SECONDARY_SEED = 18150050
UNRANK_SEED = 1817181
SHUFFLE_CAP = 10_000


def count_orders(counts, before, after):
    positive = [(n, label == before, label == after) for label, n in counts.items() if n]
    if not positive:
        return int(before is None or after is None or before != after)
    return count_profile(tuple(sorted(positive)))


@lru_cache(maxsize=32_768)
def count_profile(profile):
    """Inclusion–exclusion on bonds between successive copies and bad joins."""
    if len(profile) == 1:
        n, left, right = profile[0]
        return int(n == 1 and not left and not right)

    denominator = prod(factorial(n) for n, _, _ in profile)
    total = 0
    selections = [(False, False)]
    has_left = any(left for _, left, _ in profile)
    has_right = any(right for _, _, right in profile)
    if has_left:
        selections.append((True, False))
    if has_right:
        selections.append((False, True))
    if has_left and has_right:
        selections.append((True, True))

    for force_left, force_right in selections:
        endpoints = int(force_left) + int(force_right)
        poly = [1]
        for n, left, right in profile:
            reserved = int(left and force_left) + int(right and force_right)
            coefficients = [0] * (len(poly) + n)
            for blocks in range(max(1, reserved), n + 1):
                # The n! factors clear all per-color denominators. Blocks
                # of the same original label retain their canonical order.
                weight = comb(n - 1, blocks - 1) * (factorial(n) // factorial(blocks - reserved))
                if (n - blocks) % 2:
                    weight = -weight
                for degree, coefficient in enumerate(poly):
                    coefficients[degree + blocks] += weight * coefficient
            poly = coefficients

        numerator = sum(weight * factorial(degree - endpoints)
                        for degree, weight in enumerate(poly) if weight)
        assert numerator % denominator == 0
        total += (-1) ** endpoints * (numerator // denominator)
    assert total >= 0
    return total


def unrank(values, before, after, rank):
    counts = Counter(values)
    total = count_orders(counts, before, after)
    assert 0 <= rank < total
    alphabet = sorted(counts)
    sequence = []
    for _ in values:
        children = []
        previous = sequence[-1] if sequence else before
        for label in alphabet:
            if not counts[label] or label == previous:
                continue
            counts[label] -= 1
            children.append((label, count_orders(counts, label, after)))
            counts[label] += 1
        assert sum(count for _, count in children) == total
        for label, count in children:
            if rank < count:
                sequence.append(label)
                counts[label] -= 1
                total = count
                break
            rank -= count
        else:
            raise AssertionError("unranking child missing")
    assert rank == 0
    return tuple(sequence)


def joined(before, seq, after):
    return (() if before is None else (before,)) + seq + (() if after is None else (after,))


def tiny_controls(rng):
    total = tested_ranks = 0
    zero_orders = 0
    for length in range(8):
        for values in combinations_with_replacement(range(3), length):
            choices = sorted(set(permutations(values)))
            for before in (None, 0, 1, 2):
                for after in (None, 0, 1, 2):
                    legal = [seq for seq in choices if no_double(joined(before, seq, after))]
                    count = count_orders(Counter(values), before, after)
                    assert count == len(legal)
                    total += 1
                    if not legal:
                        zero_orders += 1
                        continue
                    for rank in sorted({0, count - 1, rng.randrange(count)}):
                        assert unrank(values, before, after, rank) == legal[rank]
                        tested_ranks += 1
    return {"count_cases": total, "zero_support_cases": zero_orders, "unrank_cases": tested_ranks}


def exact_runs(bodies, free, rng):
    details = []
    for name, lo, hi in free:
        values = tuple(bodies[name][lo:hi])
        before = bodies[name][lo - 1] if lo else None
        after = bodies[name][hi] if hi < len(bodies[name]) else None
        counts = Counter(values)
        total = count_orders(counts, before, after)
        all_orders = factorial(len(values)) // prod(map(factorial, counts.values()))
        assert 1 <= total <= all_orders
        ranks = sorted({0, total - 1, rng.randrange(total)})
        for rank in ranks:
            seq = unrank(values, before, after, rank)
            assert Counter(seq) == counts and no_double(joined(before, seq, after))
        prob = Fraction(total, all_orders)
        details.append({
            "body": name, "span": [lo, hi], "legal_distinct_orders": total,
            "all_distinct_orders": all_orders, "accept_probability": [prob.numerator, prob.denominator],
            "boundary_labels": [before, after], "unrank_witnesses": len(ranks),
        })
    return details


def shape_counts(bodies):
    total = 0
    training = {}
    for name in NAMES:
        body = bodies[name]
        for at in range(CUT, len(body) - WIDTH + 1):
            window = tuple(body[at:at + WIDTH])
            match = motif(window)
            verified = kernel(window) == REPEAT_PAIRS
            assert match == verified
            if verified:
                total += 1
                if name in TRAIN:
                    training.setdefault(window[1:5], set()).add(window[0])
    return total, sum(len(v) >= 3 for v in training.values())


def secondary_reference(bodies):
    rng = random.Random(SECONDARY_SEED)
    values = {name: list(body[CUT:]) for name, body in bodies.items()}
    protected_prefix = {name: tuple(body[:CUT]) for name, body in bodies.items()}
    frequencies = {name: sorted(seq) for name, seq in values.items()}
    observed, observed_nominations = shape_counts(bodies)
    stats = Counter()
    nom_stats = Counter()
    attempts = 0
    attempts_max = 0
    for _ in range(SECONDARY_TRIALS):
        packet = {}
        for name in NAMES:
            suffix = values[name].copy()
            prefix = protected_prefix[name]
            for tries in range(1, SHUFFLE_CAP + 1):
                rng.shuffle(suffix)
                if no_double(prefix[-1:] + tuple(suffix)):
                    break
            else:
                raise RuntimeError(f"unprotected suffix shuffle capped on {name}")
            assert sorted(suffix) == frequencies[name]
            packet[name] = prefix + tuple(suffix)
            attempts += tries
            attempts_max = max(attempts_max, tries)
        total, nominations = shape_counts(packet)
        stats[total] += 1
        nom_stats[nominations] += 1
    less_or_equal = sum(count for hits, count in stats.items() if hits <= observed)
    return {
        "trials": SECONDARY_TRIALS, "seed": SECONDARY_SEED, "observed_motifs": observed,
        "observed_nominations": observed_nominations, "null_motif_histogram": stats,
        "null_nomination_histogram": nom_stats, "attempts": attempts, "max_attempts": attempts_max,
        "inclusive_lower_tail": (1 + less_or_equal) / (SECONDARY_TRIALS + 1),
    }


def main():
    start = time.perf_counter()
    rng = random.Random(UNRANK_SEED)
    checks = tiny_controls(rng)
    _, bodies = read_ciphertext()
    _, free, _, _ = independently_protected(bodies, read_atlas())
    runs = exact_runs(bodies, free, rng)
    exact_time = time.perf_counter()
    reference = secondary_reference(bodies)
    end = time.perf_counter()
    report = {
        "tinies": checks, "free_runs": runs, "unrank_seed": UNRANK_SEED,
        "total_distinct_legal_packets": prod(run["legal_distinct_orders"] for run in runs),
        "log2_legal_packets": sum(log2(run["legal_distinct_orders"]) for run in runs),
        "expected_draw_attempts_per_packet": sum(
            run["all_distinct_orders"] / run["legal_distinct_orders"] for run in runs
        ),
        "secondary_unprotected": reference,
        "wall_seconds": {"exact": exact_time - start, "unprotected": end - exact_time, "total": end - start},
    }
    OUTPUT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("tinies", "log2_legal_packets",
                                                  "secondary_unprotected", "wall_seconds")}))


if __name__ == "__main__":
    main()
