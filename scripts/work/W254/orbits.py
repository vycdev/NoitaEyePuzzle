"""All-length two-fixed/one-moved certificates via ordered triple components."""

import itertools
import json
import time
from collections import Counter, defaultdict, deque

from study import CAP, MENUS, OUTPUT, check_witness, path_action, read_archived, save, signed_maps


def decode(code, alphabet):
    pair, z = divmod(code, alphabet)
    x, y = divmod(pair, alphabet)
    return x, y, z


def neighbors(code, alphabet, signed):
    x, y, z = decode(code, alphabet)
    for letter, arrows in signed.items():
        if x in arrows and y in arrows and z in arrows:
            yield letter, (arrows[x] * alphabet + arrows[y]) * alphabet + arrows[z]


def components_union(alphabet, maps, deadline):
    parent = {}
    sizes = {}

    def find(vertex):
        while parent[vertex] != vertex:
            parent[vertex] = parent[parent[vertex]]
            vertex = parent[vertex]
        return vertex

    edges = 0
    for arrows in maps.values():
        encoded = [(x * alphabet**2, x * alphabet, x, y * alphabet**2, y * alphabet, y)
                   for x, y in arrows.items()]
        for x, y, z in itertools.permutations(encoded, 3):
            source = x[0] + y[1] + z[2]
            target = x[3] + y[4] + z[5]
            for vertex in (source, target):
                if vertex not in parent:
                    parent[vertex] = vertex
                    sizes[vertex] = 1
            left, right = find(source), find(target)
            if left != right:
                if sizes[left] < sizes[right]:
                    left, right = right, left
                parent[right] = left
                sizes[left] += sizes[right]
            edges += 1
            if edges % 4096 == 0 and time.process_time() >= deadline:
                raise TimeoutError
    grouped = defaultdict(list)
    for vertex in sorted(parent):
        grouped[find(vertex)].append(vertex)
    return sorted(map(tuple, grouped.values())), edges


def components_walk(alphabet, maps, deadline):
    signed = signed_maps(maps)
    visited = set()
    components = []
    directed_edges = 0
    # Start from domain triples of every signed generator, including self-arcs.
    for arrows in signed.values():
        for x, y, z in itertools.combinations(sorted(arrows), 3):
            for first, second, third in ((x, y, z), (x, z, y), (y, x, z),
                                         (y, z, x), (z, x, y), (z, y, x)):
                root = (first * alphabet + second) * alphabet + third
                if root in visited:
                    continue
                visited.add(root)
                pending = [root]
                member = []
                while pending:
                    state = pending.pop()
                    member.append(state)
                    for _, target in neighbors(state, alphabet, signed):
                        directed_edges += 1
                        if target not in visited:
                            visited.add(target)
                            pending.append(target)
                    if len(visited) % 4096 == 0 and time.process_time() >= deadline:
                        raise TimeoutError
                components.append(tuple(sorted(member)))
    assert directed_edges % 2 == 0
    return sorted(components), directed_edges // 2


