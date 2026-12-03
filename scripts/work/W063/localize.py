"""Local certificates, bounded repair distances, and overlap-preserving nulls."""

import itertools
import json
import random
import time
from collections import Counter, defaultdict, deque

import blocks
import replay
from run import PASSAGES, assess, summarize


ROOT = replay.ROOT
RECEIPTS = ROOT / "results/work/W063"
ORDER = 83
SHAPE_NULL_SEED = 20261203363


def fast_witness(order, packet):
    """Decision-only propagation with equivalent unseen singleton labels folded."""
    adjacency = blocks.graph(order, packet)
    zeros = blocks.zero_candidates(order, packet)
    if not zeros:
        return None
    representatives = [z for z in zeros if adjacency[z]]
    unseen = next((z for z in zeros if not adjacency[z]), None)
    if unseen is not None:
        representatives.append(unseen)
    half = order // 2
    for z in representatives:
        for mode in blocks.modes(packet):
            classes = blocks.components(adjacency, z, mode)
            if classes is None:
                continue
            possible = 1
            for left, right in classes:
                possible = (possible << len(left)) | (possible << len(right))
            if (possible >> half) & 1:
                _, side = blocks.balance(classes, half, True)
                blocks.check_witness(order, packet, z, mode, side)
                return {"zero": z, "mode": mode, "side": sorted(side)}
    return None


def subset_results(packet):
    results = []
    for mask in range(1, 1 << len(packet)):
        indices = tuple(i for i in range(len(packet)) if (mask >> i) & 1)
        subset = tuple(packet[i] for i in indices)
        assessment = assess(ORDER, subset, want_witness=True)
        summary = summarize(ORDER, assessment, compact=True)
        results.append({
            "mask": mask,
            "passages": [PASSAGES[i] for i in indices],
            **summary,
            "witness": fast_witness(ORDER, subset) if summary["compatibility"] else None,
        })
    incompatible = {row["mask"] for row in results if not row["compatibility"]}
    compatible = {row["mask"] for row in results if row["compatibility"]}
    for row in results:
        mask = row["mask"]
        row["minimal_incompatible"] = mask in incompatible and all(
            mask & other != other for other in incompatible if other != mask
        )
        row["maximal_compatible"] = mask in compatible and all(
            mask & other != mask for other in compatible if other != mask
        )
    return results


def row_index(packet):
    return {(i, j): (x, y) for i, arrow in enumerate(packet) for j, (x, y) in enumerate(arrow)}


def omit(packet, deleted):
    return tuple(tuple(pair for j, pair in enumerate(arrow) if (i, j) not in deleted)
                 for i, arrow in enumerate(packet))


def greedy_core(packet):
    removed = set()
    indices = row_index(packet)
    for edge in indices:
        candidate = removed | {edge}
        if fast_witness(ORDER, omit(packet, candidate)) is None:
            removed = candidate
    kept = [edge for edge in indices if edge not in removed]
    core = omit(packet, removed)
    assert not summarize(ORDER, assess(ORDER, core))["compatibility"]
    restorations = []
    for edge in kept:
        reduced = omit(packet, removed | {edge})
        witness = fast_witness(ORDER, reduced)
        independent, _ = replay.solve(ORDER, reduced, want_witness=True)
        assert witness and any(count for _, count in independent.values())
        restorations.append({"removed": edge, "witness": witness})
    return {"kept": kept, "single_removals": restorations}


def forest(order, indexed, zero):
    adjacency = [[] for _ in range(order)]
    for edge, (x, y) in indexed.items():
        if x != zero and y != zero:
            adjacency[x].append((y, edge))
            adjacency[y].append((x, edge))
    paths = {zero: ()}
    components = []
    for root in range(order):
        if root in paths:
            continue
        paths[root] = ()
        queue = deque([root])
        tree = {"root": root, "labels": [root], "edges": []}
        while queue:
            x = queue.popleft()
            for y, edge in adjacency[x]:
                if y not in paths:
                    tree["labels"].append(y)
                    tree["edges"].append(edge)
                    paths[y] = paths[x] + ((edge, x, y),)
                    queue.append(y)
        components.append(tree)
    return paths, components


def insert_binary_basis(basis, value):
    for bit, row in sorted(basis.items(), reverse=True):
        if (value >> bit) & 1:
            value ^= row
    if not value:
        return False
    basis[value.bit_length() - 1] = value
    return True


