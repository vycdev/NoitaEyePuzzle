"""Certify sparse action-bank extension without constructing an Eye key."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
import json
from pathlib import Path
from time import perf_counter


DEGREE = 83


def tiny_matching_audit():
    report = {}
    for m in range(1, 5):
        signed_permutations = [
            ([1 << col for col in perm], sum(a > b for a, b in combinations(perm, 2)) % 2)
            for perm in permutations(range(m))
        ]
        popcounts = [bin(bits).count("1") for bits in range(1 << m)]
        hall_graphs = both_sign_graphs = 0
        for rows in product(range(1 << m), repeat=m):
            row_degrees = [popcounts[row] for row in rows]
            col_degrees = [sum(bool(row & (1 << col)) for row in rows) for col in range(m)]
            degree = min(row_degrees + col_degrees)
            if 2 * degree < m:
                continue
            signs = {
                sign for mask, sign in signed_permutations
                if all(row & one_bit for row, one_bit in zip(rows, mask))
            }
            assert signs, (m, rows)
            hall_graphs += 1
            max_forbidden = m - degree
            if m - 1 > 2 * max_forbidden:
                assert signs == {0, 1}, (m, rows)
                both_sign_graphs += 1
        report[m] = {"square_graphs_total": 1 << (m * m), "hall_threshold_graphs": hall_graphs,
                     "strict_swap_threshold_graphs": both_sign_graphs}

    boundary_matches = [perm for perm in permutations(range(3)) if all(x != perm[x] for x in range(3))]
    assert boundary_matches == [(1, 2, 0), (2, 0, 1)]
    assert all(sum(a > b for a, b in combinations(perm, 2)) % 2 == 0 for perm in boundary_matches)
    return {"counts": report, "at_equality_two_even_and_no_odd": len(boundary_matches)}


def arm(tracks):
    all_names = set.union(*(set(bank) for bank in tracks.values()))
    # One extra action, specified only existentially, reserves one more edge
    # at each state and can connect the tracks through a single full orbit.
    action_count = len(all_names) + 1
    minimum_size = DEGREE
    observed = set()
    loop_count = conflicting_classes = cross_class_collisions = 0
    for bank in tracks.values():
        used = Counter()
        for observed_moves in bank.values():
            edges = set(observed_moves)
            d = len(edges)
            minimum_size = min(minimum_size, DEGREE - d)
            conflicting_classes += len({x for x, _ in edges}) < d or len({y for _, y in edges}) < d
            loop_count += sum(x == y for x, y in edges)
            used.update(edges)
        observed.update(used)
        cross_class_collisions += sum(n > 1 for n in used.values())
    needed = 2 * action_count + 2
    spare_lower_bound = DEGREE - 1 - len(observed)
    compatible = (loop_count == conflicting_classes == cross_class_collisions == 0
                  and minimum_size >= needed and spare_lower_bound > 0)
    return {"tracks": len(tracks), "action_count_with_spare": action_count,
            "observed_loops": loop_count, "noninjective_action_classes": conflicting_classes,
            "edges_claimed_by_distinct_actions_in_one_track": cross_class_collisions,
            "minimum_residual_size": minimum_size, "required_residual_size": needed,
            "available_spare_full_cycles_lower_bound": spare_lower_bound,
            "extension_certificate_pass": compatible}


def eye_bounds(eye, sensitivity):
    (drop_sites,) = sensitivity["eye_sensitivity"]["reversible"]["minimizing_sets"]
    dropped = set(drop_sites)
    visible = defaultdict(list)
    hidden = defaultdict(lambda: defaultdict(list))
    for event in eye["letters"]:
        i = event["letter"]
        for r in event["transitions"]:
            edge = tuple(r["edge"])
            visible[(i, r["panel"] if i in dropped else None)].append(edge)
            hidden[r["panel"]][i].append(edge)
    return {"one_visible_track_after_dropping_two_links": arm({"visible": visible}),
            "two_hidden_tracks_with_all_links": arm(hidden)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("eye_receipt", type=Path)
    parser.add_argument("sensitivity_receipt", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    started = perf_counter()
    eye = json.loads(args.eye_receipt.read_text(encoding="utf-8"))
    sensitivity = json.loads(args.sensitivity_receipt.read_text(encoding="utf-8"))
    result = {"control": tiny_matching_audit(), "pair_bounds": eye_bounds(eye, sensitivity)}
    result["seconds"] = perf_counter() - started
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
