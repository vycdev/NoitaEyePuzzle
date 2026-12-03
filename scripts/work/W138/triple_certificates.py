"""Cross-panel three-arrow obstructions with freely independent starts."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
import json
from random import Random
from time import perf_counter, process_time

from copy_projection import affine_clock, independent_clock
from joint_copies import reverse_necessary
from repair_bound import (
    aligned_pairs, graph_bound, graph_conflicts, observations, planted_packets, proportional,
)
from run import CLOCKS, RESULT, dump, load_eye, now, read_passages

FIELD = 41
CAP = 420
SEED = 2026120313808


def negate(term):
    return tuple((-x) % FIELD for x in term)


@lru_cache(maxsize=32768)
def triple_contradiction(triangle, first, second, third):
    summed = tuple((a + b + c) % FIELD for a, b, c in zip(first, second, third))
    if triangle:
        if any(summed[:-1]):
            obstruction = any(proportional(term, summed, True) for term in (first, second, third))
        else:
            obstruction = bool(summed[-1]) or not all(any(term) for term in (first, second, third))
    else:
        obstruction = not any(summed)
    edges = frozenset(((0, 1, first), (1, 2, second), (2, 0 if triangle else 3, third)))
    assert obstruction != reverse_necessary(edges), (triangle, first, second, third)
    return obstruction


class TripleCap(Exception):
    pass


def search(packet, pairs, divider, clock, begun):
    data = observations(packet, pairs, divider, clock, True, affine_clock)
    assert data == observations(packet, pairs, divider, clock, True, independent_clock)
    singles, conflicts, _ = graph_conflicts(data)
    removed = singles | {i for conflict in conflicts for i in conflict}
    grouped = defaultdict(list)
    middle_edges = []
    for index, (kind, item) in enumerate(data):
        if kind != "ordinary" or index in removed:
            continue
        x, y, term = item
        if x == y:
            continue
        reverse = negate(term)
        grouped[x].append((y, index, term, reverse))
        grouped[y].append((x, index, reverse, term))
        middle_edges.append((x, y, index, term))

    panel_pair = [(a, b) for (a, _), (b, _) in pairs]
    checked = Counter()
    witnesses = []
    for x, y, middle, middle_term in middle_edges:
        if process_time() - begun > CAP:
            raise TripleCap
        for a, left, _, left_term in grouped[x]:
            if a == y:
                continue
            for b, right, right_term, _ in grouped[y]:
                if b == x:
                    continue
                triangle = a == b
                if triangle and middle > min(left, right):
                    continue
                if panel_pair[left] == panel_pair[middle] == panel_pair[right]:
                    continue
                shape = "triangle" if triangle else "path"
                checked[shape] += 1
                if triple_contradiction(triangle, left_term, middle_term, right_term):
                    witnesses.append((tuple(sorted((left, middle, right))), shape))
    assert len({indices for indices, _ in witnesses}) == len(witnesses)
    incidence = Counter(i for observations_in_triple, _ in witnesses for i in observations_in_triple)
    used, chosen = set(), []
    for indices, shape in sorted(witnesses, key=lambda x: (sum(incidence[i] for i in x[0]), x[0])):
        if used.isdisjoint(indices):
            used.update(indices)
            chosen.append((indices, shape))
    assert len(used) == 3 * len(chosen)
    assert used.isdisjoint(removed)
    assert all(not reverse_necessary(frozenset(data[i][1] for i in indices))
               for indices, _ in chosen)
    extra, caps, _ = graph_bound(conflicts)
    prior = len(singles) + extra
    return {
        "checked_cases": dict(checked),
        "obstruction_counts": dict(Counter(shape for _, shape in witnesses)),
        "prior_bound": prior,
        "pair_components_capped": caps,
        "selected_disjoint_triples": len(chosen),
        "combined_bound": prior + len(chosen),
    }, chosen


def controls(rng, passages, pairs, lengths):
    s, one, two = (1, 0), (0, 1), (0, 2)
    assert triple_contradiction(True, one, one, one)
    assert triple_contradiction(True, s, one, (1, FIELD - 1))
    assert not triple_contradiction(True, one, one, (0, FIELD - 2))
    assert triple_contradiction(False, s, two, (40, FIELD - 2))
    assert not triple_contradiction(False, s, two, (40, FIELD - 1))
    results = []
    for clock, _, divider, genuine, edited, known_cost in planted_packets(rng, passages, pairs, lengths):
        original, _ = search(genuine, pairs, divider, clock, process_time())
        assert not original["obstruction_counts"] and original["combined_bound"] == 0
        changed, _ = search(edited, pairs, divider, clock, process_time())
        assert changed["combined_bound"] <= known_cost
        results.append({"clock": clock, "known_unequal_pairs": known_cost, "bounds": changed})
    return results


def main():
    start, begun = now(), perf_counter()
    rng = Random(SEED)
    passages = read_passages()
    pairs = aligned_pairs(passages)
    lengths = (98, 102, 117, 101, 136, 123, 118, 119, 113)
    plants = controls(rng, passages, pairs, lengths)
    verified = now()
    _, body, _, input_hashes = load_eye()
    assert tuple(map(len, body)) == lengths
    dividers = sorted(set().union(*map(set, body)))
    prior = json.loads((RESULT / "repair_bound.json").read_text())
    assert prior["inputs"] == input_hashes and prior["unique_aligned_pairs"] == len(pairs)
    expected = {(row["divider"], row["clock"]): row["discarded_comparisons_bound"]
                for row in prior["cases"] if row["free_start"] and not row.get("unknown")}
    census = process_time()
    cases, literal_witnesses = [], {}
    for divider, clock in product(dividers, CLOCKS):
        meta = {"divider": divider, "clock": clock}
        if process_time() - census > CAP:
            cases.append({**meta, "unknown": True})
            continue
        try:
            outcome, chosen = search(body, pairs, divider, clock, census)
        except TripleCap:
            cases.append({**meta, "unknown": True})
            continue
        assert outcome["prior_bound"] == expected[divider, clock]
        cases.append({**meta, **outcome})
        if divider == dividers[-1]:
            literal_witnesses[clock] = [[shape, [pairs[i] for i in indices]]
                                        for indices, shape in chosen]
    dump(RESULT / "triple_certificates.json", {
        "start_utc": start, "plants_verified_utc": verified, "end_utc": now(),
        "seconds": perf_counter() - begun, "census_cpu_seconds": process_time() - census,
        "inputs": input_hashes, "seed": SEED, "plants": plants, "cases": cases,
        "literal_divider_witnesses": literal_witnesses,
    })


if __name__ == "__main__":
    main()
