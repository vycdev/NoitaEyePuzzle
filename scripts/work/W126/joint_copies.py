"""Combine previously frozen bank, symbolic, and same-body clock constraints."""

from collections import Counter, defaultdict
from functools import lru_cache
import itertools
import json
from random import Random
from time import perf_counter, process_time

import physical
from banks import Components, graph_from_periodic_packet, size_allows_banks
from run import DRIVERS, LENGTHS, RANKS, RESULT, json_bytes, load_corpus, load_passages, now, settings
from symbolic import driver_arrows, grade


def accepted_subsets(windows):
    graph = Components(83)
    accepted = []

    def walk(start, subset):
        accepted.append(subset)
        for index in range(start, len(windows)):
            snap = len(graph.changes)
            for u, v in windows[index]:
                graph.join(u, v)
            if size_allows_banks(graph.sizes()):
                walk(index + 1, (*subset, index))
            graph.revert(snap)

    walk(0, ())
    return accepted


def arrow_source(packet, passage, driver, phase_a=0, phase_b=0):
    _, left, a, right, b, count, _, _ = passage
    first = packet[left][a:a + count]
    second = packet[right][b:b + count]
    return driver_arrows(first, second, a, b, driver, phase_a, phase_b)


def grouped_relations(subset, passages):
    groups = defaultdict(list)
    for index in subset:
        _, left, _, right, _, _, _, _ = passages[index]
        groups[left, right].append(index)
    return {pair: tuple(indices) for pair, indices in groups.items()}


def set_domains(relations, allowed):
    domains = [set(allowed) for _ in LENGTHS]
    while True:
        updates = [set(values) for values in domains]
        for (u, v), pairs in relations.items():
            overlap = [(a, b) for a, b in pairs if a in domains[u] and b in domains[v]]
            updates[u].intersection_update(a for a, _ in overlap)
            updates[v].intersection_update(b for _, b in overlap)
        if updates == domains:
            return tuple(map(frozenset, domains))
        domains = updates


def mask_domains(relations, allowed):
    limit = sum(1 << value for value in allowed)
    domains = [limit] * len(LENGTHS)
    neighbors = {}
    for (u, v), arcs in relations.items():
        neighbors[u, v] = {
            phase: sum(1 << b for a, b in arcs if a == phase) for phase in allowed
        }
        neighbors[v, u] = {
            phase: sum(1 << a for a, b in arcs if b == phase) for phase in allowed
        }
    while True:
        first = domains.copy()
        for (u, v), masks in neighbors.items():
            domains[u] &= sum(1 << candidate for candidate, supports in masks.items()
                              if domains[v] & supports)
        if first == domains:
            return tuple(frozenset(value for value in allowed if domain & (1 << value))
                         for domain in domains)


def inner_check(relations, allowed):
    a = set_domains(relations, allowed)
    b = mask_domains(relations, allowed)
    assert a == b
    return all(a)


def scan_driver(cipher, passages, subsets, driver, archived):
    phases = range(len(driver))
    relation_trials = 0
    combined_trials = 0

    @lru_cache(maxsize=None)
    def phase_relation(indices):
        nonlocal relation_trials, combined_trials
        compatible = []
        for a, b in itertools.product(phases, repeat=2):
            relation_trials += 1
            if len(indices) == 1:
                key = passages[indices[0]][0]
                excluded = archived[key]["phase_matrix"][a][b] > 0
            else:
                combined_trials += 1
                arrows = tuple(itertools.chain.from_iterable(
                    arrow_source(cipher, passages[i], driver, a, b) for i in indices
                ))
                excluded = grade(arrows) is not None
            if not excluded:
                compatible.append((a, b))
        return compatible

    fixed = Counter()
    independent = Counter()
    for subset in subsets:
        arrows = tuple(itertools.chain.from_iterable(
            arrow_source(cipher, passages[i], driver) for i in subset
        ))
        fixed[len(subset)] += grade(arrows) is None
        by_pair = grouped_relations(subset, passages)
        relations = {pair: phase_relation(indices) for pair, indices in by_pair.items()}
        independent[len(subset)] += inner_check(relations, phases)
    return {
        "phase_zero_counts": fixed,
        "independent_start_counts": independent,
        "phase_relation_trials": relation_trials,
        "new_multiwindow_symbolic_checks": combined_trials,
        "distinct_body_pair_groups_tested": phase_relation.cache_info().currsize,
        "upper_bound_at_phase_zero": max(size for size, n in fixed.items() if n),
        "upper_bound_with_independent_starts": max(size for size, n in independent.items() if n),
    }


def overlapping_controls(menu, passages):
    cuts = [0, *itertools.accumulate(LENGTHS)]
    positions = Components(cuts[-1])
    for _, left, a, right, b, count, _, _ in passages:
        for j in range(count):
            positions.join(cuts[left] + a + j, cuts[right] + b + j)
    whole = tuple(range(len(passages)))
    by_pair = grouped_relations(whole, passages)

    outcome = []
    for index in range(8):
        seed = 126900 + index
        rng = Random(seed)
        config = menu[2 * (index % 3)]
        chart = list(RANKS)
        rng.shuffle(chart)
        rows = physical.swapped_rows(tuple(chart))
        source = {
            i: rng.randrange(83) for i in range(cuts[-1]) if positions.root(i) == i
        }
        packet = tuple(tuple(
            rows[config.shifts[(i - start) % len(config.shifts)]][source[positions.root(i)]]
            for i in range(start, stop)
        ) for start, stop in zip(cuts, cuts[1:]))

        pieces = {
            pair: tuple(itertools.chain.from_iterable(
                arrow_source(packet, passages[i], config.driver) for i in window_indices
            ))
            for pair, window_indices in by_pair.items()
        }
        assert grade(tuple(itertools.chain.from_iterable(pieces.values()))) is None
        relations = {pair: [(0, 0)] if grade(arrows) is None else [] for pair, arrows in pieces.items()}
        assert inner_check(relations, (0,))
        outcome.append({"seed": seed, "driver": config.driver, "fixed_and_pairwise_pass": True})
    return outcome


def main():
    start, wall, cpu = now(), perf_counter(), process_time()
    menu = tuple(settings())
    passages = load_passages()
    known = overlapping_controls(menu, passages)
    _, cipher = load_corpus()
    bank_graphs = graph_from_periodic_packet(cipher, passages)
    eligible = accepted_subsets(bank_graphs)
    bank_counts = Counter(map(len, eligible))
    bank_receipt = json.loads((RESULT / "banks.json").read_text())["compatible_by_subset_size"]
    assert {str(i): bank_counts[i] for i in range(len(passages) + 1)} == bank_receipt
    symbolic = json.loads((RESULT / "symbolic.json").read_text())["eye"]
    record = {
        "start_utc": start, "overlap_controls": known, "bank_eligible_subsets": len(eligible),
        "eye": {driver: scan_driver(cipher, passages, eligible, driver, symbolic[driver])
                for driver in DRIVERS},
    }
    record["end_utc"] = now()
    record["wall_seconds"] = perf_counter() - wall
    record["cpu_seconds"] = process_time() - cpu
    (RESULT / "joint_copies.json").write_bytes(json_bytes(record))


if __name__ == "__main__":
    main()
