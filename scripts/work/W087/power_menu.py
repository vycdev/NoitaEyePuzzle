"""Exhaust fixed actions on the constructed 84-state orbit."""

from collections import Counter
from itertools import combinations
import json
from time import perf_counter

from block_images import RESULTS, dot, parity_by_cycles, write_receipt
from branching_orbit import apply, power


def compatibility(outputs, a, b):
    length = len(outputs[a])
    simultaneous = []
    a_then_b = []
    b_then_a = []
    for t in range(length):
        if outputs[a][t] == outputs[b][t]:
            simultaneous.append(t)
        if outputs[a][t] == outputs[b][(t + a) % length]:
            a_then_b.append(t)
        if outputs[b][t] == outputs[a][(t + b) % length]:
            b_then_a.append(t)
    return simultaneous, a_then_b, b_then_a


def compatible_sets(vertices, edges, start):
    cliques = {()}
    for k in range(1, len(vertices) + 1):
        for subset in combinations(vertices, k):
            if perf_counter() - start > 120:
                raise TimeoutError("UNKNOWN: compatible action-set budget exceeded")
            if all(edge in edges for edge in combinations(subset, 2)):
                cliques.add(subset)
    return sorted(clique for clique in cliques if not any(
        set(clique) < set(larger) for larger in cliques
    ))


def main():
    start = perf_counter()
    prime, length = 101, 84
    prior = json.loads((RESULTS / "branching_orbit.json").read_text())["branching_orbit"]
    generator = prior["actions"][0]
    weights = prior["potential_weights"]
    states = [power(generator, k) for k in range(length)]
    potentials = [dot(weights, q, prime) for q in states]
    first = prior["outputs"][0]
    assert len(set(states)) == length
    candidates = []
    outputs = {}
    refusals = Counter()
    for step, move in enumerate(states):
        assert parity_by_cycles(move) == 0
        inverse = sorted(range(len(move)), key=lambda index: move[index])
        coefficients = [(weights[inverse[j]] - weights[j]) % prime for j in range(len(move))]
        c = []
        for phase, q in enumerate(states):
            advanced = apply(q, move)
            assert advanced == states[(phase + step) % length]
            physical = (dot(weights, advanced, prime) - dot(weights, q, prime)) % prime
            cyclic_sum = sum(first[(phase + j) % length] for j in range(step)) % prime
            assert physical == cyclic_sum == dot(coefficients, q, prime)
            assert physical == (potentials[(phase + step) % length] - potentials[phase]) % prime
            c.append(physical)
        reasons = []
        if len(set(coefficients)) != len(move):
            reasons.append("coefficient_collision")
        if max(c) >= len(move):
            reasons.append("outside_raw_range")
        if any(c[t] == c[(t + step) % length] for t in range(length)):
            reasons.append("self_successor_repeat")
        refusals.update(reasons)
        if not reasons:
            candidates.append(step)
            outputs[step] = c
    assert {1, 43} <= set(candidates)
    edges = set()
    for a, b in combinations(candidates, 2):
        bad = compatibility(outputs, a, b)
        if not any(bad):
            edges.add((a, b))
    maximal = compatible_sets(candidates, edges, start)
    assert any({1, 43} <= set(group) for group in maximal)
    result = {
        "actions_in_menu": length,
        "exact_state_action_replays": length**2,
        "nonexclusive_rejection_counts": dict(sorted(refusals.items())),
        "retained_steps": candidates,
        "retained_range_sizes": {step: len(set(outputs[step])) for step in candidates},
        "maximal_compatible_sets": maximal,
        "maximum_compatible_size": max(map(len, maximal)),
        "eye_corpus_accessed": False,
        "runtime_seconds": round(perf_counter() - start, 6),
    }
    write_receipt("power_menu.json", result)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
