"""Certify exact equation-erasure burdens and check a one-per-field repair."""

import json
import random
from collections import Counter, defaultdict, deque
from itertools import product
from time import perf_counter

import independent
import screen


CAPS = (1, 3, 83)
OUTPUT = screen.OUTPUT.with_name("erasures.json")
FIELDS = tuple(map(tuple, screen.FIELDS))


def weights(letters, glyphs):
    observed = defaultdict(Counter)
    for letter, glyph in zip(letters, glyphs):
        observed[glyph][letter] += 1
    return observed


def minimum_cost_assignment(observed, cap):
    """Successive shortest augmenting paths for an optional weighted matching."""
    glyphs = sorted(observed)
    letters = sorted(set().union(*(row.keys() for row in observed.values())))
    nodes_for_letter = {c: i + len(glyphs) + 1 for i, c in enumerate(letters)}
    root, sink = 0, len(glyphs) + len(letters) + 1
    graph = [[] for _ in range(sink + 1)]

    def add(a, b, capacity, cost):
        edge = [b, len(graph[b]), capacity, cost]
        graph[a].append(edge)
        graph[b].append([a, len(graph[a]) - 1, 0, -cost])
        return edge

    edges = {}
    for i, glyph in enumerate(glyphs, 1):
        add(root, i, 1, 0)
        edges[glyph] = {letter: add(i, nodes_for_letter[letter], 1, -weight)
                        for letter, weight in observed[glyph].items()}
    for node in nodes_for_letter.values():
        add(node, sink, cap, 0)
    while True:
        distance = [float("inf")] * len(graph)
        parents = [None] * len(graph)
        queue = deque([root])
        waiting = {root}
        distance[root] = 0
        while queue:
            node = queue.popleft()
            waiting.remove(node)
            for j, (neighbor, _, capacity, cost) in enumerate(graph[node]):
                path_cost = distance[node] + cost
                if capacity > 0 and path_cost < distance[neighbor]:
                    distance[neighbor] = path_cost
                    parents[neighbor] = node, j
                    if neighbor not in waiting:
                        queue.append(neighbor)
                        waiting.add(neighbor)
        if distance[sink] >= 0:
            break
        node = sink
        while node != root:
            prior, j = parents[node]
            _, reverse, _, _ = graph[prior][j]
            graph[prior][j][2] -= 1
            graph[node][reverse][2] += 1
            node = prior
    return {glyph: letter for glyph, row in edges.items()
            for letter, edge in row.items() if not edge[2]}


def certify(observed, assignment, cap):
    """Check that the independently reconstructed residual graph has no negative cycle."""
    capacity_use = Counter(assignment.values())
    assert max(capacity_use.values(), default=0) <= cap
    assert all(c in observed[g] for g, c in assignment.items())
    if cap == 83:
        assert len(assignment) == len(observed)
        assert all(observed[g][c] == max(observed[g].values()) for g, c in assignment.items())
        return
    source, sink = ("source",), ("sink",)
    vertices = {source, sink}
    edges = []
    for glyph, row in observed.items():
        vertices.add(glyph)
        chosen = assignment.get(glyph)
        edges.append((glyph, source, 0) if chosen is not None else (source, glyph, 0))
        for letter, weight in row.items():
            vertices.add(letter)
            edges.append((letter, glyph, weight) if chosen == letter else (glyph, letter, -weight))
    for vertex in vertices:
        if not isinstance(vertex, str):
            continue
        if capacity_use[vertex] < cap:
            edges.append((vertex, sink, 0))
        if capacity_use[vertex] > 0:
            edges.append((sink, vertex, 0))
    if len(assignment) < len(observed):
        edges.append((sink, source, 0))
    if assignment:
        edges.append((source, sink, 0))
    potential = dict.fromkeys(vertices, 0)
    for _ in range(len(vertices)):
        changed = False
        for a, b, cost in edges:
            proposed = potential[a] + cost
            if proposed < potential[b]:
                potential[b] = proposed
                changed = True
        if not changed:
            assert all(potential[b] - potential[a] <= cost for a, b, cost in edges)
            return
    raise AssertionError("weighted assignment has an improving residual cycle")


def solve(observed, cap):
    if cap == 83:
        assignment = {g: max(row, key=row.get) for g, row in observed.items()}
    else:
        assignment = minimum_cost_assignment(observed, cap)
    certify(observed, assignment, cap)
    return assignment


def tiny_oracle():
    rng = random.Random(178310000)
    for _ in range(128):
        glyphs = list(range(rng.randint(1, 5)))
        letters = screen.GREEK[:rng.randint(1, 4)]
        observed = {g: Counter(rng.choices(letters, k=rng.randint(1, 8))) for g in glyphs}
        for cap in CAPS:
            result = solve(observed, cap)
            optimum = 0
            for choice in product(*[(*observed[g], None) for g in glyphs]):
                cap_used = Counter(c for c in choice if c is not None)
                if max(cap_used.values(), default=0) <= cap:
                    weight = sum(observed[g][c] for g, c in zip(glyphs, choice) if c is not None)
                    optimum = max(optimum, weight)
            assert optimum == sum(observed[g][c] for g, c in result.items())


