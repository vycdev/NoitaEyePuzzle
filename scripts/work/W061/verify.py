"""Rebuild strict conflicts and joint omission obligations from physical rows."""

import hashlib
import json
import sys
from bisect import bisect_right
from itertools import combinations
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from work.W043.verify import physical_bodies

INPUT = ROOT / "data/derived/messages.json"
OUTPUT = ROOT / "results/work/W061"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def position_faults(body, cutoff):
    positions = {}
    for offset in range(cutoff, len(body)):
        positions.setdefault(body[offset], []).append(offset)
    faults = {}
    for a, b in combinations(sorted(positions), 2):
        hits = []
        for repeated, other in ((a, b), (b, a)):
            own, partner = positions[repeated], positions[other]
            for left, right in zip(own, own[1:]):
                after = bisect_right(partner, left)
                if after == len(partner) or partner[after] > right:
                    hits.append((left, right, other))
        if hits:
            faults[(a, b)] = sorted(hits)
    return faults


def guarded_pairs(body, cutoff, pools):
    present = set(body[cutoff:])
    return [set(pair) for pool in pools for pair in combinations(pool, 2) if set(pair) <= present]


def literal_pass(body, cutoff, pairs, insertion):
    if insertion is not None:
        label, gap = insertion
        assert cutoff <= gap <= len(body)
        body = body[:gap] + [label] + body[gap:]
    for pair in pairs:
        filtered = [label for label in body[cutoff:] if label in pair]
        if any(a == b for a, b in zip(filtered, filtered[1:])):
            return False
    return True


def verify_coloring(body, cutoff, labels, pools, faults, recorded):
    pairs = [pair for pool in pools for pair in combinations(sorted(pool), 2)]
    obligations = [(pair, faults[pair]) for pair in pairs if pair in faults]
    required = [
        {(label, gap) for gap in range(left + 1, right + 1)}
        for _, hits in obligations if len(hits) == 1
        for left, right, label in hits
    ]
    impossible = sum(len(hits) > 1 for _, hits in obligations)
    if impossible:
        options = set()
    elif required:
        options = set.intersection(*required)
    else:
        options = {None} | {
            (label, gap) for label in labels for gap in range(cutoff, len(body) + 1)
        }
    valid_pairs = guarded_pairs(body, cutoff, pools)
    literal = sum(literal_pass(body, cutoff, valid_pairs, option) for option in options)
    assert recorded["faulty_pairs"] == len(obligations)
    assert recorded["pairs_with_multiple_faults"] == impossible
    assert recorded["implication_options"] == len(options)
    assert recorded["literal_options"] == literal
    example = recorded["minimal_implication_conflict"]
    if not options:
        assert example
        choices = []
        for pair, hits in example:
            assert tuple(pair) in pairs
            assert faults[tuple(pair)] == list(map(tuple, hits))
            if len(hits) == 1:
                left, right, label = hits[0]
                choices.append({(label, g) for g in range(left + 1, right + 1)})
            else:
                choices.append(set())
        assert not set.intersection(*choices)
        if len(choices) == 2:
            assert all(choices)
    else:
        assert example is None


def main():
    start = perf_counter()
    source = INPUT.read_bytes()
    eye_raw = (OUTPUT / "eye.json").read_bytes()
    eye = json.loads(eye_raw)
    bodies, physical = physical_bodies(source)
    cutoff = eye["cutoff"]
    assert cutoff == 24 and eye["pool_limit"] == 30
    assert [digest(bytes(body)) for body in bodies] == eye["body_sha256"]
    labels = sorted({label for body in bodies for label in body})
    assert labels == list(range(83))
    faults = [position_faults(body, cutoff) for body in bodies]
    strict_edges = set().union(*faults)
    assert strict_edges == set(map(tuple, eye["strict_edge_pairs"]))
    assert len(strict_edges) == eye["strict_edges"]
    old_pools = eye["saved_pools"]
    assert sorted(label for pool in old_pools for label in pool) == labels
    assert len(old_pools) == 22
    for body, table, record in zip(bodies, faults, eye["saved_coloring_audit"]):
        verify_coloring(body, cutoff, labels, old_pools, table, record)

    clique = eye["clique"]
    assert sorted(set(clique)) == clique and set(clique) <= set(labels)
    seen = set()
    cutoff_checks = 0
    for edge in eye["clique_edges"]:
        pair = tuple(edge["pair"])
        assert pair not in seen
        seen.add(pair)
        body_index, left, right, partner = [edge[key] for key in ("body", "left", "right", "partner")]
        body = bodies[body_index]
        assert cutoff <= left < right < len(body) and cutoff <= partner < len(body)
        assert body[left] == body[right] and set((body[left], body[partner])) == set(pair)
        assert not set(body[left + 1:right]).intersection(pair)
        assert (left, right, body[partner]) in faults[body_index][pair]
        for earlier in range(cutoff + 1):
            filtered = [(i, label) for i, label in enumerate(body) if i >= earlier and label in pair]
            assert (partner, body[partner]) in filtered
            i = filtered.index((left, body[left]))
            assert filtered[i + 1] == (right, body[right])
            cutoff_checks += 1
    assert seen == set(combinations(clique, 2))
    # Each pool contributes at most one clique member that was never inserted.
    pool_bound = len(clique) - len(bodies)
    searches = eye["feasibility_searches"]
    if searches and searches[-1]["status"] == "root_infeasible":
        result = searches[-1]
        assert result["pool_lower_bound"] == pool_bound > eye["pool_limit"]
    if eye["witness"] is not None:
        pools = eye["witness"]["pools"]
        assert len(pools) <= eye["pool_limit"]
        assert sorted(label for pool in pools for label in pool) == labels
        for body, insertion in zip(bodies, eye["witness"]["insertions"]):
            assert literal_pass(body, cutoff, guarded_pairs(body, cutoff, pools), insertion)

    example = eye["clique_edges"][0]
    example_triangles = physical[example["body"]]
    examples = [{
        "body": eye["body_names"][example["body"]], "certificate": example,
        "triangles": {str(example[role]): example_triangles[example[role]] for role in ("left", "right", "partner")},
    }]
    for index, row in enumerate(eye["saved_coloring_audit"]):
        conflict = row["minimal_implication_conflict"]
        if conflict:
            offsets = {
                endpoint for _, hits in conflict for left, right, _ in hits for endpoint in (left, right)
            }
            examples.append({
                "body": eye["body_names"][index], "saved_coloring_conflict": conflict,
                "triangles": {str(offset): physical[index][offset] for offset in sorted(offsets)},
            })
            break
    with (OUTPUT / "verification.json").open("x", encoding="utf-8") as handle:
        json.dump({
            "status": "pass", "physical_input_sha256": digest(source), "eye_receipt_sha256": digest(eye_raw),
            "physical_triangles_rebuilt": sum(map(len, bodies)) + len(bodies),
            "body_cells_compared": sum(map(len, bodies)), "strict_pairs_compared": len(list(combinations(labels, 2))),
            "strict_edges": len(strict_edges), "coloring_bodies_audited": len(bodies),
            "clique_edges_verified": len(seen), "clique_cutoff_checks": cutoff_checks,
            "pool_lower_bound": pool_bound, "examples": examples, "wall_seconds": perf_counter() - start,
        }, handle, indent=2)
        handle.write("\n")
    print(f"Verified {len(seen)} physical clique edges across {cutoff + 1} cutoffs")


if __name__ == "__main__":
    main()
