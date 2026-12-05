"""Audit score aliases and count phase-preserving Euler trails exactly."""

from collections import Counter, defaultdict
from itertools import product
from math import factorial, prod
from statistics import median
from time import perf_counter
import json

from replay350 import BULK, RESULTS, ROOT, HEAD, PERIOD, SOURCES, compare_ticket, digest, load


def lifted(panel):
    return tuple(((position - 1) % PERIOD, panel[position]) for position in range(HEAD - 1, len(panel)))


def bareiss(matrix):
    """Integer determinant with exact divisions at every elimination step."""
    if not matrix:
        return 1
    size = len(matrix)
    previous, sign = 1, 1
    for column in range(size - 1):
        if matrix[column][column] == 0:
            next_row = next((row for row in range(column + 1, size) if matrix[row][column]), None)
            if next_row is None:
                return 0
            matrix[column], matrix[next_row] = matrix[next_row], matrix[column]
            sign *= -1
        pivot = matrix[column][column]
        pivot_row = matrix[column]
        for row in range(column + 1, size):
            current = matrix[row]
            leading = current[column]
            for index in range(column + 1, size):
                numerator = pivot * current[index] - leading * pivot_row[index]
                current[index], remainder = divmod(numerator, previous)
                assert remainder == 0
            current[column] = 0
        previous = pivot
    return sign * matrix[-1][-1]


def tree_enumeration(arcs, vertices, root, cap):
    edges = [[(b, count) for (a, b), count in arcs.items() if a == v and b != a] for v in vertices]
    menu = prod(map(len, edges))
    if menu > cap:
        return None, menu
    total = 0
    for assignment in product(*edges):
        successors = {vertex: destination for vertex, (destination, _) in zip(vertices, assignment)}
        reached = {root}
        for vertex in vertices:
            path = set()
            while vertex not in reached and vertex not in path:
                path.add(vertex)
                vertex = successors[vertex]
            if vertex in path:
                break
            reached.update(path)
        else:
            total += prod(count for _, count in assignment)
    return total, menu


def distinct_trails(nodes, tree_cap=100_000):
    root = nodes[-1]
    others = sorted(set(nodes[:-1]) - {root})
    arcs = Counter(zip(nodes, nodes[1:]))
    departures = Counter(nodes[:-1])
    reduced = [[(departures[a] if a == b else 0) - arcs[a, b] for b in others] for a in others]
    trees = bareiss(reduced)
    enumerated, menu = tree_enumeration(arcs, others, root, tree_cap)
    assert trees >= 1 and (enumerated is None or enumerated == trees)
    labelled = trees * factorial(departures[root]) * prod(factorial(departures[a] - 1) for a in others)
    unlabelled, remainder = divmod(labelled, prod(factorial(n) for n in arcs.values()))
    assert remainder == 0 and unlabelled >= 1
    return unlabelled, enumerated is not None, menu


def enumerate_trails(nodes):
    arcs = Counter(zip(nodes, nodes[1:]))
    successors = defaultdict(set)
    for a, b in arcs:
        successors[a].add(b)

    def visit(source, remaining):
        if remaining == 0:
            return int(source == nodes[-1])
        total = 0
        for target in successors[source]:
            if arcs[source, target]:
                arcs[source, target] -= 1
                total += visit(target, remaining - 1)
                arcs[source, target] += 1
        return total

    return visit(nodes[0], len(nodes) - 1)


def tiny_audit():
    count = nontrivial = maximum = 0
    for length in range(2, 9):
        for glyphs in product(range(2), repeat=length):
            nodes = tuple((index % 2, glyph) for index, glyph in enumerate(glyphs))
            distinct, enumerated, _ = distinct_trails(nodes)
            assert enumerated and distinct == enumerate_trails(nodes)
            count += 1
            nontrivial += distinct > 1
            maximum = max(maximum, distinct)
    return {"series": count, "multiple_trails": nontrivial, "max_trails": maximum}