def field_values(bodies, layout):
    return tuple(tuple(bodies[body][at:at + len(literal)])
                 for (body, at), literal in zip(screen.field_coordinates(layout), FIELDS))


def variants(literals, glyphs, cap):
    first, second = map(len, literals)
    letters = literals[0] + literals[1]
    symbols = glyphs[0] + glyphs[1]
    for a, b in product((None, *range(first)), (None, *range(first, first + second))):
        keep = [(c, g) for i, (c, g) in enumerate(zip(letters, symbols)) if i not in (a, b)]
        kept_letters, kept_glyphs = zip(*keep)
        chart = screen.chart_for(kept_letters, kept_glyphs)
        if chart is not None and screen.chart_cap(chart) <= cap:
            yield (a, b - first if b is not None else None), chart, keep


def mask_search(glyphs, cap):
    # Enumerate independently legal two-field masks, then join and score them.
    accepted, qualified = None, None
    after = list(variants(FIELDS[2:], glyphs[2:], cap))
    for ea, head, _ in variants(FIELDS[:2], glyphs[:2], cap):
        for eb, tail, keep in after:
            if any(head[0].get(g, c) != c for c, g in keep) or screen.merged_cap(head, tail) > cap:
                continue
            if accepted is None:
                accepted = ea + eb
            active = [set(g for j, g in enumerate(row) if j != drop and g in head[0])
                      for row, drop in zip(glyphs[2:], eb)]
            if active[0] and active[1] and len(active[0] | active[1]) >= 4:
                return accepted, ea + eb
    return accepted, qualified


def branching_search(glyphs, cap):
    """Branch only on deletions required by an explicit first chart violation."""
    equations = {(field, j): (letter, glyph) for field, (word, row) in enumerate(zip(FIELDS, glyphs))
                 for j, (letter, glyph) in enumerate(zip(word, row))}
    visited = set()

    def walk(erased):
        key = frozenset(erased)
        if key in visited:
            return False, False
        visited.add(key)
        active = {at: equation for at, equation in equations.items() if at not in erased}
        by_glyph = {}
        by_letter = defaultdict(lambda: defaultdict(list))
        required = []
        for at, (c, g) in active.items():
            if g in by_glyph and by_glyph[g][0] != c:
                required = [(at,), (by_glyph[g][1],)]
                break
            by_glyph[g] = (c, at)
            by_letter[c][g].append(at)
        if not required:
            overflowing = next((groups for groups in by_letter.values() if len(groups) > cap), None)
            if overflowing:
                required = list(overflowing.values())
        if not required:
            seen = {g for (i, _), (_, g) in active.items() if i < 2}
            long, short = [{g for (i, _), (_, g) in active.items() if i == field and g in seen}
                           for field in (2, 3)]
            return True, bool(long and short and len(long | short) >= 4)
        exact = False
        for option in required:
            fields = [i for i, _ in (*erased, *option)]
            if len(set(fields)) != len(fields):
                continue
            possible, qualified = walk((*erased, *option))
            exact |= possible
            if qualified:
                return True, True
        return exact, False

    return walk(())


def repair_detail(glyphs, assignment):
    return [[field, j, c, g]
            for field, (word, row) in enumerate(zip(FIELDS, glyphs))
            for j, (c, g) in enumerate(zip(word, row)) if assignment.get(g) != c]


def put_collisions(packet, layout, victim_sites, address_only=False):
    details = independent.literal_replay(packet, screen.FIELDS, layout, 3)
    bodies = [list(row) for row in packet]
    available = defaultdict(set)
    for i, row in enumerate(details):
        if not address_only or i == 0:
            for j, (c, g) in enumerate(zip(row["letters"], row["glyphs"])):
                if (i, j) not in victim_sites:
                    available[g].add(c)
    applied = []
    for field, j in victim_sites:
        data = details[field]
        body = bodies[data["body"]]
        i = data["start"] + j
        neighbors = body[max(0, i - 1):i] + body[i + 1:i + 2]
        replacement = min(g for g, letters in available.items() if g not in neighbors
                          and data["letters"][j] not in letters)
        body[i] = replacement
        del available[replacement]
        applied.append(replacement)
    assert all(screen.SUFFIX_SAMPLER.no_doubles(row) for row in bodies)
    return bodies, applied


