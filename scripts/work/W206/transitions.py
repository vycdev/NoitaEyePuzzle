"""Fresh adjacency-matched comparison using uniform Euler trails in free runs."""
from __future__ import annotations

from collections import Counter, defaultdict
import gzip
from itertools import groupby, product
import json
from math import factorial, log2, prod
import random
from statistics import median
from time import perf_counter

import clock_control as clock
import replay
import screen

HALF = 32


def stream(language, role):
    return random.Random(f"W206:transitions:{language}:{role}")


def runs(layout):
    grouped = groupby(enumerate(layout.free), key=lambda slot: slot[1] - slot[0])
    positions = [tuple(i for _, i in items) for _, items in grouped]
    return [range(run[0], run[-1] + 1) for run in positions]


def edges_for(word):
    graph = defaultdict(list)
    for edge_id, (a, b) in enumerate(zip(word, word[1:])):
        graph[a].append((edge_id, b))
    return dict(graph)


def uniform_trail(graph, start, end, size, rng):
    """Use directed Wilson sampling followed by the last-exit representation."""
    connected = {end}
    tree = {}
    for vertex in sorted(graph):
        if vertex in connected:
            continue
        node = vertex
        last_departures = {}
        while node not in connected:
            last_departures[node] = rng.choice(graph[node])
            node = last_departures[node][1]
        node = vertex
        while node not in connected:
            edge = last_departures[node]
            tree[node] = edge
            connected.add(node)
            node = edge[1]
    stacks = {}
    for vertex, outgoing in graph.items():
        forced = tree.get(vertex)
        ordered = [edge for edge in outgoing if edge != forced]
        rng.shuffle(ordered)
        if forced is not None:
            ordered.append(forced)
        stacks[vertex] = ordered[::-1]
    path = [start]
    for _ in range(size - 1):
        _, neighbor = stacks[path[-1]].pop()
        path.append(neighbor)
    assert path[-1] == end and not any(stacks.values())
    return bytes(path)


def determinant(matrix):
    """Fraction-free elimination on the nonsingular reduced integer Laplacian."""
    if not matrix:
        return 1
    work = [row[:] for row in matrix]
    prior = 1
    for k in range(len(work) - 1):
        diagonal = work[k][k]
        assert diagonal > 0
        for i in range(k + 1, len(work)):
            for j in range(k + 1, len(work)):
                numerator = diagonal * work[i][j] - work[i][k] * work[k][j]
                quotient, remainder = divmod(numerator, prior)
                assert remainder == 0
                work[i][j] = quotient
            work[i][k] = 0
        prior = diagonal
    return work[-1][-1]


def fiber_size(word):
    """Count distinct vertex strings via last exits, correcting for parallel edges."""
    root = word[-1]
    edges = Counter(zip(word, word[1:]))
    other = sorted(set(word) - {root})
    matrix = [[sum(m for (u, v), m in edges.items() if u == a and v != a)
               if a == b else -edges[a, b] for b in other] for a in other]
    outgoing = Counter(word[:-1])
    tree_count = determinant(matrix)
    orders = factorial(outgoing[root]) * prod(factorial(outgoing[a] - 1) for a in other)
    indistinguishable_edges = prod(factorial(m) for m in edges.values())
    count, remainder = divmod(tree_count * orders, indistinguishable_edges)
    assert count > 0 and not remainder
    return count


def fiber_key(word):
    return word[0], word[-1], tuple(sorted(Counter(zip(word, word[1:])).items()))


def finite_checks():
    """Compare exact counts with every ternary word of lengths one through nine."""
    rng = random.Random("W206:transitions:finite")
    total_words, total_fibers = 0, 0
    for size in range(1, 10):
        counts, examples = Counter(), {}
        for word in product(range(3), repeat=size):
            key = fiber_key(word)
            counts[key] += 1
            examples[key] = word
        for key, observed in counts.items():
            template = examples[key]
            assert fiber_size(template) == observed, (template, observed)
            fresh = uniform_trail(edges_for(template), template[0], template[-1], size, rng)
            assert fiber_key(fresh) == key
        total_words += 3 ** size
        total_fibers += len(counts)
    return {"ternary_words": total_words, "distinct_fibers": total_fibers}


