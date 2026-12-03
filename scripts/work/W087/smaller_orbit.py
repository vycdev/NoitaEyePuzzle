"""Certify a field-sized range using fewer varying four-card blocks."""

from collections import defaultdict
from itertools import combinations, combinations_with_replacement
import json
from time import perf_counter

from adaptive_parity import hadamard_image
from arbitrary_card_values import control_codebooks, literal_images, orbit_census
from block_images import RESULTS, dot, inverted_groups, parity, parity_by_cycles, write_receipt
from fixed_block_parity import affine_class
from range_witnesses import control_vectors, witnesses_from_sumsets
from regroup_coefficients import (
    center_and_integrate, fill_deck, forbidden_pairs, verify_potential,
)
from two_anchor import stress_packet


def all_pair_floors(representatives, groups, prime, start):
    rows = {card_class: {} for card_class in representatives}
    for a, b in combinations_with_replacement(representatives, 2):
        if perf_counter() - start > 120:
            raise TimeoutError("UNKNOWN: pair-floor replay budget exceeded")
        images = literal_images(a, b, groups, prime)
        assert images == tuple(hadamard_image(a, b, sign, prime) for sign in (0, 1))
        floor = min(map(len, images))
        rows[a][b] = floor
        rows[b][a] = floor
    assert all(len(row) == len(representatives) for row in rows.values())
    return rows


def edges_by_class(prime):
    classes = defaultdict(list)
    for x, y in combinations(range(2, prime), 2):
        classes[affine_class((0, 1, x, y), prime)].append((x, y))
    return dict(classes)


def coloring_certificate(edges, prime):
    neighbors = {x: set() for x in range(2, prime)}
    for x, y in edges:
        neighbors[x].add(y)
        neighbors[y].add(x)
    color = {}
    seen_colors = {x: set() for x in neighbors}
    pending = set(neighbors)
    while pending:
        vertex = max(pending, key=lambda x: (len(seen_colors[x]), len(neighbors[x]), -x))
        chosen = next(candidate for candidate in range(prime) if candidate not in seen_colors[vertex])
        color[vertex] = chosen
        pending.remove(vertex)
        for other in neighbors[vertex] & pending:
            seen_colors[other].add(chosen)
    assert all(x in color for x in range(2, prime))
    assert all(color[x] != color[y] for x, y in edges)
    return 1 + max(color.values())


def screen_floors(rows, coefficient_edges, prime, start):
    receipts = []
    for threshold in range(7, 13):
        if perf_counter() - start > 120:
            raise TimeoutError("UNKNOWN: color certificate budget exceeded")
        blocks = (prime - 1 + threshold - 2) // (threshold - 1)
        available = 83 - 4 * (blocks - 1) - 2
        most_colors = 0
        most_edges = 0
        worst_card_class = None
        for card_class, coeff_floors in rows.items():
            edges = [edge for kind, floor in coeff_floors.items() if floor < threshold
                     for edge in coefficient_edges[kind]]
            colors = coloring_certificate(edges, prime)
            if colors > most_colors:
                most_colors = colors
                worst_card_class = card_class
            most_edges = max(most_edges, len(edges))
        receipts.append({"local_floor": threshold, "blocks": blocks,
                         "available_final_vertices": available, "max_used_colors": most_colors,
                         "worst_card_class_for_coloring": worst_card_class,
                         "largest_forbidden_graph_edge_count": most_edges,
                         "certified": most_colors < available})
    return receipts


def replay(cards, a, setting, rows, prime, groups, accepts=None, meets_condition=None):
    if accepts is None:
        accepts = lambda value: value >= setting["local_floor"]
    if meets_condition is None:
        meets_condition = lambda image: len(image) >= setting["local_floor"]
    n = len(a)
    k = setting["blocks"]
    a, weights = center_and_integrate(a, prime)
    label_blocks = [cards[i:i + 4] for i in range(0, 4 * k, 4)]
    unresolved = list(range(n))
    positions = []
    for labels in label_blocks:
        row = rows[affine_class(labels, prime)]
        anchor = tuple(unresolved[:2])
        for tail in combinations(unresolved[2:], 2):
            proposal = anchor + tail
            if accepts(row[affine_class(tuple(a[i] for i in proposal), prime)]):
                break
        else:
            raise ValueError(f"No interval-free local assignment after {anchor}")
        positions.append(proposal)
        for slot in proposal:
            unresolved.remove(slot)

    ranks = {card: rank for rank, card in enumerate(sorted(cards))}
    reference = fill_deck(n, positions, label_blocks, unresolved, cards[4 * k:])
    reference_sign = parity(tuple(ranks[card] for card in reference))
    counts = []
    for desired in (0, 1):
        # Both local signs pass the floor, so use the first block for parity.
        signs = (desired ^ reference_sign,) + (0,) * (k - 1)
        options = []
        for slots, labels, sign in zip(positions, label_blocks, signs):
            aa = tuple(a[i] for i in slots)
            ev, od = literal_images(aa, labels, groups, prime)
            assert meets_condition(ev) and meets_condition(od)
            options.append([tuple(labels[i] for i in order) for order in groups[sign]])
        witnesses, sizes = witnesses_from_sumsets(a, positions, options, prime)
        assert len(witnesses) == prime
        shift = dot(tuple(a[i] for i in unresolved), cards[4 * k:], prime)
        for value, blocks in witnesses.items():
            deck = fill_deck(n, positions, blocks, unresolved, cards[4 * k:])
            rank_deck = tuple(ranks[card] for card in deck)
            assert sorted(rank_deck) == list(range(n))
            assert parity_by_cycles(rank_deck) == desired
            moved, difference = verify_potential(a, weights, deck, prime)
            assert parity_by_cycles(tuple(ranks[card] for card in moved)) == desired
            assert difference == (shift + value) % prime
        counts.append({"deck_sign": desired, "selected_first_sign": signs[0],
                       "prefix_range_sizes": sizes, "witnesses": len(witnesses)})
    return {"frozen_sites": len(unresolved), "range_replays": counts}


def main():
    start = perf_counter()
    prime = 101
    groups = inverted_groups()
    representatives, _, _ = orbit_census(prime)
    rows = all_pair_floors(representatives, groups, prime, start)
    graphs = screen_floors(rows, edges_by_class(prime), prime, start)
    passed = [row for row in graphs if row["certified"]]
    result = {"classes": len(rows), "floor_screen": graphs}
    if passed:
        selected = min(passed, key=lambda row: (row["blocks"], -row["local_floor"]))
        prior = json.loads((RESULTS / "regroup_coefficients.json").read_text())
        forbidden = forbidden_pairs(prior["all_small_pairs"])
        stress_cards, stress_a, _ = stress_packet(prior["forbidden_class_completion_tables"], forbidden, prime)
        controls = list(zip(control_codebooks(prime), control_vectors(83, prime)))
        controls.append((stress_cards, stress_a))
        replays = [replay(cards, a, selected, rows, prime, groups) for cards, a in controls]
        result.update({"selected": selected, "physical_replays": replays})
    if perf_counter() - start > 120:
        raise TimeoutError("UNKNOWN: smaller-orbit replay budget exceeded")
    result.update({"eye_corpus_accessed": False, "runtime_seconds": round(perf_counter() - start, 6)})
    write_receipt("smaller_orbit.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "physical_replays"}))


if __name__ == "__main__":
    main()
