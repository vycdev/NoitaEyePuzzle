"""Measure the known observation graph independently of the SAT search."""
from types import SimpleNamespace

import numpy as np

from cf1583_worker import prefix_packet
from cl1466_engine import load_case
from fm1577_common import read
from fm1577_encoding import opening_root
from fp1602_runtime import OUT, WORK, checkpoint
from w4r1482_paths import prefix_graph, reachability


def graph_counts(tag):
    packet = prefix_packet(read(WORK / "inputs" / f"{tag}.json"))
    path = WORK / "inputs" / f"{tag}-prefix.json"
    assert read(path) == packet
    case = load_case(path)
    root = opening_root(case, "W4")
    assert root["status"] == "ROOT_COMPLETE"
    domains = root["root_domains"]
    n, a = case.n, case.a
    paths = [[tuple(line[:t]) for t in range(len(line)+1)] for line in case.ciphertext]
    pool = SimpleNamespace(case=case, readers=case.readers, n=n, paths=paths)
    nodes, edges, anchors, _, two_step = prefix_graph(pool, domains[a*n:])
    limits = np.asarray(domains[a*n:], dtype=np.uint64).reshape(-1, n)
    positions = (limits[:, None, :] & (np.uint64(1) << np.arange(n, dtype=np.uint64))[None, :, None]) != 0
    for node, glyph, slot in anchors:
        positions[node, glyph] &= np.arange(n) == slot
        positions[node, :, slot] &= np.arange(n) == glyph
    m = np.asarray(domains[:a*n], dtype=np.uint64).reshape(a, n)
    arcs = (m[:, None, :] & (np.uint64(1) << np.arange(n, dtype=np.uint64))[None, :, None]) != 0
    reachable_positions, reachable_arcs, rounds = reachability(positions, arcs, edges)
    default_sources = (np.arange(n)+1) % n
    return dict(tag=tag, unique_state_nodes=len(nodes), known_moves=len(edges), anchored_observations=len(anchors),
                two_step_return_anchors=len(two_step), opening_arc_count=int(arcs.sum()),
                reachability_arc_count=int(reachable_arcs.sum()),
                reachability_forced_off_diagonals=int((~reachable_arcs[:, default_sources, np.arange(n)]).sum()),
                reachable_position_count=int(reachable_positions.sum()), reachability_rounds=rounds)


def stage2_setup():
    stage1 = read(OUT / "STAGE1.json")
    checkpoint("STAGE2_START", status="RUNNING")
    assert len(stage1["rows"]) == 4
    diagnostics = [graph_counts(row["tag"]) for row in stage1["rows"]]
    checkpoint("OBSERVATION_GRAPH", status="COMPLETE", rows=diagnostics)


if __name__ == "__main__":
    stage2_setup()
