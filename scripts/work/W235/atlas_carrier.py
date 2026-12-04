"""Plant mixed excerpts while enforcing equality isomorphism across the entire atlas."""

from collections import Counter, defaultdict, deque
from itertools import combinations
from time import perf_counter

import crib
import full_history
import residue_power as power
from scripts.work.W235 import replay
from scripts.work.W221 import audit as physical_audit

CAP = 256
PREFIX = 24


def pairs(values):
    return combinations(values, 2)


def key(a, b):
    return (min(a, b), max(a, b))


def geometry(rows, bodies):
    position = {}
    cursor = 0
    for panel, body in bodies.items():
        position[panel] = tuple(range(cursor, cursor + len(body)))
        cursor += len(body)
    cores = {row.identifier: tuple(position[panel][start:start + row.width] for panel, start in row.legs)
             for row in rows}
    constraints = tuple((left, right) for a, b in cores.values()
                        for left, right in zip(pairs(a), pairs(b)))
    transfers = defaultdict(set)
    for left, right in constraints:
        transfers[left].add(right)
        transfers[right].add(left)
    adjacent = {(a, b): "adjacent" for group in position.values() for a, b in zip(group, group[1:])}
    stable = {index: glyph for panel, body in bodies.items()
              for index, glyph in zip(position[panel][:PREFIX], body[:PREFIX])}
    index = tuple((panel, t) for panel, body in bodies.items() for t in range(len(body)))
    return position, cores, constraints, transfers, adjacent, stable, index


def constrain(group, equal, unequal, reason):
    for (a, x), (b, y) in pairs(group):
        if x == y:
            equal.add(key(a, b))
        else:
            unequal[key(a, b)] = reason


def seed(selected, typed, positions, cores, adjacent, eyes, retain):
    equal, unequal = set(), dict(adjacent)
    selected_rows = {row.identifier for row, *_ in selected}
    for _, _, order, legs in selected:
        for (panel, anchor), v in zip(legs, order):
            assert anchor + min(typed[v]) >= PREFIX
            group = [(positions[panel][anchor + r], tag) for r, tag in typed[v].items()]
            constrain(group, equal, unequal, "different_plant_types")
    if retain:
        for identifier, registered in cores.items():
            if identifier in selected_rows:
                continue
            for leg in registered:
                constrain([(node, eyes[node]) for node in leg], equal, unequal, "retained_classes")
    return equal, unequal


def close(size, equal, constraints):
    parent = list(range(size))

    def find(index):
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    def merge(a, b):
        a, b = find(a), find(b)
        if a == b:
            return False
        parent[max(a, b)] = min(a, b)
        return True

    for a, b in equal:
        merge(a, b)
    rounds = 0
    changed = True
    while changed:
        changed = False
        rounds += 1
        for (a, b), (c, d) in constraints:
            if find(a) == find(b):
                changed |= merge(c, d)
            if find(c) == find(d):
                changed |= merge(a, b)
    return tuple(map(find, range(size))), rounds


def close_by_transfers(size, equal, transfers):
    owner = list(range(size))
    components = {i: [i] for i in owner}
    pending = deque(sorted(equal))
    while pending:
        a, b = pending.popleft()
        a, b = key(owner[a], owner[b])
        if a == b:
            continue
        old_a, old_b = components[a], components.pop(b)
        for x in old_a:
            for y in old_b:
                pending.extend(transfers.get(key(x, y), ()))
        for moved in old_b:
            owner[moved] = a
        old_a.extend(old_b)
    return tuple(owner)


def greedy_names(classes, constraints, unequal, stable):
    neighbors = {component: set() for component in classes}
    core_pairs = {pair for sides in constraints for pair in sides}
    for a, b in core_pairs | unequal.keys():
        a, b = classes[a], classes[b]
        if a != b:
            neighbors[a].add(b)
            neighbors[b].add(a)
    names = {}
    for node, glyph in stable.items():
        assert names.setdefault(classes[node], glyph) == glyph
    for node in sorted(neighbors, key=lambda a: (-len(neighbors[a]), a)):
        if node in names:
            continue
        used = {names[other] for other in neighbors[node] if other in names}
        name = next((glyph for glyph in range(83) if glyph not in used), None)
        if name is None:
            return None
        names[node] = name
    assert all(names[node] != names[other] for node, adjacent in neighbors.items() for other in adjacent)
    return tuple(names[component] for component in classes)


def planted_sites(sources, rows, lengths, typed):
    branches = full_history.candidate_sites(sources, rows, lengths)
    supported, _ = full_history.supported_geometry(typed, branches)
    expanded = []
    for row, offset, _, legs in supported:
        for order in ("AB", "BA"):
            if all(0 <= anchor + sources[v].start <= anchor + sources[v].stop <= lengths[panel]
                   for (panel, anchor), v in zip(legs, order)):
                expanded.append((row, offset, order, legs))
    return expanded


def descriptor(selected):
    return tuple((row.identifier, offset, order) for row, offset, order, _ in selected)


