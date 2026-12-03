"""Certify exact and partial two-chart compatibility over arbitrary schedules."""

import json
import random
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from itertools import product
from string import ascii_uppercase
from time import perf_counter

from screen import DIRECTORY, GLYPHS, MENU, PLANT_CELL, QUOTE, SPLIT, check, load_eyes, no_doubles

NULL_SEED = 78004
NULL_DRAWS = 399
TINY_SEED = 78005


def degree_certificate(quote, window):
    letters, glyphs = defaultdict(dict), defaultdict(dict)
    first = None
    for i, (letter, glyph) in enumerate(zip(quote, window)):
        letters[letter].setdefault(glyph, i)
        glyphs[glyph].setdefault(letter, i)
        if first is None:
            for side, symbol, neighbors in (("letter", letter, letters[letter]), ("glyph", glyph, glyphs[glyph])):
                if len(neighbors) > 2:
                    first = {"side": side, "symbol": symbol, "neighbors": list(neighbors),
                             "quote_indices": list(neighbors.values())}
                    break
    return {
        "letter_degree": max(map(len, letters.values())), "glyph_degree": max(map(len, glyphs.values())),
        "first_obstruction": first,
    }


@dataclass
class Arc:
    destination: int
    reverse: int
    capacity: int
    cost: int


def add_arc(graph, source, destination, capacity, cost):
    graph[source].append(Arc(destination, len(graph[destination]), capacity, cost))
    graph[destination].append(Arc(source, len(graph[source]) - 1, 0, -cost))


def shortest_paths(graph, maximum_weight):
    distance, predecessor = [None] * len(graph), [None] * len(graph)
    distance[0] = 0
    queue, queued = deque([0]), {0}
    relaxations = 0
    # Without a negative cycle all simple path costs lie in +/- (V-1) * maximum_weight.
    limit = len(graph) * (2 * len(graph) * maximum_weight + 1)
    while queue:
        node = queue.popleft()
        queued.remove(node)
        for i, arc in enumerate(graph[node]):
            if arc.capacity == 0:
                continue
            candidate = distance[node] + arc.cost
            if distance[arc.destination] is not None and candidate >= distance[arc.destination]:
                continue
            distance[arc.destination] = candidate
            predecessor[arc.destination] = (node, i)
            relaxations += 1
            if relaxations > limit:
                raise RuntimeError("shortest path relaxation cap")
            if arc.destination not in queued:
                queued.add(arc.destination)
                queue.append(arc.destination)
    return distance, predecessor


def max_retained(weights):
    """Successive shortest residual paths minimize cost at each retained edge count."""
    letters = sorted({letter for letter, _ in weights})
    glyphs = sorted({glyph for _, glyph in weights})
    left = {letter: i for i, letter in enumerate(letters, 1)}
    right = {glyph: i for i, glyph in enumerate(glyphs, 1 + len(letters))}
    sink = 1 + len(letters) + len(glyphs)
    graph = [[] for _ in range(sink + 1)]
    for node in left.values():
        add_arc(graph, 0, node, 2, 0)
    for node in right.values():
        add_arc(graph, node, sink, 2, 0)
    for (letter, glyph), weight in weights.items():
        add_arc(graph, left[letter], right[glyph], 1, -weight)

    cost = 0
    while True:
        distance, predecessor = shortest_paths(graph, max(weights.values()))
        path_cost = distance[sink]
        if path_cost is None or path_cost >= 0:
            return -cost
        cost += path_cost
        destination = sink
        while destination != 0:
            source, index = predecessor[destination]
            arc = graph[source][index]
            arc.capacity -= 1
            graph[destination][arc.reverse].capacity += 1
            destination = source


def scan_windows(bodies):
    for name, start in MENU:
        yield name, start, bodies[name][start:start + len(QUOTE)]


def describe_windows(bodies):
    rows = []
    for name, start, window in scan_windows(bodies):
        segments = {"full": (0, len(QUOTE)), "prefix": (0, SPLIT), "suffix": (SPLIT, len(QUOTE))}
        row = {"body": name, "start": start}
        for label, (lo, hi) in segments.items():
            letters, glyphs = QUOTE[lo:hi], window[lo:hi]
            certificate = degree_certificate(letters, glyphs)
            witness = certificate["first_obstruction"]
            if witness is not None:
                witness["quote_indices"] = [lo + i for i in witness["quote_indices"]]
            retained = max_retained(Counter(zip(letters, glyphs)))
            assert (witness is None) == (retained == hi - lo)
            row[label] = {**certificate, "retained": retained, "omitted": hi - lo - retained}
        rows.append(row)
    return rows


def slip_controls(original):
    target, start = PLANT_CELL
    glyphs = random.Random(78003).sample(GLYPHS, 2 * len(ascii_uppercase))
    charts = [dict(zip(ascii_uppercase, glyphs[lo:lo + 26])) for lo in (0, 26)]
    encoded = [charts[(start + i + (i >= SPLIT)) % 2][letter] for i, letter in enumerate(QUOTE)]
    assert no_doubles(encoded)
    body = original[target].copy()
    stop = start + len(QUOTE)
    body[start:stop] = encoded
    for outer, inner, neighbor in ((start - 1, start, start - 2), (stop, stop - 1, stop + 1)):
        if body[outer] == body[inner]:
            body[outer] = min(set(GLYPHS) - {body[inner], body[neighbor]})
    assert no_doubles(body)
    plant = {**original, target: body}

    pairs = Counter(zip(QUOTE, encoded))
    index = max(i for i in range(SPLIT, len(QUOTE))
                if pairs[QUOTE[i], encoded[i]] > 1 and sum(letter == QUOTE[i] for letter, _ in pairs) == 2)
    cell = start + index
    new_glyph = min(set(GLYPHS) - set(encoded) - {body[cell - 1], body[cell + 1]})
    damaged = body.copy()
    damaged[cell] = new_glyph
    assert no_doubles(damaged)
    patch = {"quote_index": index, "body_index": cell, "old_glyph": encoded[index], "new_glyph": new_glyph}
    return plant, {**plant, target: damaged}, patch, charts


