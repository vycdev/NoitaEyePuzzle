"""Count the remaining pooled-null candidate under the no-double constraint."""

import json
import random
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations, product
from math import exp, log1p, prod
from time import perf_counter

from endpoint_support import BRUTE_CAP, direct_vector, geometry, pooled_vectors
from exact_gap_null import report_mass
from pooled_geometry import POOLED_PACKETS, mutable_cells
from reset_clocks import (
    RESULTS, START, distinct_comparisons, dump, marker_stats, no_doubles,
    read_inputs, readout, replay,
)
from reset_followups import open_gaps

STATE_CAP = 1_000_000
TINY_SEED = 800818
WITNESS_SEED = 800819
WITNESS_CAP = 10_000


def count_legal(body, movable, marker, force=(), forbid=()):
    """Count distinct full pooled permutations with particular marker slots."""
    pool = Counter(body[cell] for cell in movable)
    opened = set(movable)
    blocks = []
    for cell in movable:
        if not blocks or cell != blocks[-1][-1] + 1:
            blocks.append([])
        blocks[-1].append(cell)
    ordered = [cell for block in sorted(blocks, key=lambda gap: (len(gap), gap[0])) for cell in block]
    border_uses = [
        {body[neighbor] for neighbor in (cell - 1, cell + 1)
         if 0 <= neighbor < len(body) and neighbor not in opened}
        | ({marker} if cell in force or cell in forbid else set())
        for cell in ordered
    ]
    last_use = {label: index for index, labels in enumerate(border_uses) for label in labels}
    distinguished = sorted(last_use)
    special_codes = {label: -index for index, label in enumerate(distinguished, 1)}
    marked = special_codes.get(marker)
    largest_count = max(pool.values(), default=0)
    counters = tuple(pool.pop(label, 0) for label in distinguished)
    ordinary = [0] * (1 + largest_count)
    for times in pool.values():
        ordinary[times] += 1
    current = {(counters, tuple(ordinary), 0): 1}
    visited = 0
    release = defaultdict(list)
    for label, when in last_use.items():
        release[when].append(-special_codes[label] - 1)

    for i, cell in enumerate(ordered):
        adjacent_left = special_codes[body[cell - 1]] if cell > 0 and cell - 1 not in opened else 0
        adjacent_right = special_codes[body[cell + 1]] if cell + 1 < len(body) and cell + 1 not in opened else 0
        continue_run = cell + 1 in opened
        next_states = defaultdict(int)
        requires_marker = cell in force
        excludes_marker = cell in forbid
        visited += len(current)
        if visited > STATE_CAP:
            raise RuntimeError(f"pooled count hit the {STATE_CAP:,}-state cap at mutable slot {i + 1}")

        def accept(special, hist, previous, paths):
            release_here = release[i]
            if release_here:
                special, hist = list(special), list(hist)
                for index in release_here:
                    amount = special[index]
                    special[index] = 0
                    if amount:
                        hist[amount] += 1
                    if previous == -index - 1:
                        previous = amount
            next_states[tuple(special), tuple(hist), previous if continue_run else 0] += paths

        for (special, hist, previous), paths in current.items():
            previous = adjacent_left or previous
            for index, amount in enumerate(special):
                code = -index - 1
                if not amount or code in (previous, adjacent_right):
                    continue
                if requires_marker and code != marked or excludes_marker and code == marked:
                    continue
                reduced = list(special)
                reduced[index] -= 1
                accept(reduced, hist, code, paths)
            if requires_marker:
                continue
            for amount in range(1, len(hist)):
                choices = hist[amount] - (previous == amount)
                if choices <= 0:
                    continue
                reduced = list(hist)
                reduced[amount] -= 1
                if amount > 1:
                    reduced[amount - 1] += 1
                accept(special, reduced, amount - 1, paths * choices)
        current = next_states
    return sum(current.values()), visited


def slot_constraints(starts, vector, body, movable, marker):
    opened = set(movable)
    force, forbid = set(), set()
    for endpoint, last in zip(starts, vector):
        if last in opened:
            force.add(last)
        elif last >= START:
            assert body[last] == marker
        elif last != -1:
            raise AssertionError("invalid marker predecessor")
        later = range(max(START, last + 1), endpoint)
        assert not any(body[cell] == marker and cell not in opened for cell in later)
        forbid.update(set(later) & opened)
    assert not force & forbid
    return force, forbid


