"""Replay a recombined cover and the exact strict graph color bracket."""

import json
from itertools import combinations
from time import perf_counter, process_time

import screen
import verify


def physical_dsatur(edges, labels):
    neighbors = dict.fromkeys(labels, frozenset())
    for label in labels:
        neighbors[label] = {b if a == label else a for a, b in edges if label in (a, b)}
    colors = {}
    vertices = set(labels)
    while vertices:
        scores = {
            label: {colors[neighbor] for neighbor in neighbors[label] if neighbor in colors}
            for label in vertices
        }
        selected = min(vertices, key=lambda label: (-len(scores[label]), -len(neighbors[label]), label))
        free = set(range(1, len(labels) + 1)) - scores[selected]
        colors[selected] = min(free)
        vertices.remove(selected)
    assert all(colors[a] != colors[b] for a, b in edges)
    return colors


def main():
    wall_start, cpu_start = perf_counter(), process_time()
    eye = json.loads((screen.OUTPUT / "eye.json").read_text())
    full = json.loads((screen.OUTPUT / "full_cover.json").read_text())
    guarded = json.loads((screen.OUTPUT / "neighborhood.json").read_text())
    bodies, physical = verify.physical_bodies(verify.INPUT.read_bytes())
    assert [verify.digest(bytes(body)) for body in bodies] == eye["body_sha256"]
    cutoff = eye["cutoff"]
    pools = guarded["witness"]["pools"]
    assert sorted(label for pool in pools for label in pool) == list(screen.LABELS)
    assert len(pools) == guarded["upper_bound"] <= full["upper_bound"]
    insertions = guarded["witness"]["insertions"]
    assert len(insertions) == len(bodies)
    guarded_counts = []
    for body, insertion in zip(bodies, insertions):
        assert insertion is None or insertion[0] in screen.LABELS
        pairs = verify.guarded_pairs(body, cutoff, pools)
        assert verify.literal_pass(body, cutoff, pairs, insertion)
        guarded_counts.append(len(pairs))

    strict_edges = set().union(*(verify.position_faults(body, cutoff) for body in bodies))
    colors = physical_dsatur(strict_edges, screen.LABELS)
    clique = full["clique_library"][0]
    assert all(pair in strict_edges for pair in combinations(clique, 2))
    color_count = len(set(colors.values()))
    assert color_count == full["strict_dsatur_upper"]
    result = {
        "guarded_upper_bound": len(pools), "guarded_pairs_replayed_by_body": guarded_counts,
        "upper_body_omissions": sum(insertion is not None for insertion in insertions),
        "strict_clique_lower": len(clique), "strict_color_upper": color_count,
        "strict_coloring": colors, "strict_edges_verified": len(strict_edges),
        "physical_triangles_rebuilt": sum(map(len, physical)) + len(bodies),
        "wall_seconds": perf_counter() - wall_start, "cpu_seconds": process_time() - cpu_start,
    }
    screen.write_receipt("neighborhood_verification.json", result)
    print(f"Verified the {len(pools)}-pool guarded witness and strict graph bracket {len(clique)}–{color_count}")


if __name__ == "__main__":
    main()
