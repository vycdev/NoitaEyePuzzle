"""Audit two raw linear-potential readers on an 84-state reachable orbit."""

from collections import Counter
from itertools import product
from random import Random
import json
from time import perf_counter

from block_images import RESULTS, dot, parity, parity_by_cycles, write_receipt
from closed_orbit import fixed_rows_three, integrated_weights, profile_coefficients, split_profile


def power(action, exponent):
    state = tuple(range(len(action)))
    for _ in range(exponent):
        state = tuple(state[j] for j in action)
    return state


def apply(deck, action):
    return tuple(deck[j] for j in action)


def inspect(action, weights, a4, b21, prime):
    step_sizes = (1, 43)
    actions = [tuple(action), power(action, 43)]
    reset = tuple(range(len(action)))
    assert all(parity(move) == 0 for move in actions)
    states = [power(action, phase) for phase in range(84)]
    assert len(set(states)) == 84 and power(action, 84) == reset
    assert all(parity_by_cycles(deck) == 0 for deck in states)
    want = [
        [b21[t % 21] + a4[t % 4] for t in range(84)],
        [b21[t % 21] + 3 - a4[(t - 1) % 4] for t in range(84)],
    ]
    outputs = []
    differences = []
    for step, move, sequence in zip(step_sizes, actions, want):
        inverse = sorted(range(len(move)), key=lambda index: move[index])
        coef = [(weights[inverse[j]] - weights[j]) % prime for j in range(len(move))]
        c = []
        for phase, deck in enumerate(states):
            after = apply(deck, move)
            assert after == states[(phase + step) % 84]
            raw = (dot(weights, after, prime) - dot(weights, deck, prime)) % prime
            summed = sum(want[0][(phase + k) % 84] for k in range(step)) % prime
            assert raw == dot(coef, deck, prime) == sequence[phase] == summed
            c.append(raw)
        hist = Counter(c)
        assert set(hist) == set(range(83))
        assert {k: v for k, v in hist.items() if v != 1} == {31: 2}
        outputs.append(c)
        differences.append(coef)
    assert all(x != y for x, y in zip(*outputs))
    collisions = [
        {"steps": [step_sizes[i], step_sizes[j]], "equal_phases": [
            phase for phase in range(84)
            if outputs[i][phase] == outputs[j][(phase + step_sizes[i]) % 84]
        ]}
        for i, j in product(range(2), repeat=2)
    ]
    return {
        "states": len(states),
        "actions": actions,
        "potential_weights": weights,
        "difference_coefficients": differences,
        "distinct_coefficient_counts": [len(set(row)) for row in differences],
        "outputs": outputs,
        "adjacency_checks": 84 * 4,
        "collisions_by_ordered_pair": collisions,
        "total_adjacency_collisions": sum(len(row["equal_phases"]) for row in collisions),
    }


def main():
    start = perf_counter()
    prime = 101
    a4 = (0, 1, 3, 2)
    ascending = [4 * j - (j >= 8) for j in range(21)]
    b21 = ascending.copy()
    b21[8], b21[9] = b21[9], b21[8]
    seed = 8709
    rng = Random(seed)
    fixed = fixed_rows_three(prime)
    pool = set(range(prime)) - {x for row in fixed for x in row}
    four, attempts_four = split_profile(profile_coefficients(a4, prime), 2, pool, prime, rng, start)
    pool.difference_update(-x % prime for row in four for x in row)
    twenty_one, attempts_twenty_one = split_profile(
        profile_coefficients(b21, prime), 3, pool, prime, rng, start,
    )
    a, act, weights = integrated_weights([*twenty_one, *four, *fixed], prime)
    positive = inspect(act, weights, a4, b21, prime)
    assert positive["difference_coefficients"][0] == a
    assert positive["distinct_coefficient_counts"] == [83, 83]
    assert positive["total_adjacency_collisions"] == 0

    previous = json.loads((RESULTS / "closed_orbit.json").read_text())["support_full_orbit"]
    negative = inspect(previous["action"], previous["potential_weights"], a4, ascending, prime)
    assert negative["total_adjacency_collisions"] > 0
    assert all(not row["equal_phases"] for row in negative["collisions_by_ordered_pair"]
               if row["steps"][0] == row["steps"][1])
    if perf_counter() - start > 120:
        raise TimeoutError("UNKNOWN: two-action boundary audit exceeded budget")
    receipt = {
        "seed": seed,
        "allocated_attempts": [attempts_four, attempts_twenty_one],
        "phase_tables": [a4, b21],
        "branching_orbit": positive,
        "ascending_negative_control": negative["collisions_by_ordered_pair"],
        "eye_corpus_accessed": False,
        "runtime_seconds": round(perf_counter() - start, 6),
    }
    write_receipt("branching_orbit.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("allocated_attempts",
                  "ascending_negative_control", "runtime_seconds")}))
    print(json.dumps({key: positive[key] for key in ("states", "distinct_coefficient_counts",
                  "adjacency_checks", "total_adjacency_collisions")}))


if __name__ == "__main__":
    main()