def control():
    rng = random.Random(TINY_SEED)
    enumerated, equalities = 0, 0
    for _ in range(128):
        length = rng.randint(3, 9)
        sequence = [cell % 4 for cell in range(START)]
        for _ in range(length):
            sequence.append(rng.choice([label for label in range(4) if label != sequence[-1]]))
        body = tuple(sequence)
        movable = tuple(cell for cell in range(START, START + length) if rng.getrandbits(1))
        marker = rng.randrange(4)
        picks = set(permutations(body[cell] for cell in movable))
        starts = sorted(rng.sample(range(START + 1, len(body) + 1), rng.randint(1, length)))
        expected = Counter()
        for candidate in picks:
            original = list(body)
            for cell, label in zip(movable, candidate):
                original[cell] = label
            if no_doubles(original):
                positions = [cell for cell in range(START, len(body)) if original[cell] == marker]
                expected[direct_vector(positions, starts)] += 1
        exact, _ = count_legal(body, movable, marker)
        assert exact == sum(expected.values()), (body[START-1:], movable, marker, exact, expected)
        for vector, checks in expected.items():
            force, forbid = slot_constraints(starts, vector, body, movable, marker)
            observed, _ = count_legal(body, movable, marker, force, forbid)
            assert observed == checks
            equalities += 1
        enumerated += len(picks)
    return {"tiny_packets": 128, "brute_permutations": enumerated, "constrained_counts": equalities}


def relaxed_assignments(vectors, names, by_pair, endpoints):
    domains = [vectors[name] for name in names]
    assert prod(map(len, domains)) <= BRUTE_CAP
    comparisons = [(left, right, edges) for (left, right), edges in by_pair.items()
                   if left in names and right in names]
    assignments = []
    for plan in product(*domains):
        coordinates = {name: dict(zip(endpoints[name], vector)) for name, vector in zip(names, plan)}
        support = 0
        for left, right, edges in comparisons:
            differences = [
                (start_l - coordinates[left][start_l]) - (start_r - coordinates[right][start_r])
                for start_l, start_r in edges
                if coordinates[left][start_l] >= 0 and coordinates[right][start_r] >= 0
            ]
            if any(differences):
                break
            support += bool(differences)
        else:
            assignments.append((support, dict(zip(names, plan))))
    return assignments


def generate_witness(sequence, movable, marker, force, forbid, rng):
    pool = [sequence[cell] for cell in movable]
    marker_count = pool.count(marker)
    filler = [label for label in pool if label != marker]
    selectable = sorted(set(movable) - force - forbid)
    for attempt in range(1, WITNESS_CAP + 1):
        chosen = force | set(rng.sample(selectable, marker_count - len(force)))
        rng.shuffle(filler)
        body = list(sequence)
        fill_iter = iter(filler)
        for cell in movable:
            body[cell] = marker if cell in chosen else next(fill_iter)
        if no_doubles(body):
            assert Counter(body) == Counter(sequence)
            assert all(body[cell] == sequence[cell] for cell in set(range(len(body))) - set(movable))
            return tuple(body), attempt
    raise RuntimeError("no independent construction within the witness cap")


def exact_count(bodies, movable, marker, endpoints, winners):
    names = sorted(endpoints)
    needed = defaultdict(set)
    for assignment in winners:
        for name, vector in assignment.items():
            needed[name].add(vector)
    denominators, denominators_states = {}, {}
    numerator_counts, numerator_states = {}, {}
    for name in names:
        try:
            denominator, states_used = count_legal(bodies[name], movable[name], marker)
        except RuntimeError as err:
            raise RuntimeError(f"{name}, unconstrained denominator: {err}") from err
        denominators[name] = denominator
        denominators_states[name] = states_used
        assert denominator > 0
        for vector in sorted(needed[name]):
            force, forbid = slot_constraints(endpoints[name], vector, bodies[name], movable[name], marker)
            try:
                count, states = count_legal(bodies[name], movable[name], marker, force, forbid)
            except RuntimeError as err:
                raise RuntimeError(f"{name}, constrained numerator {vector}: {err}") from err
            assert 0 <= count <= denominator
            numerator_counts[name, vector] = count
            numerator_states[name, vector] = states
    denominator = prod(denominators.values())
    weights = [prod(numerator_counts[name, vector] for name, vector in winner.items()) for winner in winners]
    exact_probability = Fraction(sum(weights), denominator)
    assert exact_probability <= 1
    information = {
        "denominator_by_body": denominators,
        "denominator_states_by_body": denominators_states,
        "age_vector_counts": [
            {"body": name, "positions": vector, "count": count, "states": numerator_states[name, vector]}
            for (name, vector), count in numerator_counts.items()
        ],
        "distinct_winning_layouts": [{"positions": vector, "count": count} for vector, count in zip(winners, weights)],
        "exact": report_mass(exact_probability),
        "zero_in_original_sample_probability": exp(POOLED_PACKETS * log1p(-float(exact_probability)))
        if exact_probability < 1 else 0,
    }
    return information, weights, exact_probability


