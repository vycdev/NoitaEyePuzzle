"""Prove the greedy regrouping bound with graphs of forbidden completions."""

from itertools import combinations
from random import Random
import json
from time import perf_counter

from block_images import RESULTS, inverted_groups, write_receipt
from fixed_block_parity import affine_class
from regroup_coefficients import (
    check_deck, choose_positions, forbidden_pairs,
)


def clique_profile(edges):
    vertices = {v for edge in edges for v in edge}
    max_degree = max(sum(v in edge for edge in edges) for v in vertices)
    # Any clique of size k includes k-1 other vertices adjacent to each of its vertices.
    cliques = {size: [] for size in range(2, max_degree + 2)}
    for size, complete in cliques.items():
        for candidate in combinations(sorted(vertices), size):
            if all(edge in edges for edge in combinations(candidate, 2)):
                complete.append(candidate)
    maximum = max(size for size, complete in cliques.items() if complete)
    return {
        "edges": len(edges),
        "vertices": len(vertices),
        "max_degree": max_degree,
        "max_clique": maximum,
        "clique_counts": {size: len(complete) for size, complete in cliques.items()},
        "example_max_clique": cliques[maximum][0],
    }


def graphs_from_receipt(completion_lists, forbidden, prime):
    direct = {card_class: set() for card_class in forbidden}
    for x, y in combinations(range(2, prime), 2):
        representative = affine_class((0, 1, x, y), prime)
        for card_class, coeff_classes in forbidden.items():
            if representative in coeff_classes:
                direct[card_class].add((x, y))
    replay = {}
    for row in completion_lists:
        card_class = tuple(row["card_class"])
        oriented = {(x, y) for x, neighbors in row["nonempty_completion_lists"] for y in neighbors}
        assert {(y, x) for x, y in oriented} == oriented
        replay[card_class] = {(x, y) for x, y in oriented if x < y}
    assert direct == replay
    return direct


def allocate_from_two_anchors(a, label_blocks, forbidden, prime):
    remaining = list(range(len(a)))
    positions = []
    reject_counts = []
    for labels in label_blocks:
        unusable = forbidden.get(affine_class(labels, prime), ())
        anchors = tuple(remaining[:2])
        rejected = 0
        for others in combinations(remaining[2:], 2):
            proposed = anchors + others
            if not unusable or affine_class(tuple(a[i] for i in proposed), prime) not in unusable:
                break
            rejected += 1
        else:
            raise ValueError(f"No extending position pair after {anchors}")
        positions.append(proposed)
        reject_counts.append(rejected)
        for slot in proposed:
            remaining.remove(slot)
    assert len(remaining) == 3
    return positions, remaining, reject_counts


def stress_packet(rows, forbidden, prime):
    # At the final block, all four candidate fourths will fail if the third is fixed.
    largest = max(rows, key=lambda row: row["maximum_forbidden_fourths"])
    card_class = tuple(largest["card_class"])
    t, neighbors = max(largest["nonempty_completion_lists"], key=lambda row: len(row[1]))
    assert len(neighbors) >= 4
    final_coefficients = (0, 1, t, *neighbors[:4])
    a = tuple(x for x in range(prime) if x not in final_coefficients)[:76] + final_coefficients
    pool = sorted(set(range(prime)) - set(card_class))
    for seed in range(8911, 9039):
        labels = tuple(Random(seed).sample(pool, 79))
        if all(affine_class(labels[i:i + 4], prime) not in forbidden for i in range(0, 76, 4)):
            return labels[:76] + card_class + labels[76:], a, seed
    raise ValueError("No stress packet found")


def main():
    start = perf_counter()
    prime = 101
    inputs = json.loads((RESULTS / "regroup_coefficients.json").read_text())
    forbidden = forbidden_pairs(inputs["all_small_pairs"])
    completion_lists = inputs["forbidden_class_completion_tables"]
    graphs = graphs_from_receipt(completion_lists, forbidden, prime)
    profiles = [
        {"card_class": card_class, **clique_profile(edges)}
        for card_class, edges in sorted(graphs.items())
    ]
    maximum = max(row["max_clique"] for row in profiles)
    assert maximum <= 4

    cards, a, seed = stress_packet(completion_lists, forbidden, prime)
    label_blocks = [cards[i:i + 4] for i in range(0, 80, 4)]
    try:
        choose_positions(a, label_blocks, forbidden, prime)
    except ValueError as exc:
        failed_message = str(exc)
    else:
        raise AssertionError("The fixed-third negative control should fail")
    assert failed_message == "No extending position after (76, 77, 78)"

    stress = check_deck(cards, a, forbidden, prime, inverted_groups(), allocate_from_two_anchors)
    assert stress["rejected_greedy_candidates"][-1] >= 4
    if perf_counter() - start > 120:
        raise TimeoutError("UNKNOWN: two-anchor graph budget exceeded")
    receipt = {
        "graphs": profiles,
        "direct_and_completion_list_graphs_match": True,
        "max_clique": maximum,
        "remaining_positions_required": maximum + 3,
        "passes_for_83": maximum <= 4,
        "stress_seed": seed,
        "stress_last_seven_coefficients": a[-7:],
        "three_anchor_negative_control": failed_message,
        "two_anchor_positive_control": stress,
        "eye_corpus_accessed": False,
        "runtime_seconds": round(perf_counter() - start, 6),
    }
    write_receipt("two_anchor.json", receipt)
    print(json.dumps({key: receipt[key] for key in (
        "graphs", "max_clique", "remaining_positions_required", "stress_last_seven_coefficients",
        "three_anchor_negative_control", "runtime_seconds",
    )}))


if __name__ == "__main__":
    main()
