"""Independently replay the square obstruction and exhaust one-row extensions."""

from collections import Counter
import hashlib
from itertools import combinations, permutations
import json
from time import perf_counter

from run import (CASE_NAMES, DOMAIN_SIZES, GENERATED, RESULTS, closure, invoke,
                 load_maps, planted, save, solve, topology, utc)


def positions(bits):
    while bits:
        bit = bits & -bits
        yield bit.bit_length() - 1
        bits ^= bit


def maximal_cliques(adjacency):
    """Enumerate maximal cliques by pivoted Bron–Kerbosch, no size cutoff."""
    def visit(path, pending, used):
        if not (pending | used):
            yield tuple(sorted(path))
            return
        pivot = max(positions(pending | used), key=lambda v: bin(adjacency[v] & pending).count("1"))
        for v in positions(pending & ~adjacency[pivot]):
            yield from visit(path + (v,), pending & adjacency[v], used & adjacency[v])
            pending ^= 1 << v
            used |= 1 << v

    return visit((), (1 << len(adjacency)) - 1, 0)


def test_cliques():
    vertices = range(5)
    pairs = tuple(combinations(vertices, 2))
    for mask in range(1 << len(pairs)):
        edges = {pairs[i] for i in positions(mask)}
        adjacency = [0] * len(vertices)
        for a, b in edges:
            adjacency[a] |= 1 << b
            adjacency[b] |= 1 << a
        all_cliques = [set(trial) for size in range(1, 6) for trial in combinations(vertices, size)
                       if set(combinations(trial, 2)) <= edges]
        expected = {tuple(sorted(c)) for c in all_cliques if not any(c < other for other in all_cliques)}
        actual = list(maximal_cliques(adjacency))
        assert set(actual) == expected and len(actual) == len(expected)
    return 1 << len(pairs)


