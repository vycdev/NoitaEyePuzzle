"""Generate and verify explicit upper-bound certificates for the literal reels."""

import gzip
import hashlib
import json
from time import perf_counter

import clocks
import replay
import repertoire
import trial
from verify import powers


PROOF = trial.ROOT / "generated/work_W387/repertoire_proofs.json.gz"
CAP = 120


def build(live, target, conflicts, deadline):
    assert target > 0 and perf_counter() < deadline
    colors = []
    visits = []
    rest = live
    while rest:
        group = []
        selectable = rest
        while selectable:
            bit = selectable & -selectable
            vertex = bit.bit_length() - 1
            visits.append((vertex, len(colors) + 1))
            group.append(vertex)
            rest ^= bit
            selectable &= rest & conflicts[vertex]
        colors.append(group)

    branches = []
    for vertex, color in reversed(visits):
        if color < target:
            break
        without = live & ~(1 << vertex)
        branches.append([vertex, build(without & ~conflicts[vertex], target - 1, conflicts, deadline)])
        live = without
    remainder = [[v for v in group if live & (1 << v)] for group in colors]
    return [branches, [group for group in remainder if group]]


def graph_by_powers(setting):
    schedule = replay.schedule(*setting)
    transforms = [[powers(x, delta) for x in range(83)] for delta in schedule]
    forbidden = set()
    for first, second in zip(transforms, transforms[1:] + transforms[:1]):
        forbidden.update((x, y) for x, left in enumerate(first) for y, right in enumerate(second) if left == right)
    active = {v for v in range(83) if (v, v) not in forbidden}
    edges = {v: {u for u in active - {v} if (u, v) in forbidden or (v, u) in forbidden} for v in active}
    return active, edges


def verify(proof, live, need, neighbors, deadline):
    assert need > 0 and perf_counter() < deadline
    branches, cover = proof
    rest = live.copy()
    nodes = 1
    for v, child in branches:
        assert v in rest
        rest.remove(v)
        nodes += verify(child, rest.difference(neighbors[v]), need - 1, neighbors, deadline)

    assert len(cover) < need
    seen = set()
    for group in cover:
        clique = set(group)
        assert 0 < len(clique) == len(group) and seen.isdisjoint(clique)
        assert clique <= rest
        for v in clique:
            assert clique - {v} <= neighbors[v]
        seen.update(clique)
    assert seen == rest
    return nodes


def main():
    start = perf_counter()
    deadline = start + CAP
    prior = json.loads((clocks.OUT / "repertoire.json").read_text(encoding="utf-8"))["primary"]
    oracle = replay.cycle_tables()
    direct, _ = trial.walk_tables(oracle)
    proofs = []
    for setting, status, witness, *_ in prior:
        assert status == "exact"
        schedule = trial.direct_schedule(setting)
        pairs = repertoire.collisions(schedule, direct, oracle)
        active, conflicts = repertoire.collision_graph(83, (p for row in pairs for p in row))
        proofs.append([setting, witness, build(active, len(witness) + 1, conflicts, deadline)])
    encoded = gzip.compress(json.dumps(proofs, separators=(",", ":")).encode(), mtime=0)
    PROOF.write_bytes(encoded)

    receipts = []
    for setting, witness, proof in json.loads(gzip.decompress(PROOF.read_bytes())):
        active, edges = graph_by_powers(setting)
        palette = set(witness)
        assert len(witness) == len(palette) and palette <= active
        assert all(palette.isdisjoint(edges[v]) for v in palette)
        nodes = verify(proof, active, len(palette) + 1, edges, deadline)
        receipts.append([setting, len(palette), nodes])

    try:
        verify([[], []], {0}, 2, {0: set()}, deadline)
    except AssertionError:
        pass
    else:
        raise AssertionError("checker accepted a missing vertex")
    trial.write_json(clocks.OUT / "repertoire_proof.json", {
        "sha256": hashlib.sha256(encoded).hexdigest(), "bytes": len(encoded),
        "proof_path": str(PROOF.relative_to(trial.ROOT)), "certified": receipts,
        "wall_seconds": perf_counter() - start,
    })


if __name__ == "__main__":
    main()
