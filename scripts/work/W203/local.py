"""Close short-window equalities and inequalities under the literal deal law."""

import argparse
import itertools
from collections import Counter
from functools import lru_cache
from time import perf_counter

from replay import physical_eyes, read, replay_certificate
from screen import GENERATED, RESULTS, build_graph, color_graph, edge, write_json

SAME = 1
DIFFERENT = 2
EITHER = 3
WIDTHS = (1, 2, 3, 4)
ROUND_CAP = 20
SECONDS = 300


@lru_cache(maxsize=32)
def indexed_tapes(width):
    all_triples = list(itertools.product(range(3), repeat=3))
    moves = {state: [] for state in range(3)}
    for state, triple in itertools.product(range(3), all_triples):
        members = set(triple)
        if len(members) == 3:
            moves[state].append((triple, state))
        elif len(members) == 2 and triple.count(state) == 2:
            moves[state].append((triple, ({0, 1, 2} - members).pop()))
    paths = [((), state) for state in range(3)]
    for _ in range(width):
        paths = [(before + triple, end) for before, state in paths for triple, end in moves[state]]
    tapes = sorted({word for word, _ in paths if tuple(dict.fromkeys(word)) in
                    ((0,), (0, 1), (0, 1, 2))})
    masks = {}
    for first, last in itertools.combinations(range(3 * width), 2):
        data = bytearray((len(tapes) + 7) // 8)
        for index, tape in enumerate(tapes):
            if tape[first] == tape[last]:
                data[index // 8] |= 1 << (index % 8)
        masks[first, last] = int.from_bytes(data, byteorder="little")
    return (1 << len(tapes)) - 1, masks


@lru_cache(maxsize=85_000)
def bitset_project(word, restrictions=()):
    live, masks = indexed_tapes(len(word) // 3)
    starts = {}
    for i, symbol in enumerate(word):
        if symbol in starts:
            live &= masks[starts[symbol], i]
        else:
            starts[symbol] = i
    for a, b, status in restrictions:
        equal = masks[edge(starts[a], starts[b])]
        live &= equal if status == SAME else ~equal
    if live == 0:
        return None
    relations = []
    for a, b in itertools.combinations(range(len(starts)), 2):
        equal = masks[edge(starts[a], starts[b])]
        status = (SAME if equal & live else 0) | (DIFFERENT if live & ~equal else 0)
        relations.append(status)
    return tuple(relations)


@lru_cache(maxsize=85_000)
def direct_project(word, restrictions=()):
    """Independent restricted-growth chart projection with literal recurrence."""
    size = len(set(word))
    pairs = list(itertools.combinations(range(size), 2))
    bounds = {(a, b): state for a, b, state in restrictions}
    targets = [bounds.get(pair, EITHER) for pair in pairs]
    support = [0 for _ in pairs]
    assignment = [-1] * size
    previous_checks = [[] for _ in range(size)]
    for a, b, status in restrictions:
        previous_checks[b].append((a, status))

    def visit(i, used, verified_until, missing):
        if i == size:
            for j, (a, b) in enumerate(pairs):
                support[j] |= SAME if assignment[a] == assignment[b] else DIFFERENT
            return support == targets
        for color in range(min(used + 1, 3)):
            if any((SAME if assignment[a] == color else DIFFERENT) != relation
                   for a, relation in previous_checks[i]):
                continue
            assignment[i] = color
            end, state = verified_until, missing
            while end < len(word) and max(word[end:end+3]) <= i:
                values = [assignment[v] for v in word[end:end+3]]
                members = set(values)
                if len(members) == 1:
                    break
                if len(members) == 2:
                    doubled = next(c for c in members if values.count(c) == 2)
                    if state is not None and doubled != state:
                        break
                    state = ({0, 1, 2} - members).pop()
                end += 3
            else:
                if visit(i + 1, max(used, color + 1), end, state):
                    return True
        return False

    # A one-symbol word is always illegal because it contains a monochromatic triple.
    if size == 1:
        return None
    visit(0, 0, 0, None)
    return tuple(support) if any(support) else None


def normalize(word):
    glyphs = list(dict.fromkeys(word))
    aliases = {glyph: i for i, glyph in enumerate(glyphs)}
    return tuple(aliases[glyph] for glyph in word), glyphs


def equality_components(vertices, equations):
    representative = {vertex: vertex for vertex in vertices}

    def find(vertex):
        while representative[vertex] != vertex:
            vertex = representative[vertex]
        return vertex

    for a, b in sorted(equations):
        aa, bb = sorted((find(a), find(b)))
        representative[bb] = aa
    return {vertex: find(vertex) for vertex in vertices}


def replay_components(vertices, equations):
    components = {vertex: {vertex} for vertex in vertices}
    for a, b in sorted(equations, reverse=True):
        group = components[a] | components[b]
        for vertex in group:
            components[vertex] = group
    return {vertex: min(group) for vertex, group in components.items()}


def windows(bodies, phase, trim=24):
    for message, values in enumerate(bodies):
        for start in range(trim + phase, len(values) - 2, 3):
            for width in WIDTHS:
                if start + 3 * width <= len(values):
                    yield (message, start, width), tuple(values[start:start + 3 * width])


def analyze(bodies, phase, projector, components_method, trim=24):
    origins, _ = build_graph(bodies, phase, True, trim)
    base = set(origins)
    equations, differences = set(), set(base)
    vertices = {v for body in bodies for v in body}
    frozen_windows = list(windows(bodies, phase, trim))
    trace = []
    scans = 0
    projection_cells = 0
    for round_index in range(ROUND_CAP + 1):
        reps = components_method(vertices, equations)
        current = {edge(reps[a], reps[b]) for a, b in differences}
        coloring = color_graph(current)
        aggregate = {
            "phase": phase, "windows": len(frozen_windows), "scans": scans,
            "projection_cells": projection_cells, "base": len(base),
            "equalities": len(equations), "new_differences": len(differences - base),
            "trace": trace, "quotient_edges": len(current),
        }
        if coloring["status"] != "SAT":
            obstruction = {"edges": sorted(current), "decision": coloring}
            if coloring["status"] == "UNSAT":
                replay_certificate(current, coloring)
            return {**aggregate, "status": coloring["status"], "obstruction": obstruction}
        if round_index == ROUND_CAP:
            return {**aggregate, "status": "UNKNOWN"}
        pending = {}
        for location, word in frozen_windows:
            encoded, symbols = normalize(tuple(reps[v] for v in word))
            indices = list(itertools.combinations(range(len(symbols)), 2))
            pairs = [edge(symbols[a], symbols[b]) for a, b in indices]
            restrictions = tuple((a, b, DIFFERENT) for (a, b), pair in zip(indices, pairs)
                                 if pair in current)
            support = projector(encoded, restrictions)
            scans += 1
            if support is None:
                return {**aggregate, "status": "UNSAT", "empty_window": location,
                        "scans": scans, "projection_cells": projection_cells,
                        "window_word": word, "window_representatives": symbols,
                        "window_restrictions": restrictions}
            projection_cells += len(pairs)
            for pair, relation in zip(pairs, support):
                if relation != EITHER and pair not in current:
                    pending.setdefault((relation, *pair), location)
        if not pending:
            return {**aggregate, "status": "FIXED", "scans": scans,
                    "projection_cells": projection_cells}
        for relation, a, b in pending:
            if relation == SAME:
                equations.add((a, b))
            else:
                differences.add((a, b))
        trace.append([[list(fact), list(location)] for fact, location in sorted(pending.items())])
    raise AssertionError("unreachable round")


def tiny():
    from random import Random
    from replay import no_adjacent_words

    start = perf_counter()
    counts = Counter()

    def compare(word, restrictions=()):
        primary = bitset_project(word, restrictions)
        alternate = direct_project(word, restrictions)
        if primary != alternate:
            raise ValueError(f"projection mismatch at {word} {restrictions}: {primary}, {alternate}")
        counts.update(queries=1, empty=(primary is None))
        if primary is not None:
            counts.update(singletons=sum(status != EITHER for status in primary))

    for length in (3, 6, 9):
        for raw in no_adjacent_words(length):
            word, labels = normalize(raw)
            for restrictions in ((), ((0, 1, DIFFERENT),), ((0, 1, SAME),),
                                 ((0, 1, DIFFERENT), (2, 3, SAME))):
                compare(word, tuple(item for item in restrictions if item[1] < len(labels)))
    rng = Random(2030401)
    for _ in range(128):
        word, labels = normalize([rng.randrange(7) for _ in range(12)])
        constraints = [(a, b, rng.choice((SAME, DIFFERENT)))
                       for a, b in itertools.combinations(range(len(labels)), 2)
                       if rng.randrange(5) == 0]
        compare(word, tuple(constraints))
    write_json(RESULTS, "local_tiny.json", {
        **counts, "tape_sizes": [indexed_tapes(width)[0].bit_length() for width in WIDTHS],
        "seconds": perf_counter() - start,
    })


def main(target, alternate):
    start = perf_counter()
    compare_or_write = "local_" + target + ".json"
    projector = direct_project if alternate else bitset_project
    components = replay_components if alternate else equality_components
    if target == "eyes":
        bodies, _ = physical_eyes()
        tasks = [("eyes", bodies)]
    else:
        packets = read(GENERATED / "primary_packets.json")
        tasks = [(f"{packet['index']}/{arm}", packet[arm]["bodies"])
                 for packet in packets for arm in ("plant", "null")]
    baseline = read(RESULTS / compare_or_write)["cases"] if alternate else {}
    stored = {}
    counts = Counter()
    for name, bodies in tasks:
        if perf_counter() - start >= SECONDS:
            break
        rows = [analyze(bodies, phase, projector, components) for phase in range(3)]
        if alternate and name in baseline and baseline[name] != rows:
            raise ValueError(f"independent replay differs at {name}")
        counts.update(row["status"] for row in rows)
        counts.update(scans=sum(row["scans"] for row in rows),
                      projection_cells=sum(row["projection_cells"] for row in rows),
                      new_differences=sum(row["new_differences"] for row in rows),
                      equalities=sum(row["equalities"] for row in rows))
        stored[name] = rows
    if alternate:
        write_json(RESULTS, "local_" + target + "_replay.json", {
            "planned": len(tasks), "completed": len(stored),
            "baseline_cases_verified": len(stored.keys() & baseline.keys()),
            "seconds": perf_counter() - start, "counts": dict(counts),
        })
    else:
        write_json(RESULTS, compare_or_write, {
            "planned": len(tasks), "completed": len(stored), "seconds": perf_counter() - start,
            "counts": dict(counts), "cases": stored,
        })
    print(target, "replay" if alternate else "primary", dict(counts), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=("eyes", "synthetic", "tiny"))
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    if args.target == "tiny":
        tiny()
    else:
        main(args.target, args.replay)
