"""Test the fixed torus actions against literal equality in the recorded copies."""

import random
import re
import time
from collections import Counter, defaultdict
from itertools import combinations, product

import model
import torus_oracle as oracle
import recheck as trial


ATLAS = trial.ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
PLANT_SEED = 2026120327502
LABEL_NULLS = 199
SLOTS = [(name, clock) for name, length in zip(trial.NAMES, trial.LENGTHS) for clock in range(length)]
INDEX = {slot: index for index, slot in enumerate(SLOTS)}


def atlas_edges():
    alias = {name[0].upper() + name[-1]: name for name in trial.NAMES}
    pattern = (
        r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)"
        r" \| (-?\d+) \| (\d+) \|"
    )
    windows = {}
    for label, left, a, end_a, right, b, end_b, displacement, length in re.findall(
        pattern, ATLAS.read_text(encoding="utf-8"), flags=re.M
    ):
        a, end_a, b, end_b, displacement, length = map(int, (a, end_a, b, end_b, displacement, length))
        assert end_a - a == end_b - b == length and b - a == displacement
        windows[label] = tuple(
            tuple(sorted((INDEX[(alias[left], a + offset)], INDEX[(alias[right], b + offset)])))
            for offset in range(length)
        )
    assert tuple(windows) == tuple(f"P{i:02}" for i in range(1, 19))
    return windows


def by_union(vertices, edges):
    parent = list(range(vertices))

    def root(vertex):
        while parent[vertex] != vertex:
            vertex = parent[vertex]
        return vertex

    for left, right in edges:
        parent[root(right)] = root(left)
    groups = defaultdict(list)
    for vertex in range(vertices):
        groups[root(vertex)].append(vertex)
    return tuple(sorted(map(tuple, groups.values())))


def by_traversal(vertices, edges):
    adjacency = [[] for _ in range(vertices)]
    for left, right in edges:
        adjacency[left].append(right)
        adjacency[right].append(left)
    seen = set()
    components = []
    for start in range(vertices):
        if start in seen:
            continue
        component = {start}
        stack = [start]
        while stack:
            for neighbor in adjacency[stack.pop()]:
                if neighbor not in component:
                    component.add(neighbor)
                    stack.append(neighbor)
        seen.update(component)
        components.append(tuple(sorted(component)))
    return tuple(components)


def min_substitutions(values, components):
    return sum(len(group) - max(Counter(values[node] for node in group).values()) for group in components)


def tiny_oracle():
    possible = tuple(combinations(range(4), 2))
    checked = 0
    for flags in product((False, True), repeat=len(possible)):
        edges = [edge for edge, keep in zip(possible, flags) if keep]
        components = by_union(4, edges)
        assert components == by_traversal(4, edges)
        binary = tuple(product(range(2), repeat=4))
        consistent = [assignment for assignment in binary if all(assignment[a] == assignment[b] for a, b in edges)]
        for observed in binary:
            expected = min(sum(a != b for a, b in zip(observed, assignment)) for assignment in consistent)
            assert expected == min_substitutions(observed, components)
            checked += 1
    return checked


def omission_graphs(windows):
    for omit_count in (0, 1, 2):
        for omitted in combinations(windows, omit_count):
            edges = {edge for label, row in windows.items() if label not in omitted for edge in row}
            groups = by_union(len(SLOTS), edges)
            assert groups == by_traversal(len(SLOTS), edges)
            yield omitted, tuple(group for group in groups if len(group) > 1)


def tables(setting):
    schedules = [oracle.schedule(setting, west) for west in (False, True)]
    forward = [schedules[name.startswith("west")][clock % 20] for name, clock in SLOTS]
    return forward, {perm: {cipher: plain for plain, cipher in enumerate(perm)} for perm in set(forward)}


def check_packet(cipher, setting, edge_list, transport):
    forward, inverse = transport
    direct = []
    for (name, clock), glyph in zip(SLOTS, cipher):
        dr, dc = setting.shift(name.startswith("west"), clock)
        direct.append(model.walk(glyph, setting.order, -dr, -dc)[0])
    assert all(perm[p] == c for perm, p, c in zip(forward, direct, cipher))
    matches = {edge for edge in edge_list if direct[edge[0]] == direct[edge[1]]}
    replay = {
        (left, right) for left, right in edge_list
        if forward[right][inverse[forward[left]][cipher[left]]] == cipher[right]
    }
    assert matches == replay
    return direct, matches