def compare(original, twin, arm):
    bodies = []
    for a, b in zip(original, twin):
        assert len(a) == len(b) and a[:HEAD] == b[:HEAD] and a[-1] == b[-1]
        assert Counter(a) == Counter(b)
        assert all(g != h for g, h in zip(b, b[1:]))
        la, lb = lifted(a), lifted(b)
        assert Counter(la) == Counter(lb)
        old = Counter(zip(a, a[1:]))
        new = Counter(zip(b, b[1:]))
        bigram_changes = len(a) - 1 - sum((old & new).values())
        changed = sum(x != y for x, y in zip(a, b))
        item = {"mutable": len(a) - HEAD - 1, "changed": changed,
                "directed_bigram_changes": bigram_changes}
        if arm == "lifted":
            assert bigram_changes == 0
            assert Counter(zip(la, la[1:])) == Counter(zip(lb, lb[1:]))
            trails, enumerated, menu = distinct_trails(la)
            assert changed == 0 or trails > 1
            item.update({"trails": trails, "tree_enumerated": enumerated, "tree_menu": menu})
        bodies.append(item)
    return bodies


def main():
    begin = perf_counter()
    public = BULK / "phase_packets.json"
    scores = RESULTS / "phase_scores.json"
    seal = load(RESULTS / "phase_seal.json")
    assert digest(public) == seal["packets_sha256"] and digest(scores) == seal["scores_sha256"]
    assert digest(ROOT / "scripts/work/W350/score350.py") == seal["scorer_sha256"]
    for filename, pin in load(RESULTS / "phase_freeze.json")["sha256"].items():
        assert digest(ROOT / filename) == pin, filename
    originals = {row["id"]: row for row in load(BULK / "primary_packets.json")}
    original_scores = {row["id"]: row for row in load(RESULTS / "primary_scores.json")}
    packets = {row["id"]: row for row in load(public)}
    sealed = {row["id"]: row for row in load(scores)}
    assert packets.keys() == sealed.keys() and len(packets) == seal["tickets"]

    manifest = BULK / "phase_answers.json"
    generation = load(BULK / "phase_generation.json")
    assert digest(manifest) == generation["manifest_sha256"]
    assert digest(public) == generation["public_sha256"]
    cases = load(manifest)
    assert {case["id"] for case in cases} == packets.keys() and len(cases) == 64
    max_difference = max_replay_error = 0.0
    for case in cases:
        packet, baseline = packets[case["id"]], originals[case["primary_id"]]
        row, expected = sealed[case["id"]], original_scores[case["primary_id"]]
        assert packet["matchings"] == baseline["matchings"]
        assert row["histograms_sha256"] == expected["histograms_sha256"]
        max_difference = max(max_difference, *(abs(x - y) for x, y in zip(row["log_probabilities"],
                                                                          expected["log_probabilities"])))
        _, error = compare_ticket(packet, row)
        max_replay_error = max(max_replay_error, error)
        case["bodies"] = compare(baseline["panels"], packet["panels"], case["arm"])
        case["changed"] = sum(body["changed"] for body in case["bodies"])
        case["mutable"] = sum(body["mutable"] for body in case["bodies"])
        case["bigram_changes"] = sum(body["directed_bigram_changes"] for body in case["bodies"])
    assert max_difference < 1e-10
    summary = {}
    for language in SOURCES:
        summary[language] = {}
        for arm in ("phase", "lifted"):
            matched = [case for case in cases if case["language"] == language and case["arm"] == arm]
            bodies = [body for case in matched for body in case["bodies"]]
            stats = {"packets": len(matched), "caps": sum(None in case["body_attempts"] for case in matched),
                     "mutable": matched[0]["mutable"],
                     "moved_median": median(case["changed"] for case in matched),
                     "moved_range": [min(case["changed"] for case in matched), max(case["changed"] for case in matched)],
                     "minimum_25pct_count": sum(4 * case["changed"] >= case["mutable"] for case in matched),
                     "bigram_changes_median": median(case["bigram_changes"] for case in matched)}
            if arm == "lifted":
                stats.update({"movable_bodies": sum(body["trails"] > 1 for body in bodies),
                              "actually_moved_bodies": sum(body["changed"] > 0 for body in bodies),
                              "largest_trail_count": max(body["trails"] for body in bodies),
                              "enumerated_trees": sum(body["tree_enumerated"] for body in bodies)})
            summary[language][arm] = stats
    output = {"summary": summary, "cases": cases, "generation": generation, "tiny": tiny_audit(),
              "max_score_change": max_difference, "max_independent_score_error": max_replay_error,
              "replay_seconds": perf_counter() - begin, "verified_scores": len(cases) * 41}
    with (RESULTS / "phase_audit.json").open("x", encoding="utf-8") as handle:
        json.dump(output, handle, separators=(",", ":"), allow_nan=False)
        handle.write("\n")
    print(json.dumps({key: value for key, value in output.items() if key != "cases"}, indent=2))


if __name__ == "__main__":
    main()
