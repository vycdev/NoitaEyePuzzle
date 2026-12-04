"""Classify exactly when a two-cell transposition can stop propagating."""

import time
from collections import Counter

from audit import check_solved, edge_counts, forward, impulse
from samples import encrypt
from selector import decode, models, solve_ticket
from spec import BODIES, BULK, KEYS, LENGTHS, MOD, OUT, hamming, read, utc, write

IDENTITY = (1, 0, 0, 1)
EXPONENT = MOD * (MOD * MOD - 1)
FACTORS = (2, 3, 7, 41, 83)


def product(left, right):
    x, y, z, w = left
    a, b, c, d = right
    return ((x * a + y * c) % MOD, (x * b + y * d) % MOD,
            (z * a + w * c) % MOD, (z * b + w * d) % MOD)


def power(matrix, exponent):
    result = IDENTITY
    while exponent:
        if exponent & 1:
            result = product(result, matrix)
        matrix = product(matrix, matrix)
        exponent //= 2
    return result


def order(key):
    a, b = key
    matrix = (-a % MOD, -b % MOD, 1, 0)
    candidate = EXPONENT
    assert power(matrix, candidate) == IDENTITY
    for factor in FACTORS:
        while candidate % factor == 0 and power(matrix, candidate // factor) == IDENTITY:
            candidate //= factor
    return candidate


def check_calibration(orders, dev, pressure):
    observations = []
    for ticket, stats in pressure["transpositions"].items():
        case = dev["tickets"][ticket]
        key = tuple(case["key"])
        for swap in stats["edge_matched"]:
            slot = BODIES.index(swap["body"])
            i, j = swap["positions"]
            original = case["cipher"][slot]
            trial = original[:]
            trial[i], trial[j] = trial[j], trial[i]
            changed = decode(trial, key)
            assert forward(changed, key) == trial
            before = case["text"][slot]
            heals = changed[j - 1:j + 1] == before[j - 1:j + 1]
            assert heals == ((j - i) % orders[key] == 0)
            if heals:
                assert changed[j - 1:] == before[j - 1:]
            observations.append({
                "ticket": ticket, "body": swap["body"], "positions": [i, j],
                "order": orders[key], "healed_at_second_edit": heals,
                "changed_plain": sum(x != y for x, y in zip(changed, before)),
            })
    return observations


def positive_control(dev):
    key = (1, 1)
    i, j = 30, 33
    plain = [[12] * length for length in LENGTHS]
    plain[0][i + 3:i + 5] = [13, 11]
    ciphers = [encrypt(body, key) for body in plain]
    trial = [body[:] for body in ciphers]
    before, after = ciphers[0], trial[0]
    assert before[i] != before[j]
    after[i], after[j] = after[j], after[i]
    assert Counter(before) == Counter(after)
    assert edge_counts(before) == edge_counts(after)
    assert after[:25] == before[:25] and after[-1] == before[-1]
    expected = [body[:] for body in plain]
    expected[0][i:i + 2] = [13, 11]
    assert [forward(body, key) for body in expected] == trial
    assert hamming(plain, expected) == 2 and hamming(ciphers, trial) == 2
    counts, cutoffs = dev["counts"], dev["cutoffs"]
    result = solve_ticket(trial, models(counts), cutoffs)
    independent = check_solved(trial, result, counts, cutoffs)
    assert all(branch[key] == expected for branch in independent.values())
    return {
        "key": key, "positions": [i, j], "plaintext_changes": 2, "ciphertext_changes": 2,
        "legal_key_counts": {lang: len(branch) for lang, branch in independent.items()},
        "independent_witness": True,
    }


def run():
    started = utc()
    cpu_start = time.process_time()
    orders = {key: order(key) for key in KEYS}
    max_gap = max(LENGTHS)
    healing_keys_by_gap = [0] * max_gap
    for key, period in orders.items():
        weights = impulse(key, max_gap + 1)
        for gap in range(1, max_gap + 1):
            heals = weights[gap] == 1 and weights[gap - 1] == 0
            assert heals == (gap % period == 0)
            healing_keys_by_gap[gap - 1] += heals
    dev = read(BULK / "development.json")
    pressure = read(OUT / "pressure.json")
    observations = check_calibration(orders, dev, pressure)
    planted = positive_control(dev)
    write(OUT / "healing.json", {
        "started": started, "finished": utc(), "cpu_seconds": time.process_time() - cpu_start,
        "exponent": EXPONENT, "key_orders": dict(sorted(Counter(orders.values()).items())),
        "gap_1_to_136_healing_key_counts": healing_keys_by_gap,
        "calibration_transpositions": observations, "positive_control": planted,
    })
    print("order strata", sum(value <= 110 for value in orders.values()), "/", len(orders),
          "healed calibration swaps", sum(row["healed_at_second_edit"] for row in observations),
          "engineered physical control verified")


if __name__ == "__main__":
    run()