def prepare_fibers(parent, layouts):
    neighborhoods = []
    sizes = []
    for row, layout in zip(clock.inverse(parent), layouts):
        body_runs, body_sizes = [], []
        for interval in runs(layout):
            template = row[interval.start:interval.stop]
            body_runs.append((interval, edges_for(template), template[0], template[-1]))
            body_sizes.append(fiber_size(template))
        neighborhoods.append(body_runs)
        sizes.append(body_sizes)
    return neighborhoods, sizes


def draw_from_fibers(parent, neighborhoods, rng):
    """Draw a packet from the product of run fibers conditional on full support."""
    for attempt in range(1, screen.CAP + 1):
        candidate = []
        for original, body_runs in zip(parent, neighborhoods):
            rendered = bytearray(original)
            for interval, graph, start, end in body_runs:
                shuffled = uniform_trail(graph, start, end, len(interval), rng)
                rendered[interval.start:interval.stop] = bytes((value + i) % 83 for i, value in zip(interval, shuffled))
            assert screen.no_doubles(rendered), "fixed joins/edges must preserve legality"
            candidate.append(bytes(rendered))
        if set().union(*candidate) == screen.GLYPH_SET:
            return candidate, attempt
    return None, screen.CAP


def case(language, number, spec, runes, layouts):
    row = clock.parent_record(language, number, spec, runes, layouts, seed_fn=stream)
    if row["status"] != "ok":
        return row
    parent = tuple(bytes(body) for body in row["edited"])
    fibers, cardinalities = prepare_fibers(parent, layouts)
    control, attempts = draw_from_fibers(parent, fibers, stream(language, f"packet:{number}:trail"))
    row.update(attempts=attempts, fiber_sizes=cardinalities,
               unrestricted_fiber_log2=sum(log2(size) for body in cardinalities for size in body))
    if control is None:
        row["status"] = "control_cap"
        return row
    row["edges"] = [list(body) for body in control]
    row["changed_sites"] = sum(a != b for one, two in zip(parent, control) for a, b in zip(one, two))
    row["features"] = {
        arm: {"raw": screen.feature_vector(packet, layouts),
              "inverse": screen.feature_vector(clock.inverse(packet), layouts)}
        for arm, packet in (("edited", parent), ("edges", control))
    }
    return row


def verify_small_counts(word, expected):
    counts = Counter(zip(word, word[1:]))
    outgoing = {a: {b for x, b in counts if x == a} for a in set(word)}

    def explore(current, length):
        if length == 1:
            return int(current == word[-1])
        accumulated = 0
        for following in outgoing[current]:
            edge = current, following
            if counts[edge]:
                counts[edge] -= 1
                accumulated += explore(following, length - 1)
                counts[edge] += 1
        return accumulated

    assert explore(word[0], len(word)) == expected


