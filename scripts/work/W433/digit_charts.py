"""Finite charts induced by common relabelings of the physical trigram digits."""

from itertools import permutations, product
import json
import random
from time import perf_counter, process_time

import model
from palette import choose_rows
import replay
from run import CARRIERS, P, RESULTS, SEED, carrier_rows, corpus, observation_edges, save, utc


def digit_tuple(glyph):
    return glyph // 25, glyph // 5 % 5, glyph % 5


def rank_chart(place, orientation):
    triples = [digit_tuple(glyph) for glyph in range(P)]
    order = sorted(range(P), key=lambda g: tuple(orientation[triples[g][i]] for i in place))
    return tuple(order.index(g) for g in range(P))


def count_rank(place, orientation, physical_digits):
    tags = []
    for g in range(P):
        digits = physical_digits[g]
        a, b, c = [orientation[digits[i]] for i in place]
        tags.append(a * 25 + b * 5 + c)
    assert len(set(tags)) == P
    return tuple(sum(other < v for other in tags) for v in tags)


def canonical(chart):
    factor = pow((chart[1] - chart[0]) % P, -1, P)
    return tuple(((v - chart[0]) * factor) % P for v in chart)


def charts(physical_digits):
    classes = {}
    seen = set()
    for place, orientation in product(permutations(range(3)), permutations(range(5))):
        chart = rank_chart(place, orientation)
        assert chart == count_rank(place, orientation, physical_digits)
        assert set(chart) == set(range(P))
        seen.add(chart)
        key = canonical(chart)
        classes.setdefault(key, []).append((place, orientation, chart))
    return len(seen), classes


def sparse_support(rows, p, k):
    """Check a size-k palette relaxation by recursively OR-ing translated supports."""
    full = model.universe(p)
    allowed = []
    for row in rows[1:]:
        raw = model.mask_of(row)
        allowed.append(tuple((raw << u | raw >> (p - u)) & full for u in range(p)))

    def visit(depth, union):
        if model.size(union) > k:
            return False
        if depth == len(allowed):
            return True
        return any(visit(depth + 1, union | mask) for mask in allowed[depth])

    return visit(0, model.mask_of(rows[0]))


def independent_support(rows, p, k):
    """Literal set-union thresholds for the first two, three and four rows."""
    first = rows[0]
    if len(first) > k:
        return False
    shifted = [[{(s + a) % p for s in row} for a in range(p)] for row in rows[1:]]
    current = {frozenset(first)}
    for number, next_row in enumerate(shifted, 1):
        passing = set()
        at_end = number == len(shifted)
        for previous in current:
            for alternative in next_row:
                combined = previous | alternative
                if len(combined) <= k:
                    if at_end:
                        return True
                    passing.add(combined)
        if not passing:
            return False
        current = passing
    return bool(current)


def mapped_support(packet, chart, trim):
    transformed = [[chart[g] for g in body] for body in packet]
    left = model.supports(observation_edges(transformed, trim), P)
    right = replay.counted_support(transformed, trim, P)
    assert left == {d: set(c) for d, c in right.items()}
    return left


def decide(support, k):
    chosen = choose_rows(support)
    rows = [support[d] for d in chosen]
    passes = []
    for length in range(1, len(rows) + 1):
        prefix = rows[:length]
        viable = sparse_support(prefix, P, k)
        assert viable == independent_support(prefix, P, k)
        passes.append(viable)
        if not viable:
            break
    return {"passing": passes[-1], "decisive_d": chosen[:len(passes)],
            "predecessors": [sorted(row) for row in rows[:len(passes)]]}


def control_replay(cases, menu):
    rng = random.Random(SEED + 5)
    results = []
    for case in cases:
        if case["replicate"] != 1:
            continue
        selected = rng.choice(menu)
        place, orientation, chart = selected
        inverse = [chart.index(v) for v in range(P)]
        wire = [[inverse[s] for s in body] for body in case["packet"]]
        for trim in range(2):
            support = mapped_support(wire, chart, trim)
            k = case["width"]
            assert decide(support, k)["passing"]
            results.append({"case": case["sha256"], "trim": trim, "supplied_width": k,
                            "phase": place, "orientation": orientation})
    return results


def main():
    start, wall, cpu = utc(), perf_counter(), process_time()
    csv_rows = carrier_rows()
    messages = json.loads(CARRIERS[0].read_text())["messages"]
    physical = replay.read_eyes(messages, corpus.NAMES, csv_rows)
    packet = [[tri["value"] for tri in panel[1:]] for panel in physical]
    digits = {}
    for panel in physical:
        for tri in panel[1:]:
            g, row = tri["value"], tri["digits"]
            assert digits.setdefault(g, row) == row
    assert set(digits) == set(range(P))
    unique, classes = charts(digits)

    plants = json.loads((RESULTS / "plants.json").read_text())["positive_cases"]
    declarations = [item for variants in classes.values() for item in variants]
    declarations.sort(key=lambda item: (item[0], item[1]))
    checks = control_replay(plants, declarations)
    assert len(declarations) == 720
    rows = []
    for variants in classes.values():
        if process_time() - cpu > 900:
            break
        place, orientation, chart = variants[0]
        record = {"place": place, "orientation": orientation,
                  "declarations": [(p, o) for p, o, _ in variants], "scopes": []}
        for trim in range(2):
            support = mapped_support(packet, chart, trim)
            case = decide(support, 29)
            case["trim"] = trim
            record["scopes"].append(case)
        rows.append(record)
    save("digit_charts.json", {"declarations": len(declarations), "distinct_charts": unique,
                               "affine_classes": len(classes), "checked_classes": len(rows), "controls": checks, "scoped": rows,
                               "seed": SEED + 5, "start": start, "end": utc(),
                               "seconds": perf_counter() - wall,
                               "cpu_seconds": process_time() - cpu})
    for trim in range(2):
        passed = sum(row["scopes"][trim]["passing"] for row in rows)
        print("trim", trim, "passed", passed, "of", len(rows), "classes", unique, "charts")


if __name__ == "__main__":
    main()