def certificate(packet):
    indexed = row_index(packet)
    blocked = {}
    for edge, (x, y) in indexed.items():
        if x != y:
            blocked.setdefault(x, edge)
            blocked.setdefault(y, edge)
    certificates = []
    for zero in range(ORDER):
        if zero in blocked:
            continue
        paths, trees = forest(ORDER, indexed, zero)
        basis, walks = {}, []
        for edge, (x, y) in indexed.items():
            if x == zero or y == zero:
                continue
            walk = paths[x] + ((edge, x, y),) + tuple(
                (rev_edge, end, start) for rev_edge, start, end in reversed(paths[y])
            )
            mask = 0
            for (index, _), _, _ in walk:
                mask ^= 1 << index
            if insert_binary_basis(basis, mask):
                walks.append({"mask": mask, "walk": walk})
        largest = max(trees, key=lambda tree: len(tree["labels"]))
        certificates.append({"zero": zero, "walks": walks, "tree": largest})
    verify_certificate(indexed, blocked, certificates, len(packet))
    return {"blocked": blocked, "remaining": certificates}


def verify_certificate(indexed, blocked, certificates, n_maps):
    assert set(blocked) | {c["zero"] for c in certificates} == set(range(ORDER))
    for z, edge in blocked.items():
        assert indexed[edge].count(z) == 1
    for record in certificates:
        z = record["zero"]
        constraints = []
        for item in record["walks"]:
            walk = item["walk"]
            used = Counter()
            expected = walk[-1][2]
            for edge, x, y in walk:
                assert x == expected and z not in (x, y)
                assert indexed[edge] in ((x, y), (y, x))
                used[edge[0]] += 1
                expected = y
            assert item["mask"] == sum(1 << i for i, count in used.items() if count % 2)
            constraints.append(used)
        remaining = [
            mode for mode in itertools.product((0, 1), repeat=n_maps)
            if all(sum(mode[i] * used[i] for i in range(n_maps)) % 2 == 0
                   for used in constraints)
        ]
        assert remaining == [(0,) * n_maps]
        tree = record["tree"]
        reached = {tree["root"]}
        for edge in tree["edges"]:
            assert z not in indexed[edge]
            assert len(reached.intersection(indexed[edge])) == 1
            reached.update(indexed[edge])
        assert reached == set(tree["labels"]) and len(reached) > ORDER // 2


def rows_omissions(order, packet, rows, pair_results):
    reverse = [{pair: (i, j) for j, pair in enumerate(arrow)} for i, arrow in enumerate(packet)]
    positions = {(i, t): reverse[i][pair] for i, row in enumerate(rows) for t, pair in enumerate(row)}
    aliases = Counter(positions.values())
    counts = {}
    repairs = {}
    for distance in (1, 2):
        tested = 0
        for permutation in itertools.combinations(positions, distance):
            tested += 1
            lost = Counter(positions[cell] for cell in permutation)
            deleted = frozenset(pair for pair, count in lost.items() if count == aliases[pair])
            if deleted in pair_results:
                witness = pair_results[deleted]
                remaining = tuple(tuple(pair for t, pair in enumerate(row) if (i, t) not in permutation)
                                  for i, row in enumerate(rows))
                assert tuple(map(set, remaining)) == tuple(map(set, omit(packet, deleted)))
                blocks.check_witness(order, remaining, witness["zero"], witness["mode"], set(witness["side"]))
                repairs[permutation] = tuple(sorted(deleted))
        counts[distance] = tested
    return counts, repairs


def deletion_control():
    rows = (tuple((x, (x + 1) % 5) for x in range(5)) + ((0, 1),),)
    packet = (tuple(dict.fromkeys(rows[0])),)
    assert fast_witness(5, packet) is None
    repaired_pairs = frozenset(((0, 0), (0, 4)))
    witness = fast_witness(5, omit(packet, repaired_pairs))
    assert witness
    counts, fixes = rows_omissions(5, packet, rows, {repaired_pairs: witness})
    assert counts == {1: 6, 2: 15} and not fixes
    repair = frozenset(((0, 1), (0, 2)))
    witness = fast_witness(5, omit(packet, repair))
    _, fixes = rows_omissions(5, packet, rows, {repair: witness})
    assert fixes == {((0, 1), (0, 2)): ((0, 1), (0, 2))}


