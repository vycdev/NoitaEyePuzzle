"""Construct legal small closed deck orbits with an unbiased raw potential."""

from collections import Counter
from itertools import combinations, permutations
from random import Random
import json
from time import perf_counter

from block_images import dot, parity, parity_by_cycles, write_receipt


def profile_coefficients(response, prime):
    period = len(response)
    inv = pow(period, -1, prime)
    coefficients = tuple(
        (response[(j + 1) % period] - response[j]) * -inv % prime
        for j in reversed(range(period))
    )
    assert sum(coefficients) % prime == 0
    return coefficients


def choose_disjoint_columns(aggregate, initial_pool, height, prime, rng):
    pool = initial_pool.copy()
    columns = []
    for value in aggregate:
        options = []
        for prefix in combinations(sorted(pool), height - 1):
            last = (value - sum(prefix)) % prime
            if last > prefix[-1] and last in pool:
                options.append((*prefix, last))
        if not options:
            return None
        column = rng.choice(options)
        columns.append(column)
        pool.difference_update(column)
    return columns


def orient_zero_sum_rows(columns, prime):
    height = len(columns[0])
    zero = (0,) * (height - 1)
    layers = [{zero: None}]
    for column in columns:
        following = {}
        for end in permutations(column):
            for prefix in layers[-1]:
                key = tuple((left + right) % prime for left, right in zip(prefix, end))
                following.setdefault(key, (prefix, end))
        layers.append(following)
    if zero not in layers[-1]:
        return None
    assignments = []
    state = zero
    for layer in reversed(layers[1:]):
        state, end = layer[state]
        assignments.append(end)
    rows = tuple(zip(*reversed(assignments)))
    assert all(sum(row) % prime == 0 for row in rows)
    return rows


def split_profile(aggregate, height, available, prime, rng, start):
    for attempt in range(1, 2049):
        if perf_counter() - start > 120:
            raise TimeoutError("UNKNOWN: distinct coefficient allocation exceeded budget")
        columns = choose_disjoint_columns(aggregate, available, height, prime, rng)
        if columns is None:
            continue
        rows = orient_zero_sum_rows(columns, prime)
        if rows is None:
            continue
        used = {value for row in rows for value in row}
        assert len(used) == len(aggregate) * height
        assert used <= available
        assert tuple(sum(column) % prime for column in zip(*rows)) == aggregate
        available.difference_update(used)
        return rows, attempt
    raise TimeoutError(f"UNKNOWN: no allocation in 2048 attempts for period {len(aggregate)}")


def integrated_weights(coeff_rows, prime):
    coefficients = []
    move = []
    weights = []
    for row in coeff_rows:
        start = len(coefficients)
        n = len(row)
        assert sum(row) % prime == 0
        coefficients.extend(row)
        move.extend(start + (j + 1) % n for j in range(n))
        local = [0]
        for a in row[1:]:
            local.append((local[-1] - a) % prime)
        assert tuple((local[i - 1] - local[i]) % prime for i in range(n)) == row
        weights.extend(local)
    assert len(set(coefficients)) == len(coefficients) == 83
    assert parity(move) == parity_by_cycles(move) == 0
    return coefficients, move, weights


def verify_orbit(coeff_rows, expected, prime):
    coefficients, move, weights = integrated_weights(coeff_rows, prime)
    reset = tuple(range(83))
    deck = reset
    states = set()
    observed = []
    for target in expected:
        assert deck not in states
        states.add(deck)
        assert parity_by_cycles(deck) == 0
        advanced = tuple(deck[j] for j in move)
        physical = (dot(weights, advanced, prime) - dot(weights, deck, prime)) % prime
        assert physical == dot(coefficients, deck, prime) == target
        observed.append(physical)
        deck = advanced
    assert deck == reset
    assert sum(observed) % prime == 0
    assert all(x != observed[(i + 1) % len(observed)] for i, x in enumerate(observed))
    assert set(observed) <= set(range(83))
    return {
        "states": len(states),
        "cycle_lengths": list(map(len, coeff_rows)),
        "difference_coefficients": coefficients,
        "potential_weights": weights,
        "action": move,
        "reset": reset,
        "support_size": len(set(observed)),
        "raw_output": observed,
        "repeated_values": sorted(x for x, count in Counter(observed).items() if count > 1),
        "cyclic_adjacent_repeats": 0,
    }


def fixed_rows_three(prime):
    rows = [(1, 3, -4), (-1, -3, 4), (2, 5, -7), (-2, -5, 7)]
    rows = [tuple(x % prime for x in row) for row in rows]
    assert all(sum(column) % prime == 0 for column in zip(*rows))
    assert len({x for row in rows for x in row}) == 12
    return rows


def main():
    start = perf_counter()
    prime = 101
    single = [0]
    for i in range(1, 42):
        if i != 6:
            single.extend((i, 0))
    single.extend((48, 6))
    assert len(single) == 83
    short_control = verify_orbit([profile_coefficients(single, prime)], single, prime)
    assert short_control["support_size"] == 43

    part_four = (0, 1, 3, 2)
    part_twenty_one = tuple(4 * j - (j >= 8) for j in range(21))
    expected = [part_four[t % 4] + part_twenty_one[t % 21] for t in range(84)]
    histogram = Counter(expected)
    assert set(histogram) == set(range(83))
    assert histogram.pop(31) == 2 and set(histogram.values()) == {1}
    assert sum(expected) % prime == 0
    # Cyclic differences depend only on the centered form of each response.
    means = [sum(part) * pow(len(part), -1, prime) % prime for part in (part_four, part_twenty_one)]
    assert sum(means) % prime == 0

    fixed_rows = fixed_rows_three(prime)
    fixed_values = {x for row in fixed_rows for x in row}
    assert len(fixed_values) == 12
    available = set(range(prime)) - fixed_values
    seed = 8708
    rng = Random(seed)
    four, attempts_four = split_profile(
        profile_coefficients(part_four, prime), 2, available, prime, rng, start,
    )
    twenty_one, attempts_twenty_one = split_profile(
        profile_coefficients(part_twenty_one, prime), 3, available, prime, rng, start,
    )
    large_control = verify_orbit([*twenty_one, *four, *fixed_rows], expected, prime)
    assert large_control["support_size"] == 83
    assert large_control["repeated_values"] == [31]
    receipt = {
        "seed": seed,
        "field": prime,
        "time_profile_four": part_four,
        "time_profile_twenty_one": part_twenty_one,
        "allocation_attempts": {"four": attempts_four, "twenty_one": attempts_twenty_one},
        "support_full_period_83_checksum_obstruction": sum(range(83)) % prime,
        "support_subset_orbit": short_control,
        "support_full_orbit": large_control,
        "eye_corpus_accessed": False,
        "runtime_seconds": round(perf_counter() - start, 6),
    }
    write_receipt("closed_orbit.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("allocation_attempts",
          "support_full_period_83_checksum_obstruction", "runtime_seconds")}))
    print(json.dumps({"period_and_support": [[row["states"], row["support_size"]]
                      for row in (short_control, large_control)]}))


if __name__ == "__main__":
    main()