def tiny_samples():
    yield Counter({("A", 0): 4, ("A", 1): 3, ("A", 2): 2})
    yield Counter(zip("AXBXC", [7, 8, 7, 9, 7]))
    yield Counter({("A", 0): 3, ("A", 1): 2, ("A", 2): 1, ("B", 0): 2, ("B", 1): 2,
                   ("B", 3): 1, ("C", 0): 2, ("C", 1): 2, ("C", 3): 1})
    rng = random.Random(TINY_SEED)
    choices = list(product("ABCD", range(4)))
    for _ in range(512):
        yield Counter(rng.choice(choices) for _ in range(rng.randint(1, 12)))


def brute_retained(weights):
    best = 0
    edges = list(weights)
    for mask in range(1 << len(edges)):
        selected = [edge for i, edge in enumerate(edges) if mask & (1 << i)]
        if max(Counter(letter for letter, _ in selected).values(), default=0) > 2:
            continue
        if max(Counter(glyph for _, glyph in selected).values(), default=0) > 2:
            continue
        best = max(best, sum(weights[edge] for edge in selected))
    return best


def shuffled_packets(bodies, rng):
    stops = {}
    for name, start in MENU:
        stops[name] = start + len(QUOTE)
    for _ in range(NULL_DRAWS):
        packet = bodies.copy()
        attempts = 0
        for name, stop in stops.items():
            original = bodies[name][:stop]
            for attempt in range(1, 10001):
                shuffled = original.copy()
                rng.shuffle(shuffled)
                if no_doubles(shuffled):
                    break
            else:
                raise RuntimeError(f"no-double shuffle exhausted its cap for {name}")
            attempts = max(attempts, attempt)
            packet[name] = shuffled + bodies[name][stop:]
        yield packet, attempts


def main():
    started = perf_counter()
    primary = json.loads((DIRECTORY / "screen.json").read_text(encoding="utf-8"))
    original = primary["plant_bodies"]
    target, start = PLANT_CELL
    cell = MENU.index(PLANT_CELL)
    patch = primary["patch"]
    fault_body = original[target].copy()
    fault_body[patch["body_index"]] = patch["new_glyph"]
    fault = {**original, target: fault_body}
    slip, slip_fault, slip_patch, charts = slip_controls(original)
    arms = {"alternating": original, "alternating_fault": fault, "slip": slip, "slip_fault": slip_fault}
    controls = {label: describe_windows(packet) for label, packet in arms.items()}
    assert [controls[label][cell]["full"]["omitted"] for label in arms] == [0, 1, 0, 1]
    alternating = check(QUOTE, slip[target][start:start + len(QUOTE)], start)
    assert alternating["prefix_exact"] and alternating["correct"] != alternating["predictions"]
    assert not alternating["qualifies"]
    for label in ("slip_fault", "alternating_fault"):
        assert controls[label][cell]["full"]["first_obstruction"]["side"] == "letter"
    reverse = degree_certificate("AXBXC", [7, 8, 7, 9, 7])
    assert reverse == {"letter_degree": 2, "glyph_degree": 3,
                       "first_obstruction": {"side": "glyph", "symbol": 7, "neighbors": ["A", "B", "C"],
                                             "quote_indices": [0, 2, 4]}}
    tiny = []
    for weights in tiny_samples():
        retained = max_retained(weights)
        assert retained == brute_retained(weights)
        tiny.append(retained)

    eyes = load_eyes()
    eye = describe_windows(eyes)
    observed = max(row["full"]["retained"] for row in eye)
    maxima, most_attempts = [], 0
    for packet, attempts in shuffled_packets(eyes, random.Random(NULL_SEED)):
        maxima.append(max(max_retained(Counter(zip(QUOTE, window))) for _, _, window in scan_windows(packet)))
        most_attempts = max(most_attempts, attempts)
    at_least = sum(score >= observed for score in maxima)
    result = {
        "eye": eye, "controls": controls, "slip_alternating_check": alternating, "slip_charts": charts,
        "slip_plant_target_body": slip[target], "slip_patch": slip_patch, "reverse_control": reverse,
        "tiny_seed": TINY_SEED, "tiny_maxima": tiny, "null_seed": NULL_SEED, "null_maxima": maxima,
        "null_max_shuffle_attempts": most_attempts, "observed_max_retained": observed,
        "null_at_least_observed": at_least, "inclusive_tail": (1 + at_least) / (1 + NULL_DRAWS),
        "runtime_seconds": perf_counter() - started,
    }
    (DIRECTORY / "schedule.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "windows": len(eye), "controls": len(arms), "tiny_cases": len(tiny), "null_packets": len(maxima),
        "observed_max_retained": observed, "inclusive_tail": result["inclusive_tail"],
        "runtime_seconds": result["runtime_seconds"],
    }, indent=2))


if __name__ == "__main__":
    main()
