"""Verify retained-body certificates from physical rows."""

import json
from itertools import combinations
from time import perf_counter, process_time

import cover
import packing
import screen
import verify

CPU_CAP = 40
PER_EXACT_TARGET = 0.1


def complement_check(strict_edges, labels, size, deadline):
    remaining = cover.label_mask(labels)
    conflicts = {label: remaining ^ (1 << label) for label in labels}
    for a, b in strict_edges:
        conflicts[a] ^= 1 << b
        conflicts[b] ^= 1 << a
    states = {}

    def has_independent_set(candidates, needed):
        if process_time() >= deadline:
            raise TimeoutError
        if needed == 0:
            return True
        if packing.population(candidates) < needed:
            return False
        key = candidates, needed
        if key in states:
            return states[key]

        # A disjoint clique cover in the complement bounds an independent set.
        uncovered = candidates
        cover_size = 0
        while uncovered and cover_size < needed:
            cover_size += 1
            joined = uncovered
            while joined:
                v = joined.bit_length() - 1
                uncovered ^= 1 << v
                joined &= conflicts[v]
        if not uncovered and cover_size < needed:
            return False

        v = max(cover.bits(candidates), key=lambda label: packing.population(conflicts[label] & candidates))
        rest = candidates ^ (1 << v)
        found = has_independent_set(rest & ~conflicts[v], needed - 1) or has_independent_set(rest, needed)
        states[key] = found
        return found

    try:
        exists = has_independent_set(remaining, size)
    except TimeoutError:
        return "capped"
    return "positive" if exists else "exhausted"


def main():
    wall_start, cpu_start = perf_counter(), process_time()
    deadline = cpu_start + CPU_CAP
    eye = json.loads((screen.OUTPUT / "eye.json").read_text())
    primary = json.loads((screen.OUTPUT / "subsets.json").read_text())
    bodies, physical = verify.physical_bodies(verify.INPUT.read_bytes())
    assert [verify.digest(bytes(body)) for body in bodies] == eye["body_sha256"]
    assert eye["body_names"] == primary["body_names"]
    cutoff = primary["cutoff"]
    body_faults = [verify.position_faults(body, cutoff) for body in bodies]
    labels = screen.LABELS
    counts = {
        size: {"clique": 0, "coloring": 0, "independent_negative": 0, "unresolved": 0}
        for size in range(1, len(bodies) + 1)
    }

    first_positive = None
    exact_replayed = 0
    direct_cutsets = []
    checked_clique_edges = 0
    checked_coloring_edges = 0
    expected_subsets = [
        subset for size in counts for subset in combinations(range(len(bodies)), size)
    ]
    assert [tuple(row["retained"]) for row in primary["outcomes"]] == expected_subsets
    for row in primary["outcomes"]:
        retained = row["retained"]
        size = len(retained)
        threshold = row["target_size"]
        assert threshold == 31 + size
        combined = set().union(*(body_faults[i] for i in retained))
        status = row["status"]
        if status == "clique":
            clique = row["clique"]
            assert sorted(set(clique)) == clique and len(clique) >= threshold
            witness = []
            for pair in combinations(clique, 2):
                body_index = next(i for i in retained if pair in body_faults[i])
                body = bodies[body_index]
                left, right, missing = body_faults[body_index][pair][0]
                partner = body.index(missing, cutoff)
                assert cutoff <= left < right < len(body)
                assert body[left] == body[right] and set((body[left], body[partner])) == set(pair)
                assert not set(pair).intersection(body[left + 1:right])
                checked_clique_edges += 1
                if first_positive is None:
                    witness.append([*pair, body_index, left, right, partner])
            if first_positive is None:
                a, b, i, left, right, partner = witness[0]
                first_positive = {
                    "retained": retained, "clique": clique, "preceding_clique_edges": witness,
                    "first_physical_pair": [a, b],
                    "first_physical_triangles": {str(k): physical[i][k] for k in (left, right, partner)},
                }
            direct_cutsets.append(frozenset(retained))
        elif status == "coloring":
            colors = row["colors"]
            assert len(colors) == len(labels) and 1 <= len(set(colors)) < threshold
            assert all(colors[a] != colors[b] for a, b in combined)
            checked_coloring_edges += len(combined)
        elif status == "exhausted" and process_time() < deadline:
            result = complement_check(combined, labels, threshold, min(deadline, process_time() + PER_EXACT_TARGET))
            assert result != "positive"
            exact_replayed += 1
            status = "independent_negative" if result == "exhausted" else "unresolved"
        else:
            status = "unresolved"
        counts[size][status] += 1
    minimum_size = None
    if first_positive:
        size = len(first_positive["retained"])
        if not any(counts[b]["unresolved"] for b in range(1, size)):
            minimum_size = size
    inherited = dict.fromkeys(counts, 0)
    for subset in expected_subsets:
        if any(positive <= set(subset) for positive in direct_cutsets):
            inherited[len(subset)] += 1
    screen.write_receipt("subset_verification.json", {
        "counts_by_body_count": counts,
        "verified_direct_plus_inherited": inherited,
        "minimum_clique_certificate_bodies": minimum_size,
        "first_positive_subset": first_positive,
        "clique_edges_checked": checked_clique_edges, "coloring_edges_checked": checked_coloring_edges,
        "independent_exact_replays": exact_replayed,
        "wall_seconds": perf_counter() - wall_start, "cpu_seconds": process_time() - cpu_start,
    })
    print(f"Verified {len(direct_cutsets)} direct retained-body exclusions")


if __name__ == "__main__":
    main()
