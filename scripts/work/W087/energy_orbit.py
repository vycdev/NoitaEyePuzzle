"""Certify small block products via an exact additive-energy bound."""

from collections import Counter
from itertools import combinations_with_replacement
import json
from time import perf_counter

from adaptive_parity import hadamard_image
from arbitrary_card_values import control_codebooks, literal_images, orbit_census
from block_images import RESULTS, inverted_groups, write_receipt
from range_witnesses import control_vectors
from regroup_coefficients import forbidden_pairs
from smaller_orbit import coloring_certificate, edges_by_class, replay
from two_anchor import stress_packet


def difference_energy(values, prime):
    numbers = Counter((x - y) % prime for x in values for y in values)
    return sum(count * count for count in numbers.values())


def sum_energy(values, prime):
    numbers = Counter()
    for x, y in combinations_with_replacement(sorted(values), 2):
        numbers[(x + y) % prime] += 1 if x == y else 2
    return sum(count * count for count in numbers.values())


def all_energy_caps(representatives, groups, prime, start):
    rows = {kind: {} for kind in representatives}
    both_full = 0
    energy_histogram = Counter()
    for a, b in combinations_with_replacement(representatives, 2):
        if perf_counter() - start > 120:
            raise TimeoutError("UNKNOWN: additive energy audit exceeded budget")
        images = literal_images(a, b, groups, prime)
        cap = prime**2
        if all(len(image) == 12 for image in images):
            replay_images = [hadamard_image(a, b, sign, prime) for sign in (0, 1)]
            energies = [difference_energy(image, prime) for image in images]
            assert energies == [sum_energy(image, prime) for image in replay_images]
            cap = max(energies)
            energy_histogram[cap] += 1
            both_full += 1
        rows[a][b] = cap
        rows[b][a] = cap
    assert all(len(row) == len(representatives) for row in rows.values())
    return rows, both_full, energy_histogram


def settings(prime):
    for blocks in range(4, 10):
        pairs, remainder = divmod(blocks, 2)
        # Cauchy–Davenport: 1 + pairs * (pair_floor-1) + remainder * 11.
        needed_growth = prime - 1 - remainder * 11
        pair_floor = 1 + (needed_growth + pairs - 1) // pairs
        energy_cap = (12**4 - 1) // (pair_floor - 1)
        available = 83 - 4 * (blocks - 1) - 2
        yield {
            "blocks": blocks, "pair_floor": pair_floor, "maximum_energy": energy_cap,
            "available_final_vertices": available,
            "guaranteed_sumset_size_before_field_cap": 1 + pairs * (pair_floor - 1) + remainder * 11,
        }


def screen(rows, coefficient_edges, prime, start):
    records = []
    for setting in settings(prime):
        if perf_counter() - start > 120:
            raise TimeoutError("UNKNOWN: energy graph budget exceeded")
        max_colors = 0
        largest_graph = 0
        worst_card_class = None
        for card_class, coeff_energies in rows.items():
            edges = [edge for kind, energy in coeff_energies.items()
                     if energy > setting["maximum_energy"] for edge in coefficient_edges[kind]]
            colors = coloring_certificate(edges, prime)
            if colors > max_colors:
                max_colors = colors
                worst_card_class = card_class
            largest_graph = max(largest_graph, len(edges))
        records.append({
            **setting, "maximum_colors": max_colors, "largest_graph_edges": largest_graph,
            "worst_card_class_for_coloring": worst_card_class,
            "certified": max_colors < setting["available_final_vertices"],
        })
    return records


def main():
    start = perf_counter()
    prime = 101
    groups = inverted_groups()
    representatives, _, _ = orbit_census(prime)
    rows, both_full, histogram = all_energy_caps(representatives, groups, prime, start)
    evaluated = screen(rows, edges_by_class(prime), prime, start)
    passing = [item for item in evaluated if item["certified"]]
    result = {
        "both_images_have_size_12": both_full,
        "max_parity_energy_histogram": dict(sorted(histogram.items())),
        "number_of_exact_energy_replays": 2 * both_full,
        "settings": evaluated,
    }
    if passing:
        selected = min(passing, key=lambda row: row["blocks"])
        limit = selected["maximum_energy"]
        prior = json.loads((RESULTS / "regroup_coefficients.json").read_text())
        forbidden = forbidden_pairs(prior["all_small_pairs"])
        stress_cards, stress_a, _ = stress_packet(prior["forbidden_class_completion_tables"], forbidden, prime)
        cases = list(zip(control_codebooks(prime), control_vectors(83, prime)))
        cases.append((stress_cards, stress_a))
        replays = [
            replay(cards, a, selected, rows, prime, groups, accepts=lambda energy: energy <= limit,
                   meets_condition=lambda image: len(image) == 12 and difference_energy(image, prime) <= limit)
            for cards, a in cases
        ]
        result.update({"selected": selected, "physical_replays": replays})
    if perf_counter() - start > 120:
        raise TimeoutError("UNKNOWN: additive energy audit exceeded budget")
    result.update({"eye_corpus_accessed": False, "runtime_seconds": round(perf_counter() - start, 6)})
    write_receipt("energy_orbit.json", result)
    print(json.dumps({key: result[key] for key in ("both_images_have_size_12", "settings", "runtime_seconds")}))
    if "selected" in result:
        print(json.dumps(result["selected"]))


if __name__ == "__main__":
    main()