def qualify(graph, edge_list, transports):
    rng = random.Random(PLANT_SEED)
    results = []
    first = min(node for group in graph if len(group) > 1 for node in group)
    chart = [glyph for glyph in range(125) if glyph % 3 != 1][:83]
    indices = {glyph: rank for rank, glyph in enumerate(chart)}
    for packet, setting in enumerate(model.menu(("both",))):
        plain = [None] * len(SLOTS)
        for group in graph:
            rank = rng.randrange(83)
            for node in group:
                plain[node] = rank
        corrupt = plain.copy()
        corrupt[first] = (corrupt[first] + 1) % 83
        for planted, expected in ((plain, 0), (corrupt, 1)):
            encoded = []
            offset = 0
            for i, (name, length) in enumerate(zip(trial.NAMES, trial.LENGTHS)):
                text = "".join(model.ALPHABET[rank] for rank in planted[offset:offset + length])
                frame = (91 + 7 * i + packet) % 125
                values = [frame] + trial.encode(text, setting, name.startswith("west"), chart)
                rows = trial.synthetic_rows(values)
                unpacked = [slot["value"] for slot in trial.triangles(rows)]
                assert unpacked == values
                encoded.extend(indices[glyph] for glyph in unpacked[1:])
                offset += length
            decoded, matches = check_packet(encoded, setting, edge_list, transports[setting])
            assert decoded == planted
            assert min_substitutions(decoded, graph) == expected
            assert (len(matches) == len(edge_list)) == (expected == 0)
            results.append({"setting": setting.label, "substitution_cost": expected, "matching_pairs": len(matches)})
    return results


def equality_kernel(values):
    representatives = {}
    return tuple(representatives.setdefault(value, i) for i, value in enumerate(values))


def label_null(bodies, seed):
    rng = random.Random(seed)
    packet = {}
    for name, values in bodies.items():
        pinned = set(values[1:1 + trial.PREFIX])
        bins = defaultdict(list)
        for glyph, count in sorted(Counter(values[1:]).items()):
            if glyph not in pinned:
                bins[count].append(glyph)
        rename = {}
        for count in sorted(bins):
            source = bins[count]
            target = source.copy()
            rng.shuffle(target)
            rename.update(zip(source, target))
        packet[name] = values[:1] + [rename.get(glyph, glyph) for glyph in values[1:]]
        assert equality_kernel(packet[name][1:]) == equality_kernel(values[1:])
    trial.verify_null(packet, bodies)
    return packet


def ranks(bodies, chart):
    index = {glyph: rank for rank, glyph in enumerate(chart)}
    return [index[glyph] for body in bodies.values() for glyph in body[1:]]


def run():
    started = trial.utc_now()
    begin = time.monotonic()
    windows = atlas_edges()
    edge_list = sorted({edge for row in windows.values() for edge in row})
    graphs = tuple(omission_graphs(windows))
    transports = {setting: tables(setting) for setting in trial.MENU}
    tiny_cases = tiny_oracle()
    plants = qualify(by_union(len(SLOTS), edge_list), edge_list, transports)
    bodies, physical, chart = trial.read_eye(trial.CSV.read_bytes(), trial.JSON.read_bytes())
    eye = ranks(bodies, chart)
    results = {}
    for setting in trial.MENU:
        decoded, matches = check_packet(eye, setting, edge_list, transports[setting])
        costs = [[], [], []]
        for omitted, components in graphs:
            costs[len(omitted)].append((min_substitutions(decoded, components), omitted))
        results[setting.label] = {
            "matches": len(matches),
            "per_row": {label: sum(edge in matches for edge in row) for label, row in windows.items()},
            "edges_matched": [[SLOTS[a], SLOTS[b]] for a, b in sorted(matches)],
            "minimum_cost_by_omissions": [min(arm) for arm in costs],
        }
    nulls = {"histogram": [], "label": []}
    rng = random.Random(trial.NULL_SEED)
    for draw in range(trial.NULL_COUNT + LABEL_NULLS):
        seed = rng.getrandbits(64)
        kind = "histogram" if draw < trial.NULL_COUNT else "label"
        packet = trial.histogram_null(bodies, seed)[0] if kind == "histogram" else label_null(bodies, seed)
        trial.verify_null(packet, bodies)
        for name, values in packet.items():
            rows, slots, _ = physical[name]
            replayed = trial.restore(values, rows, slots)
            assert [slot["value"] for slot in trial.triangles(replayed)] == values
        packed = ranks(packet, chart)
        scores = {
            setting.label: len(check_packet(packed, setting, edge_list, transports[setting])[1])
            for setting in trial.MENU
        }
        nulls[kind].append({"seed": seed, "changes": sum(a != b for a, b in zip(packed, eye)), "scores": scores})
    best = max(result["matches"] for result in results.values())
    trial.finish_json(trial.RESULTS / "copies.json", {
        "started_utc": started,
        "finished_utc": trial.utc_now(),
        "elapsed_seconds": time.monotonic() - begin,
        "atlas_rows": {label: len(row) for label, row in windows.items()},
        "unique_pairs": len(edge_list),
        "omission_configurations": len(graphs),
        "tiny_cases": tiny_cases,
        "plant_seed": PLANT_SEED,
        "plants": plants,
        "results": results,
        "null_rank": {
            kind: (1 + sum(max(row["scores"].values()) >= best for row in draws), len(draws) + 1)
            for kind, draws in nulls.items()
        },
        "nulls": nulls,
    })


if __name__ == "__main__":
    run()