def repair_up_to_two(packet, rows):
    deletion_control()
    indexed = row_index(packet)
    repairs = {}
    tested = {}
    for distance in (1, 2):
        count = 0
        for edges in itertools.combinations(indexed, distance):
            count += 1
            dropped = frozenset(edges)
            reduced = omit(packet, dropped)
            witness = fast_witness(ORDER, reduced)
            if witness is not None:
                independent, _ = replay.solve(ORDER, reduced, want_witness=True)
                assert any(amount for _, amount in independent.values())
                repairs[dropped] = witness
        tested[distance] = count
    tested_cells, repair_cells = rows_omissions(ORDER, packet, rows, repairs)
    return {
        "pair_trials": tested,
        "pair_repairs": [{"dropped": sorted(k), **v} for k, v in repairs.items()],
        "position_trials": tested_cells,
        "position_repairs": [{"cells": k, "dropped": v} for k, v in repair_cells.items()],
    }


def shape(arrow):
    image = dict(arrow)
    targets = set(image.values())
    paths, cycles, seen = [], [], set()
    for initial in image.keys() - targets:
        x, length = initial, 0
        while x in image:
            seen.add(x)
            x, length = image[x], length + 1
        paths.append(length + 1)
    for initial in image:
        if initial in seen:
            continue
        x, length = initial, 0
        while x not in seen:
            seen.add(x)
            x, length = image[x], length + 1
        assert x == initial
        cycles.append(length)
    return sorted(paths), sorted(cycles)


def support_strata(arrow):
    source, target = set(dict(arrow)), set(dict(arrow).values())
    by_stratum = defaultdict(list)
    for x in range(ORDER):
        by_stratum[x in source, x in target].append(x)
    return tuple(by_stratum.values())


def largest_component(order, packet):
    # The out-of-alphabet sentinel leaves every genuine label in the graph.
    classes = blocks.components(blocks.graph(order, packet), order, (0,) * len(packet))
    return max(len(left) + len(right) for left, right in classes)


def structured_nulls(packet):
    rng = random.Random(SHAPE_NULL_SEED)
    records = []
    for _ in range(1023):
        candidate = shape_shuffle(packet, rng)
        checks = summarize(ORDER, assess(ORDER, candidate), compact=True)
        records.append([checks["feasible_cells"], largest_component(ORDER, candidate)])
    return {
        "seed": SHAPE_NULL_SEED,
        "records": records,
        "columns": ["feasible_cells", "largest_component"],
        "compatible_packets": sum(bool(cells) for cells, _ in records),
        "eye_largest_component": largest_component(ORDER, packet),
    }


def shape_shuffle(packet, rng):
    candidate = []
    for arrow in packet:
        groups = support_strata(arrow)
        chart = {x: y for group in groups for x, y in zip(group, rng.sample(group, len(group)))}
        mapped = tuple((chart[x], chart[y]) for x, y in arrow)
        assert {x for x, _ in mapped} == {x for x, _ in arrow}
        assert {y for _, y in mapped} == {y for _, y in arrow}
        assert shape(mapped) == shape(arrow)
        candidate.append(mapped)
    return tuple(candidate)


def main():
    started = time.perf_counter()
    primary = json.loads((RECEIPTS / "block_invariant.json").read_text())
    chart = primary["input"]["chart_in_rank_order"]
    packet, rows, _ = replay.extract(chart)
    assert primary["eye"]["rows"] == [[list(pair) for pair in row] for row in rows]
    output = {"subsets": subset_results(packet), "certificate": certificate(packet)}
    output["core"] = greedy_core(packet)
    for key, operation in (("repairs", lambda: repair_up_to_two(packet, rows)),
                           ("structured_nulls", lambda: structured_nulls(packet))):
        begin = time.perf_counter()
        output[key] = operation()
        output[key]["runtime_seconds"] = time.perf_counter() - begin
    output["runtime_seconds"] = time.perf_counter() - started
    path = RECEIPTS / "localize.json"
    path.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({
        "minimal_incompatible": [r["passages"] for r in output["subsets"] if r["minimal_incompatible"]],
        "maximal_compatible": [r["passages"] for r in output["subsets"] if r["maximal_compatible"]],
        "core_size": len(output["core"]["kept"]),
        "pair_repairs": len(output["repairs"]["pair_repairs"]),
        "position_repairs": len(output["repairs"]["position_repairs"]),
        "null_passes": output["structured_nulls"]["compatible_packets"],
        "eye_largest_component": output["structured_nulls"]["eye_largest_component"],
        "seconds": output["runtime_seconds"],
    }))


if __name__ == "__main__":
    main()