def path_data(number, catalog):
    paths = [(a, b) for a in range(2 * number) for b in range(2 * number) if a // 2 != b // 2]
    graph = [0] * len(paths)
    offset = 0
    for i, (a, b) in enumerate(paths):
        for j in range(i + 1, len(paths)):
            c, d = paths[j]
            if len({a // 2, b // 2, c // 2, d // 2}) != 4:
                continue
            value = catalog[offset]
            offset += 1
            if value:
                assert value == 1
                graph[i] |= 1 << j
                graph[j] |= 1 << i
    assert offset == len(catalog)
    return paths, graph


def placed_maps(maps, choices, new=()):
    width = len(choices) // 2
    selected, pairs = [], []
    slot_choices = [(i % 2, 2 + i // 2, choice) for i, choice in enumerate(choices)]
    slot_choices += [(2 + width, 2 + j, choice) for j, choice in enumerate(new) if choice >= 0]
    ids = []
    for a, b, choice in slot_choices:
        ids.append(choice // 2)
        selected.append(maps[choice // 2])
        pairs.append((b, a) if choice % 2 else (a, b))
    assert len(set(ids)) == len(ids)
    return selected, pairs, ids


def row_replay(size, maps, anchors, cap, retain=None, degree=3):
    width = len(anchors[0]) // 2
    assert all(len(a) == 2 * width for a in anchors)
    for choices in anchors:
        mm, pp, _ = placed_maps(maps, choices)
        _, path = closure(size, width + 2, mm, pp)
        assert not path
    lines = [f"{size} {width} {len(maps)} {len(anchors)} {cap}"]
    for arrows in maps:
        lines += [str(len(arrows))] + [f"{x} {y}" for x, y in arrows]
    lines += [" ".join(map(str, choices)) for choices in anchors]
    options = (retain, str(degree)) if retain else ()
    result, = invoke("row_extend", "\n".join(lines) + "\n", cap + 60, options)
    certs = []
    for group in ("sampled_rejects", "sampled_survivors"):
        for degree, (index, new) in enumerate(result[group]):
            if index < 0:
                continue
            mm, pp, ids = placed_maps(maps, anchors[index], new)
            assert sum(c >= 0 for c in new) == degree
            _, path = closure(size, width + 3, mm, pp)
            assert bool(path) == (group == "sampled_rejects")
            if path:
                certs.append({"degree": degree, "anchor": anchors[index], "extra": new,
                              "shape": pp, "path": [(x, y, ids[i]) for x, y, i in path]})
    result["collision_certificates"] = certs
    return result


def test_rows():
    maps = (((0, 0),), ((0, 0),), ((0, 0),), ((0, 0),), ((0, 0),), ((1, 0),))
    choices = (0, 2, 4, 6)
    mm, pp, _ = placed_maps(maps, choices, (8, 10))
    _, bad = closure(2, 5, mm, pp)
    assert bad and len(bad) == 4
    direct = Counter()
    for col in range(2):
        for choice in range(8, 12):
            new = [choice, -1] if col == 0 else [-1, choice]
            mm, pp, _ = placed_maps(maps, choices, new)
            _, path = closure(2, 5, mm, pp)
            direct[(1, not path)] += 1
    for order in permutations((4, 5)):
        for f in range(2):
            for g in range(2):
                new = [2 * order[0] + f, 2 * order[1] + g]
                mm, pp, _ = placed_maps(maps, choices, new)
                _, path = closure(2, 5, mm, pp)
                direct[(2, not path)] += 1
    small = row_replay(2, maps, [choices], 2)
    for degree in (1, 2):
        assert direct[(degree, True)] == small["survived"][degree]
        assert direct[(degree, False)] == small["rejected"][degree]
    plants = {}
    for i, name in enumerate(CASE_NAMES, 1):
        left, right, edges = topology(name)
        maps, witness = planted(83, left, right, edges, DOMAIN_SIZES, 106000 + i)
        lookup = {tuple(sorted(pair)): 2 * j + int(pair[0] > pair[1])
                  for j, pair in enumerate(witness["pairs"])}
        columns = list(range(left, left + 5))
        anchor = tuple(lookup[(a, b)] for b in columns for a in (0, 1))
        actual = [lookup.get((2, b), -1) for b in columns]
        expected = sum(choice >= 0 for choice in actual)
        mm, pp, _ = placed_maps(maps, anchor, actual)
        _, path = closure(83, 8, mm, pp)
        assert not path
        got = row_replay(83, maps, [anchor], 10)
        assert got["status"] == "EXHAUSTED" and got["survived"][expected] > 0
        plants[name] = {"planted_degree": expected, "native": got}
    return {"tiny": small, "plants": plants}


def fixed_template(name, maps, anchors, cap):
    """Fallback independent fixed-graph traversal, omitting only column symmetry."""
    left, right, edges = topology(name)
    signatures = [tuple(a for a in range(2, left) if (a, b) in edges)
                  for b in range(left, left + right)]
    lines = [f"83 {len(maps)} PLACEHOLDER {cap}"]
    for arrows in maps:
        lines += [str(len(arrows))] + [f"{x} {y}" for x, y in arrows]
    counts = 0
    for anchor in anchors:
        for column_order in permutations(range(right)):
            if any(signatures[a] == signatures[b] and column_order[a] > column_order[b]
                   for a, b in combinations(range(right), 2)):
                continue
            lines += [f"{a} {b}" for a, b in edges] + [str(2 * right)]
            for c, j in enumerate(column_order, left):
                for a in range(2):
                    choice = anchor[2 * j + a]
                    b = c
                    if choice % 2:
                        a, b = b, a
                    lines.append(f"{choice // 2} {a} {b}")
            counts += 1
    lines[0] = lines[0].replace("PLACEHOLDER", str(counts))
    out, = invoke("topology_refill", "\n".join(lines) + "\n", cap + 60)
    if out["status"] == "OPEN":
        indices = {tuple(sorted(pair)): 2 * i + int(pair[0] > pair[1])
                   for i, pair in enumerate(out["pairs"])}
        out["coloring"] = solve(83, left, right, edges, maps, 5, [indices[e] for e in edges])
    return out


def main():
    start, wall = utc(), perf_counter()
    controls = {"exhaustive_clique_graphs": test_cliques(), "rows": test_rows()}
    save("replay_controls", controls)
    maps, hashes = load_maps()
    dumps = [(GENERATED / (name + ".eye_catalog")).read_bytes() for name in CASE_NAMES]
    assert all(dump == dumps[0] for dump in dumps)
    certificates = [json.loads((RESULTS / (name + ".json")).read_text()) for name in CASE_NAMES]
    assert all(c["hashes"] == hashes and c.get("independent_catalog") for c in certificates)
    paths, adjacency = path_data(len(maps), dumps[0])
    counts = Counter()
    anchors = []
    for clique in maximal_cliques(adjacency):
        counts[len(clique)] += 1
        if len(clique) >= 5:
            for slab in combinations(clique, 5):
                anchors.append(tuple(choice for i in slab for choice in paths[i]))
    anchors = sorted(set(anchors))
    assert max(counts) >= 5
    output = {"started": start, "inputs": hashes, "graph_vertices": len(paths), "graph_edges": sum(dumps[0]),
              "catalog_sha256": hashlib.sha256(dumps[0]).hexdigest(),
              "maximal_cliques_by_size": counts, "five_column_slabs": len(anchors)}
    output["rows"] = row_replay(83, maps, anchors, 60)
    maximum = max(i for i, count in enumerate(output["rows"]["survived"]) if count)
    output["max_extra_row_degree"] = maximum
    if maximum >= 4 or output["rows"]["status"] != "EXHAUSTED":
        output["fallback"] = {name: fixed_template(name, maps, anchors, 180) for name in CASE_NAMES[1:]}
    output.update({"finished": utc(), "wall_s": perf_counter() - wall})
    save("independent", output)
    (GENERATED / "slabs5.json").write_text(json.dumps(anchors) + "\n")


if __name__ == "__main__":
    main()