def all_disjoint(sites, n, first):
    out = [group for group in combinations(sites, n)
           if len({panel for _, _, _, legs in group for panel, _ in legs}) == 2 * n]
    search = tuple(first)
    if len(search) == n:
        idx = next(i for i, group in enumerate(out) if descriptor(group) == search)
        out.insert(0, out.pop(idx))
    return out


def readout(sources, words, table, typed, selected, new, geom, eyes, rows, retain):
    positions, cores, _, _, _, stable, _ = geom
    assert all(new[node] == old for node, old in stable.items())
    generated = {panel: tuple(new[node] for node in indices) for panel, indices in positions.items()}
    assert all(crib.no_doubles(body) for body in generated.values())
    assert all(len(generated[panel]) == len(indices) for panel, indices in positions.items())
    selected_ids = {row.identifier for row, *_ in selected}
    shape_changes = []
    for identifier, slices in cores.items():
        a, b = (tuple(new[node] for node in nodes) for nodes in slices)
        assert power.canonical(a) == power.canonical(b)
        kernels = [replay.equality_pairs(dict(enumerate(t))) for t in (a, b)]
        assert kernels[0] == kernels[1]
        old = [replay.equality_pairs(dict(enumerate(eyes[node] for node in leg))) for leg in slices]
        if retain and identifier not in selected_ids:
            assert kernels == old
        if kernels != old:
            shape_changes.append(identifier)
    for _, _, order, legs in selected:
        for leg, v in zip(legs, order):
            full_history.literal_audit(table, sources, typed, leg, v, generated)
    observed = full_history.score(sources, words, full_history.masked(sources, typed),
                                  tuple(crib.prior.sites(rows)), generated)
    assert set(descriptor(selected)) <= set(observed["qualified"])
    return dict(observed=observed, changed_shapes=shape_changes, bodies=generated)


def attempt(sources, words, table, typed, selected, geom, eye_glyphs, rows, retain):
    positions, cores, constraints, transfers, adjacent, stable, index = geom
    equal, unequal = seed(selected, typed, positions, cores, adjacent, eye_glyphs, retain)
    classes, rounds = close(len(index), equal, constraints)
    assert classes == close_by_transfers(len(index), equal, transfers)
    assert all((classes[a] == classes[b]) == (classes[c] == classes[d])
               for (a, b), (c, d) in constraints)
    conflict = next(((a, b, rule) for (a, b), rule in unequal.items() if classes[a] == classes[b]), None)
    if conflict is not None:
        a, b, reason = conflict
        assert index[a][0] == index[b][0]
        return dict(status=reason, conflict=(index[a], index[b]), rounds=rounds)
    new = greedy_names(classes, constraints, unequal, stable)
    if new is None:
        return dict(status="colouring_unknown", rounds=rounds)
    packet = readout(sources, words, table, typed, selected, new, geom, eye_glyphs, rows, retain)
    return dict(status="witness", rounds=rounds, **packet)


def run_arm(sources, words, typed, geom, eye_glyphs, captured, eligible, rows, retain):
    levels = {}
    for size in (3, 2):
        selected = tuple(map(tuple, captured["expected"]))
        options = all_disjoint(eligible, size, selected)
        cases = []
        for group in options[:CAP]:
            result = attempt(sources, words, captured["table"], typed, group, geom, eye_glyphs, rows, retain)
            cases.append(dict(selected=descriptor(group), **result))
            if result["status"] == "witness":
                break
        counts = Counter(case["status"] for case in cases)
        levels[size] = dict(eligible=len(options), tried=len(cases), counts=counts, cases=cases,
                            capped=len(options) > CAP and not counts["witness"])
        if counts["witness"]:
            break
    return levels


def main():
    started = perf_counter()
    hashes = {}
    sources, _ = crib.prior.load_sources(hashes)
    rows = crib.framing.passages(hashes)
    bodies = crib.framing.eye_bodies(hashes)
    geom = geometry(rows, bodies)
    lengths = {panel: len(body) for panel, body in bodies.items()}
    words = physical_audit.source_words(replay.load("primary.json"))
    eye_glyphs = tuple(glyph for body in bodies.values() for glyph in body)
    compiled = full_history.contexts(sources)
    produced = replay.load("full_history.json")
    results = []
    for captured in produced["packets"]:
        if len(captured["expected"]) != 3:
            continue
        typed = full_history.tagged_from(captured["table"], compiled)
        eligible = planted_sites(sources, rows, lengths, typed)
        arms = {mode: run_arm(sources, words, typed, geom, eye_glyphs, captured, eligible, rows, retain)
                for mode, retain in (("all_isomorphic", False), ("unselected_partitions_fixed", True))}
        print(captured["draw"], {mode: {n: (level["eligible"], level["tried"], level["counts"])
                                       for n, level in group.items()} for mode, group in arms.items()}, flush=True)
        results.append(dict(draw=captured["draw"], arms=arms))
    report = dict(packets=results, max_cases_per_level=CAP, wall_seconds=perf_counter() - started,
                  input_sha256=hashes)
    crib.save("atlas_carrier.json", report)
    print("seconds", report["wall_seconds"])


if __name__ == "__main__":
    main()