def main():
    start = perf_counter()
    controls = control()
    prior = json.loads((RESULTS / "endpoint_support.json").read_text())
    assert len(prior["pooled_relaxed_positive_labels"]) == 1 and not prior["unknown"]
    marker = int(next(iter(prior["pooled_relaxed_positive_labels"])))
    rows, bodies, _, labels = read_inputs()
    by_pair, endpoints, components = geometry(rows)
    movable = mutable_cells(open_gaps(bodies, rows))
    vectors = {name: pooled_vectors(bodies[name], ends, movable[name], marker)
               for name, ends in endpoints.items()}
    layouts = [relaxed_assignments(vectors, names, by_pair, endpoints) for names in components]
    winners = [
        {name: vector for _, layout in combined for name, vector in layout.items()}
        for combined in product(*layouts)
        if sum(score for score, _ in combined) >= 4
    ]
    total_relaxed = prod(sum(domain.values()) for domain in vectors.values())
    weighted_relaxed = sum(prod(vectors[name][vector] for name, vector in winner.items()) for winner in winners)
    assert Fraction(weighted_relaxed, total_relaxed) == Fraction(prior["pooled_relaxed_lower_any_qualifier"]["fraction"])
    unresolved = None
    try:
        counts, weights, probability = exact_count(bodies, movable, marker, endpoints, winners)
    except RuntimeError as err:
        unresolved = str(err)
        counts, weights, probability = None, [], None

    witness = None
    if probability or unresolved:
        ordered_winners = sorted(zip(weights, winners), reverse=True, key=lambda item: item[0])
        candidates = [layout for count, layout in ordered_winners if count] if weights else winners
        rng = random.Random(WITNESS_SEED)
        failure = None
        for chosen in candidates:
            packet = dict(bodies)
            tries = {}
            try:
                for name in sorted(chosen):
                    force, forbid = slot_constraints(endpoints[name], chosen[name], bodies[name], movable[name], marker)
                    packet[name], tries[name] = generate_witness(bodies[name], movable[name], marker, force, forbid, rng)
            except RuntimeError as err:
                failure = str(err)
                continue
            stats = marker_stats(packet, distinct_comparisons(rows), labels)
            assert readout(stats) == replay(packet, rows, labels)
            assert [label for label in labels if stats[label]["qualified"]] == [marker]
            witness = {
                "marker": marker,
                "body_attempts": tries,
                "witness_primary_marker_stats": stats[marker],
                "body_values": packet,
            }
            break
        if not witness:
            witness = {"unknown": failure}
    output = {
        "controls": controls,
        "count_state_cap": STATE_CAP,
        "relaxed_vectors_qualifying_marker": marker,
        "exact_legal_pooled_null": counts,
        "unknown_count": unresolved,
        "witness_seed": WITNESS_SEED,
        "witness_attempt_cap": WITNESS_CAP,
        "independent_witness": witness,
        "elapsed_seconds": perf_counter() - start,
    }
    dump("pooled_exact.json", output)
    print({key: value for key, value in output.items() if key not in ("independent_witness", "exact_legal_pooled_null")})
    if counts:
        print({key: counts[key] for key in ("exact", "zero_in_original_sample_probability", "denominator_states_by_body")})
    if witness:
        print({key: witness[key] for key in ("marker", "body_attempts") if key in witness}, witness.get("unknown", ""))


if __name__ == "__main__":
    main()
