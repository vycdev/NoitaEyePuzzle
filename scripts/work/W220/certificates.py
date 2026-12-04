"""Independent walking, finite-oracle and omission-coverage checks."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product


def omission_menu(n, limit):
    for k in range(limit + 1):
        yield from combinations(range(n), k)


def mask_for(indices):
    return sum(1 << i for i in indices)


def validate_chart(packet, omitted, witness):
    chart = witness["chart"]
    params = witness["params"]
    assert sorted(chart) == list(range(packet.p))
    assert set(params) == set(packet.physical)
    positions = interior = 0
    by_arrow = packet.by_arrow
    for passage, rows in packet.physical.items():
        a, b = params[passage]
        assert 1 <= a < packet.p and 0 <= b < packet.p
        for offset, (x, y) in enumerate(rows):
            j = by_arrow[passage, x, y]
            if j not in omitted:
                assert (a * chart[x] + b - chart[y]) % packet.p == 0
                positions += 1
                interior += 2 <= offset < len(rows) - 2
    return {"positions": positions, "interior_positions": interior,
            "boundary_only": set(omitted) <= packet.boundary}


def path(packet, available, word, start):
    """Walk physical rows, returning offsets used rather than an action table."""
    node = start
    seen = set()
    for signed in word:
        passage = abs(signed)
        found = set()
        for x, y in packet.physical[passage]:
            number = packet.by_arrow[passage, x, y]
            if number in available and (x if signed > 0 else y) == node:
                found.add((y if signed > 0 else x, number))
        assert len(found) == 1, (word, start, node, available, found)
        node, number = found.pop()
        seen.add(number)
    return node, seen


@lru_cache(maxsize=None)
def actual_cycle_inventories(p, translations):
    outcomes = set()
    for a in range(1, 2 if translations else p):
        for b in range(p):
            unseen = set(range(p))
            lengths = []
            while unseen:
                start = unseen.pop()
                x, size = (a * start + b) % p, 1
                while x != start:
                    unseen.remove(x)
                    x = (a * x + b) % p
                    size += 1
                lengths.append(size)
            outcomes.add(tuple(sorted(lengths)))
    return outcomes


def partial_orbits(image):
    indegree = {x: 0 for x in set(image) | set(image.values())}
    for y in image.values():
        indegree[y] += 1
    assert max(indegree.values(), default=0) <= 1
    open_lengths = []
    remaining = set(indegree)
    for start in sorted(x for x in indegree if indegree[x] == 0):
        length, x = 1, start
        while x in image:
            remaining.remove(x)
            x = image[x]
            length += 1
        remaining.remove(x)
        open_lengths.append(length)
    closed = []
    while remaining:
        start = remaining.pop()
        x, length = image[start], 1
        while x != start:
            remaining.remove(x)
            x = image[x]
            length += 1
        closed.append(length)
    return closed, open_lengths


def replay_core(packet, proof, native, composition=False):
    available = set(proof["core"])
    assert len(available) == len(proof["core"]) > 0
    kind = proof["kind"]
    if kind == "clash":
        (i, a, b), (j, c, d) = [packet.types[k] for k in available]
        assert i == j and ((a == c) != (b == d))
        return
    if kind == "joint":
        evidence = proof["native"]
        assert evidence["status"] == "X"
        assert sum(evidence["counts"]) == (packet.p - 1) ** len(packet.physical)
        assert not any(evidence["counts"][i] for i in (3, 5))
        if evidence["counts"][0]:
            # Independently enumerate fully observed triangles by following
            # actual physical rows, then replay both affine agreements.
            maps = {i: {} for i in (8, 10, 14)}
            for k in available:
                i, a, b = packet.types[k]
                if i in maps:
                    maps[i][a] = b
            agreements = [x for x, y in maps[8].items()
                          if y in maps[14] and maps[10].get(x) == maps[14][y]]
            assert len(agreements) >= 2
            for x in agreements[:2]:
                assert path(packet, available, (8, 14), x)[0] == path(
                    packet, available, (10,), x)[0]
            assert evidence["counts"][0] == (packet.p - 1) ** 4 - (packet.p - 1) ** 3
        assert native is not None
        return
    words = proof["words"]
    starts = proof["starts"]
    assert len(starts) == len(set(starts))
    outputs = []
    footprint = set()
    signatures = []
    for word in words:
        image = []
        signature = Counter()
        for move in word:
            signature[abs(move)] += 1 if move > 0 else -1
        if composition:
            signatures.append((signature[8] + signature[10],
                               signature[14] + signature[10], signature[17]))
        else:
            signatures.append(tuple(signature[i] for i in packet.physical))
        for start in starts:
            end, used = path(packet, available, word, start)
            footprint.update(used)
            image.append(end)
        outputs.append(image)
    assert footprint == available
    if kind == "compare":
        a, b = outputs
        assert len(starts) == (2 if signatures[0] == signatures[1] else 3)
        assert a[:-1] == b[:-1] and a[-1] != b[-1]
    else:
        assert kind == "cycle" and len(words) == 1
        closed, open_paths = partial_orbits(dict(zip(starts, outputs[0])))
        for inventory in actual_cycle_inventories(packet.p, not any(signatures[0])):
            unused = list(inventory)
            for size in closed:
                if size not in unused:
                    break
                unused.remove(size)
            else:
                assert open_paths and max(open_paths) > max(unused, default=0)


def verify_tree(packet, data, depth, native):
    proofs, nodes = data["proofs"], data["nodes"]
    for proof in proofs:
        replay_core(packet, proof, native)
    assert () in nodes
    visited = set()

    def visit(omitted):
        if omitted in visited:
            return
        visited.add(omitted)
        node = nodes[omitted]
        if "witness" in node:
            assert validate_chart(packet, set(omitted), node["witness"]) == node["replay"]
        elif "proof" in node:
            core = set(proofs[node["proof"]]["core"])
            assert core.isdisjoint(omitted)
            expected = ({tuple(sorted(set(omitted) | {i})) for i in core}
                        if len(omitted) < depth else set())
            actual = {tuple(child) for child in node["children"]}
            assert actual == expected and len(actual) == len(node["children"])
            for child in actual:
                visit(child)
        else:
            assert node["status"] == "unknown"

    visit(())
    assert visited == set(nodes)


def exhaustive_coverage(packet, data, depth, deadline=lambda: None):
    """Enumerate the literal menu independently of the search tree."""
    exclusions = [mask_for(proof["core"]) for proof in data["proofs"]]
    witnesses = [(mask_for(omitted), len(omitted)) for omitted, node in data["nodes"].items()
                 if "witness" in node]
    counts = [Counter() for _ in range(depth + 1)]
    winners = []
    for index, choice in enumerate(omission_menu(len(packet.types), depth)):
        if index % 1024 == 0:
            deadline()
        omitted = mask_for(choice)
        sat = any(omitted & kept == kept for kept, _ in witnesses)
        unsat = any(not omitted & needed for needed in exclusions)
        assert not (sat and unsat)
        verdict = "witness" if sat else "excluded" if unsat else "unknown"
        counts[len(choice)][verdict] += 1
        if sat:
            winners.append(choice)
    return counts, winners


def tiny_oracle(packet, limit):
    """Enumerate all charts and affine maps, combining exact per-map omissions."""
    assert packet.p == 5
    proofs = {}
    indices = [[(j, x, y) for j, (i, x, y) in enumerate(packet.types) if i == map_id]
               for map_id in packet.physical]
    params = tuple(product(range(1, 5), range(5)))
    for chart in permutations(range(5)):
        choices = []
        for edges in indices:
            map_masks = {}
            for a, b in params:
                key = mask_for(j for j, x, y in edges if (a * chart[x] + b) % 5 != chart[y])
                if bin(key).count("1") <= limit:
                    map_masks[key] = (a, b)
            minimal = [key for key in map_masks
                       if not any(other != key and key & other == other for other in map_masks)]
            choices.append(tuple((key, map_masks[key]) for key in minimal))
        for options in product(*choices):
            key = sum(mask for mask, _ in options)
            if bin(key).count("1") <= limit and key not in proofs:
                proofs[key] = {"chart": chart,
                               "params": dict(zip(packet.physical, [pair for _, pair in options]))}
    return proofs