def independent_replay():
    report = json.loads((screen.RESULT / "transitions.json").read_text())
    blob = report["bulk"]
    encoded = (screen.ROOT / blob["path"]).read_bytes()
    assert replay.checksum(encoded) == {key: blob[key] for key in ("bytes", "sha256")}
    pairs = json.loads(gzip.decompress(encoded))
    canonical, masks, _ = replay.load_frame()
    earlier = [json.loads((screen.RESULT / f"{name}.json").read_text()) for name in ("calibration", "clock")]
    summary = {"started_utc": screen.utc(), "editions": {}}
    tick = perf_counter()
    for language, data in pairs.items():
        used = set()
        for prior, key in zip(earlier, ("records", "rows")):
            for row in prior["editions"][language][key]:
                used.update((rune, start // 136) for rune, start, _ in row["specs"])
        runes = replay.book_runes(language, report["editions"][language]["source"])
        features, matched_runs, exact_counts, matched_joins, rank_checks = 0, 0, 0, 0, 0
        for row in data:
            for rune, start, _ in row["specs"]:
                tile = rune, start // 136
                assert tile not in used
                used.add(tile)
            if row["status"] != "ok":
                continue
            assert row["id"] < 2 * HALF
            # Reuse the independent known-source replay with an identical histogram
            # twin, then verify the transition control's distinct invariants below.
            original = {**row, "template": row["edited"]}
            checked, _ = replay.paired_audit(original, canonical, masks, language, runes, HALF)
            rank_checks += checked
            assert {g for body in row["edges"] for g in body} == set(range(83))
            raw_hamming = 0
            rank_versions = {"edited": [], "edges": []}
            for body, (mask, source) in enumerate(zip(masks, canonical)):
                first, second = row["edited"][body], row["edges"][body]
                assert all(a != b for a, b in zip(second, second[1:]))
                assert all(first[i] == second[i] == glyph for i, glyph in enumerate(source) if mask[i])
                raw_hamming += sum(a != b for a, b in zip(first, second))
                rank = [bytes((glyph - i) % 83 for i, glyph in enumerate(p)) for p in (first, second)]
                for arm, values in zip(rank_versions, rank):
                    rank_versions[arm].append(values)
                free_pieces = []
                for i, fixed in enumerate(mask):
                    if fixed:
                        continue
                    if i == 0 or mask[i - 1]:
                        free_pieces.append([i])
                    else:
                        free_pieces[-1].append(i)
                counts = row["fiber_sizes"][body]
                assert len(free_pieces) == len(counts)
                for sites, count in zip(free_pieces, counts):
                    left, right = [bytes(p[i] for i in sites) for p in rank]
                    assert Counter(left) == Counter(right)
                    assert left[0] == right[0] and left[-1] == right[-1]
                    assert Counter(zip(left, left[1:])) == Counter(zip(right, right[1:]))
                    matched_runs += 1
                    for i in (sites[0] - 1, sites[-1]):
                        if 0 <= i < len(first) - 1:
                            assert first[i:i + 2] == second[i:i + 2]
                            matched_joins += 1
                    if len(left) <= 9 or count <= 4:
                        verify_small_counts(left, count)
                        exact_counts += 1
            assert raw_hamming == row["changed_sites"]
            for arm in rank_versions:
                for rep, wire in (("raw", row[arm]), ("inverse", rank_versions[arm])):
                    assert replay.direct_features(wire, masks)[0] == row["features"][arm][rep]
                    features += 1
        summary["editions"][language] = {
            "independent_feature_vectors": features, "matched_free_runs": matched_runs,
            "known_source_bodies": rank_checks, "matched_protected_boundary_edges": matched_joins,
            "independent_actual_small_fiber_counts": exact_counts,
        }
    summary["status"] = "pass"
    summary["runtime_seconds"] = perf_counter() - tick
    summary["ended_utc"] = screen.utc()
    screen.save_json(screen.RESULT / "transitions_replay.json", summary)
    print(json.dumps(summary, indent=2))


def run():
    start = screen.utc()
    tick = perf_counter()
    checks = finite_checks()
    layouts = screen.make_layout(screen.read_canonical())
    receipt = {"started_utc": start, "finite_control": checks, "editions": {}}
    packets = {}
    for language in screen.ALPHABETS:
        runes, source = screen.read_runes(language)
        first = clock.fresh_windows(language, runes, "train", range(25), skip=432, count=HALF, seed_fn=stream)
        second = clock.fresh_windows(language, runes, "hold", range(25, 50), skip=432, count=HALF, seed_fn=stream)
        rows = [case(language, j, spec, runes, layouts) for j, spec in enumerate(first + second)]
        scores = {rep: clock.compare(rows, "edges", rep, half=HALF, minimum=24) for rep in clock.REPRESENTATIONS}
        movement = [row["changed_sites"] for row in rows[HALF:] if row["status"] == "ok"]
        receipt["editions"][language] = {
            "source": source, "scores": scores,
            "held_out_movement": {"at_least_112": sum(k >= 112 for k in movement), "total": len(movement),
                                  "min": min(movement, default=None), "max": max(movement, default=None),
                                  "median": median(movement) if movement else None},
            "rows": [{key: value for key, value in row.items()
                      if key not in ("edited", "edges", "rank_images", "edits", "fiber_sizes")} for row in rows],
        }
        packets[language] = rows
    receipt["bulk"] = screen.seal_packets("transitions", packets)
    receipt["runtime_seconds"] = perf_counter() - tick
    receipt["ended_utc"] = screen.utc()
    screen.save_json(screen.RESULT / "transitions.json", receipt)
    print(json.dumps({language: {rep: score.get("splits", {}).get("hold", score)
                                  for rep, score in data["scores"].items()}
                      for language, data in receipt["editions"].items()}, indent=2))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("run", "replay"))
    options = parser.parse_args()
    if options.phase == "run":
        run()
    else:
        independent_replay()