def controls():
    tiny_oracle()
    receipts = []
    dispersed = tuple((i, word.index(letter)) for i, (word, letter) in
                      enumerate(zip(screen.FIELDS, ("Υ", "Σ", "Δ", "Τ"))))
    concentrated = tuple((0, screen.FIELDS[0].index(c)) for c in ("Υ", "Ρ"))
    for case in range(16):
        layout, cap, positive, _, _, _ = screen.make_plant(case)
        record = {"case": case, "cap": cap, "layout": layout}
        jobs = [("one_per_field", dispersed, False)] + (
            [("two_in_address", concentrated, True)] if cap == 1 else [])
        for name, changes, address_only in jobs:
            corrupted, replacements = put_collisions(positive, layout, changes, address_only)
            glyphs = field_values(corrupted, layout)
            assignment = solve(weights(sum(FIELDS, ()), sum(glyphs, ())), cap)
            assert len(repair_detail(glyphs, assignment)) == len(changes)
            mask = mask_search(glyphs, cap)
            expected = (not address_only, not address_only)
            assert tuple(x is not None for x in mask) == expected
            assert branching_search(glyphs, cap) == expected
            record[name] = {"victims": changes, "replacement_glyphs": replacements,
                            "minimum": len(changes), "found": mask[0], "qualified": mask[1]}
        receipts.append(record)
    return receipts


def summarize_rows(rows, field_count, caps=CAPS):
    by_cap = {cap: {"hist": Counter(), "first": None, "minimum": float("inf"),
                    "erased": None} for cap in caps}
    for key, glyphs in rows:
        letters = sum(field_count, ())
        observed = weights(letters, sum(glyphs, ()))
        for cap, record in by_cap.items():
            assignment = solve(observed, cap)
            erased = [(field, j, c, g) for field, (word, row) in enumerate(zip(field_count, glyphs))
                      for j, (c, g) in enumerate(zip(word, row)) if assignment.get(g) != c]
            burden = len(erased)
            record["hist"][burden] += 1
            if burden < record["minimum"]:
                record.update(first=key, minimum=burden, erased=erased)
            yield key, glyphs, cap, burden, by_cap


def report(bodies):
    heads = {}
    tails = {}
    for b in range(len(bodies)):
        for at, gap in product(screen.NAME_STARTS, screen.NAME_GAPS):
            start = at + len(FIELDS[0]) + gap
            heads[b, at, gap] = (tuple(bodies[b][at:at + len(FIELDS[0])]),
                                 tuple(bodies[b][start:start + len(FIELDS[1])]))
        for at, gap in product(screen.PLACEHOLDER_STARTS, screen.PLACEHOLDER_GAPS):
            start = at + len(FIELDS[2]) + gap
            tails[b, at, gap] = (tuple(bodies[b][at:at + len(FIELDS[2])]),
                                 tuple(bodies[b][start:start + len(FIELDS[3])]))
    tables = {}
    for name, crops, words in (("names", heads, FIELDS[:2]), ("placeholders", tails, FIELDS[2:])):
        for _, _, _, _, partial in summarize_rows(crops.items(), words):
            pass
        tables[name] = partial
    combinations = ((a + b, ha + tb) for (a, ha), (b, tb) in product(heads.items(), tails.items())
                    if a[0] != b[0])
    bounded = {cap: {"possible_by_burden": 0, "feasible": 0, "qualified": 0, "first": None,
                     "first_qualified": None} for cap in (1, 3)}
    for key, glyphs, cap, burden, rows in summarize_rows(combinations, FIELDS):
        if cap not in bounded or burden > 4:
            continue
        exact, qualified = mask_search(glyphs, cap)
        assert (exact is not None, qualified is not None) == branching_search(glyphs, cap)
        stage = bounded[cap]
        stage["possible_by_burden"] += 1
        if exact is not None:
            stage["feasible"] += 1
            if stage["first"] is None:
                stage["first"] = (key, exact)
        if qualified is not None:
            stage["qualified"] += 1
            if stage["first_qualified"] is None:
                stage["first_qualified"] = (key, qualified)
    assert all(sum(r["hist"].values()) == screen.PAIR_COUNT for r in rows.values())
    for cap, result in rows.items():
        at = screen.field_coordinates(result["first"])
        result["erased_physical"] = [
            [screen.NAMES[at[field][0]], at[field][1] + j, c, g]
            for field, j, c, g in result["erased"]
        ]
    return tables | {"joint": rows, "bounded": bounded}


def main():
    start_utc, started = screen.utc_now(), perf_counter()
    fixtures = controls()
    eyes = screen.csv_bodies(screen.CSV_PATH)
    assert screen.physical_bodies(screen.JSON_PATH, screen.NAMES) == eyes
    result = report(eyes)
    receipt = {"start_utc": start_utc, "end_utc": screen.utc_now(),
               "elapsed_seconds": perf_counter() - started, "tiny_oracle_caps": 128 * len(CAPS),
               "controls": fixtures, "eye": result}
    OUTPUT.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n",
                      encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("elapsed_seconds", "eye")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