def collisions(alphabet, components):
    groups = []
    for component in components:
        by_pair = defaultdict(list)
        for vertex in component:
            by_pair[vertex // alphabet].append(vertex)
        groups.extend(tuple(members) for members in by_pair.values() if len(members) >= 2)
    return sorted(groups)


def monoid_collisions(alphabet, maps):
    """Tiny independent oracle: exhaust partial injections, without tracking triples."""
    signed = signed_maps(maps)
    root = tuple(range(alphabet))
    pending = [root]
    visited = {root}
    out = set()
    while pending:
        state = pending.pop()
        fixed = [source for source, target in enumerate(state) if source == target]
        moved = [(source, target) for source, target in enumerate(state) if target >= 0 and source != target]
        for x, y in itertools.permutations(fixed, 2):
            for z, target in moved:
                start = (x * alphabet + y) * alphabet + z
                end = (x * alphabet + y) * alphabet + target
                out.add((min(start, end), max(start, end)))
        for arrows in signed.values():
            action = tuple(arrows.get(target, -1) for target in state)
            if action not in visited and sum(target >= 0 for target in action) >= 3:
                visited.add(action)
                pending.append(action)
    return out, len(visited)


def shortest_collision(alphabet, maps, groups, deadline):
    signed = signed_maps(maps)
    best = None
    extraction_complete = True
    for group in groups:
        for i, source in enumerate(group[:-1]):
            goals = set(group[i + 1:])
            agenda = deque([(source, ())])
            reached = {source}
            while agenda:
                if time.process_time() >= deadline:
                    extraction_complete = False
                    break
                vertex, word = agenda.popleft()
                if vertex in goals:
                    candidate = (len(word), source, vertex, word)
                    if best is None or candidate < best:
                        best = candidate
                if best is not None and len(word) >= best[0]:
                    continue
                for letter, target in neighbors(vertex, alphabet, signed):
                    if target not in reached:
                        reached.add(target)
                        agenda.append((target, (*word, letter)))
            if not extraction_complete:
                break
        if not extraction_complete:
            break
    if best is None:
        return None, extraction_complete

    _, source, target, word = best
    witness = {"word": list(word), "action": path_action(alphabet, signed, word)}
    check_witness(alphabet, maps, witness)
    start, end = decode(source, alphabet), decode(target, alphabet)
    assert tuple(dict(witness["action"])[x] for x in start) == end
    return {**witness, "triple_start": start, "triple_end": end}, extraction_complete


def scan(alphabet, maps, replay=True, cap=CAP):
    start = time.process_time()
    deadline = start + cap
    try:
        components, edges = components_union(alphabet, maps, deadline)
        if replay:
            walked, signed_edge_count = components_walk(alphabet, maps, deadline)
            assert walked == components and signed_edge_count == edges
        groups = collisions(alphabet, components)
        if time.process_time() >= deadline:
            raise TimeoutError
        witness, shortest_complete = shortest_collision(alphabet, maps, groups, deadline)
    except TimeoutError:
        return {"complete": False, "cpu_seconds": time.process_time() - start}, None
    histogram = Counter(map(len, components))
    vertices = sum(size * count for size, count in histogram.items())
    return {
        "complete": True,
        "forward_edges": edges,
        "occupied_vertices": vertices,
        "off_support_singletons": alphabet * (alphabet - 1) * (alphabet - 2) - vertices,
        "occupied_components": len(components),
        "largest_component": max(histogram, default=0),
        "component_size_histogram": dict(histogram),
        "collision_fibres": len(groups),
        "collision_endpoint_pairs": sum(len(g) * (len(g) - 1) // 2 for g in groups),
        "shortest_complete": shortest_complete,
        "witness": witness,
        "independent_component_equality": replay,
        "cpu_seconds": time.process_time() - start,
    }, groups


def parse_maps(encoded):
    return {int(i): {int(x): y for x, y in arrows.items()} for i, arrows in encoded.items()}


def main():
    qualification = json.loads((OUTPUT / "controls.json").read_text())
    assert qualification["qualified"]
    plants = []
    for case in qualification["plants"]:
        row = {"menu": case["menu"], "case": case["case"]}
        for kind in ("clean", "mutant"):
            result, _ = scan(83, parse_maps(case[kind]), replay=False)
            assert result["complete"] and result["shortest_complete"]
            if kind == "clean":
                assert result["collision_fibres"] == 0
            else:
                assert len(result["witness"]["word"]) == case["programmed_length"]
            row[kind] = result
        plants.append(row)

    tiny = []
    for case in qualification["tiny"]:
        alphabet = case["alphabet"]
        maps = parse_maps(case["maps"])
        result, groups = scan(alphabet, maps)
        assert result["complete"] and result["shortest_complete"]
        oracle_pairs, oracle_states = monoid_collisions(alphabet, maps)
        assert oracle_pairs == {pair for group in groups for pair in itertools.combinations(group, 2)}
        tiny.append({"case": case["case"], "result": result, "oracle_states": oracle_states})

    maps = read_archived()
    eye = {}
    for menu in ("W1-E2", "A-E"):
        ids = MENUS[menu]
        result, _ = scan(83, {i: maps[i] for i in ids})
        eye[menu] = {"ids": ids, "result": result}
    save("all_lengths.json", {"plants": plants, "tiny": tiny, "results": eye, "cpu_cap": CAP})


if __name__ == "__main__":
    main()
