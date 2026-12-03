"""Verify exact and one-erasure source compatibility under two triangle clocks."""

import json
import random
from collections import Counter
from itertools import combinations, product
from time import perf_counter

from scripts.work.W200 import protocol as p
from scripts.work.W200.replay import clock_time, physical_rows


Q = 83
TRACT_LINES = {"before_jaw": (0, 1), "jaw_after": (1, 2), "jaw": (1,)}


def geometry(glyphs):
    """Coefficients of the clock differences for same-direction cells."""
    up_prefix = [0]
    for _, direction in glyphs:
        up_prefix.append(up_prefix[-1] + (direction == 0))
    for j, (right, rdir) in enumerate(glyphs):
        for i, (left, ldir) in enumerate(glyphs[:j]):
            if ldir == rdir:
                up = up_prefix[j] - up_prefix[i]
                yield i, j, up, j - i - up, (right - left) % Q


def legal_rate(rules, skip):
    """Use one or two independent equalities to describe the feasible rates."""
    active = [rule for rule in rules if skip not in rule[:2]]
    equations = [(up, down, rhs) for _, _, up, down, rhs, equal in active if equal]
    if not equations:
        candidates = product(range(Q), repeat=2)
    else:
        x, y, rhs = equations[0]
        independent = next(((u, d, r) for u, d, r in equations
                            if (x * d - y * u) % Q), None)
        if independent is not None:
            u, d, r = independent
            scale = pow((x * d - y * u) % Q, -1, Q)
            candidates = [((rhs * d - y * r) * scale % Q, (x * r - rhs * u) * scale % Q)]
        elif all((x * d - y * u) % Q == 0 for _, _, u, d, _, _ in active):
            # Every tested expression is fixed on the line of solutions.
            candidates = [(0, rhs * pow(y, -1, Q) % Q)] if y else [(rhs * pow(x, -1, Q) % Q, 0)]
        elif y:
            reciprocal = pow(y, -1, Q)
            candidates = ((a, (rhs - x * a) * reciprocal % Q) for a in range(Q))
        else:
            a = rhs * pow(x, -1, Q) % Q
            candidates = ((a, b) for b in range(Q))
    for a, b in candidates:
        if all(((up * a + down * b - rhs) % Q == 0) == eq
               for _, _, up, down, rhs, eq in active):
            return True
    return False


def witness(rules):
    """Find a small repeated-letter contradiction, when available."""
    coefficients = {}
    for i, j, up, down, rhs, equal in rules:
        if not equal:
            continue
        scale = pow(up or down, -1, Q)
        row = up * scale % Q, down * scale % Q
        target = rhs * scale % Q
        first = coefficients.setdefault(row, (target, i, j))
        if first[0] != target:
            return first[1], first[2], i, j
    return None


def analytic(text, coefficients):
    rules = [row + (text[row[0]] == text[row[1]],) for row in coefficients]
    obstruction = witness(rules)
    if obstruction is None and legal_rate(rules, -1):
        return True, True
    # Any repair must touch a position in the contradictory pair of equations.
    endpoints = set(obstruction) if obstruction is not None else range(len(text))
    return False, any(legal_rate(rules, skip) for skip in endpoints)


def enumerate_rates(text, glyphs):
    """Enumerate all rates, checking directly for a conflicting pair of cells."""
    bare = [value for value, _ in glyphs]
    types = [direction for _, direction in glyphs]
    same_direction = [(i, j, text[i] == text[j]) for j in range(len(text))
                      for i in range(j) if types[i] == types[j]]
    alternate = all(a != b for a, b in zip(types, types[1:]))
    if alternate:
        # Contributions from either step occur equally often between cells of the same type.
        slopes = ((s, 0) for s in range(Q))
    else:
        slopes = product(range(Q), repeat=2)
    exact, one_erasure = False, False
    evaluated = 0
    for steps in slopes:
        evaluated += 1
        ranks = []
        accumulated = 0
        for value, direction in zip(bare, types):
            ranks.append((value - accumulated) % Q)
            accumulated += steps[direction]
        repair = None
        for i, j, equal in same_direction:
            if (ranks[i] == ranks[j]) == equal:
                continue
            if repair is None:
                repair = {i, j}
            else:
                repair.intersection_update((i, j))
            if not repair:
                break
        exact |= repair is None
        one_erasure |= repair is None or bool(repair)
    return (exact, one_erasure), evaluated


def typed_values(body_rows):
    return {panel: [(int("".join(map(str, cell["digits"])), 5), int(cell["type"] == "down"))
                    for cell in rows] for panel, rows in body_rows.items()}


def make_menu(bundle, passages, bodies):
    placements = {}
    windows = {}
    for tract, line_ids in TRACT_LINES.items():
        length = sum(len(bundle[i]) for i in line_ids)
        first = len(bundle[line_ids[0]])
        entries = []
        for passage, legs in passages.items():
            halves = []
            for leg in legs:
                start_limit = min(leg.end - first, len(bodies[leg.panel]) - length)
                choices = []
                for anchor in range(leg.start, start_limit + 1):
                    start = anchor
                    keys = []
                    for index in line_ids:
                        key = index, leg.panel, start
                        stop = start + len(bundle[index])
                        windows.setdefault(key, bodies[leg.panel][start:stop])
                        keys.append(key)
                        start = stop
                    choices.append(keys)
                halves.append(choices)
            entries.append((passage, halves))
        placements[tract] = entries
    return placements, windows


def combine(placements, line_scores):
    summaries = {}
    for tract, entries in placements.items():
        total, consistent, erased = 0, 0, 0
        for _, halves in entries:
            leg_counts = []
            for choices in halves:
                exact = sum(all(line_scores[key][0] for key in option) for option in choices)
                damage = sum(all(line_scores[key][1] for key in option) for option in choices)
                leg_counts.append((len(choices), exact, damage))
            a, b = leg_counts
            total += a[0] * b[0]
            consistent += a[1] * b[1]
            erased += a[2] * b[2]
        summaries[tract] = {"placements": total, "exact": consistent, "at_most_one_erasure": erased}
    return summaries


def reverse_count(bundle, passages, bodies, line_scores):
    """Rebuild the placement counts directly from the scored starts."""
    counts = {}
    sizes = [len(line) for line in bundle]
    for tract, ids in TRACT_LINES.items():
        summaries = Counter()
        for paired_legs in passages.values():
            halves = []
            for region in paired_legs:
                choices = []
                for position in range(region.start, region.end):
                    if position + sizes[ids[0]] > region.end:
                        continue
                    if position + sum(sizes[i] for i in ids) > len(bodies[region.panel]):
                        continue
                    values = []
                    for index in ids:
                        values.append(line_scores[(index, region.panel, position)])
                        position += sizes[index]
                    choices.append(values)
                halves.append(choices)
            for left, right in product(*halves):
                both = left + right
                summaries["placements"] += 1
                summaries["exact"] += all(row[0] for row in both)
                summaries["at_most_one_erasure"] += all(row[1] for row in both)
        counts[tract] = dict(summaries)
    return counts


def control_glyphs(rng, text, alternate):
    mix = (0, 0, 1, 0, 1, 1)
    shapes = [(i % 2 if alternate else mix[i % len(mix)]) for i in range(len(text))]
    letters = sorted(set(text))
    for _ in range(10000):
        rates = rng.sample(range(Q), k=2)
        charts = [dict(zip(letters, rng.sample(range(Q), k=len(letters)))) for _ in range(2)]
        result = []
        clock = rng.randrange(Q)
        for letter, direction in zip(text, shapes):
            result.append(((charts[direction][letter] + clock) % Q, direction))
            clock += rates[direction]
        if all(a != b for (a, _), (b, _) in zip(result, result[1:])):
            return result, rates
    raise RuntimeError("The fixed synthetic no-double draw did not complete")


def edited(glyphs, edits):
    changed = list(glyphs)
    for at, amount in edits:
        value, shape = glyphs[at]
        changed[at] = ((value + amount) % Q, shape)
    return changed


def controls(bundle):
    rng = random.Random(200083)
    checks = Counter()
    for text in bundle:
        same = [(i, j) for j in range(len(text)) for i in range(j)
                if (j - i) % 2 == 0 and text[i] == text[j]]
        disjoint = next(pairs for pairs in combinations(same, 4)
                        if len({cell for pair in pairs for cell in pair}) == 8)
        damaged_at = disjoint[0][1]
        for index in range(8):
            raw, rates = control_glyphs(rng, text, alternate=index < 4)
            equations = list(geometry(raw))
            if not all(((u * rates[0] + d * rates[1] - rhs) % Q == 0) == (text[i] == text[j])
                       for i, j, u, d, rhs in equations):
                raise ValueError("The supplied triangle rates disagree with their chart")
            damaged = edited(raw, [(damaged_at, 1)])
            for name, glyphs in (("positive", raw), ("one_damage", damaged)):
                analytic_score = analytic(text, list(geometry(glyphs)))
                independent, _ = enumerate_rates(text, glyphs)
                meets_rule = independent == (True, True) if name == "positive" else independent[1]
                if analytic_score != independent or not meets_rule:
                    raise ValueError(f"{name} triangle-clock control failed: {analytic_score}, {independent}")
                checks[name] += 1
                if name == "one_damage":
                    checks["one_damage_exact_rejected"] += not independent[0]
            raw, _ = control_glyphs(rng, text, alternate=True)
            (a, b), (c, d) = disjoint[:2]
            obstruction = edited(raw, [(b, (b - a) // 2), (d, d - c)])
            analytic_score = analytic(text, list(geometry(obstruction)))
            independent, _ = enumerate_rates(text, obstruction)
            if (analytic_score, independent) != ((False, False), (False, False)):
                raise ValueError("Double damage was not rejected by both methods")
            checks["disjoint_contradictions"] += 1
    return checks


def main(output_path=None):
    started, wall = clock_time(), perf_counter()
    _, bundle, _ = p.source_lines()
    checks = controls(bundle)
    passages = p.passages_from_atlas()
    bodies = typed_values(physical_rows())
    placements, windows = make_menu(bundle, passages, bodies)
    rates_tested = 0
    scores = {}
    per_line = {i: Counter() for i in range(len(bundle))}
    geometries = {key: list(geometry(glyphs)) for key, glyphs in windows.items()}
    for key, glyphs in windows.items():
        i, _, _ = key
        expected = analytic(bundle[i], geometries[key])
        seen, trials = enumerate_rates(bundle[i], glyphs)
        if expected != seen:
            raise ValueError(f"Single-line replay disagrees for {key}")
        rates_tested += trials
        scores[key] = seen
        per_line[i]["windows"] += 1
        per_line[i]["nonalternating"] += trials == Q * Q
        per_line[i]["exact"] += seen[0]
        per_line[i]["at_most_one_erasure"] += seen[1]
    summary = combine(placements, scores)
    if summary != reverse_count(bundle, passages, bodies, scores):
        raise ValueError("Pair eligibility and compatibility totals disagree")

    receipt = json.loads((p.RESULTS / "SCREEN.json").read_text(encoding="utf-8"))
    nulls = []
    for trial in receipt["nulls"]["runs"]["draws"]:
        shuffled = trial["lines"]
        replayed = {key: analytic(shuffled[key[0]], pairs) for key, pairs in geometries.items()}
        nulls.append(combine(placements, replayed))
    if len(nulls) != 399:
        raise ValueError("Incomplete follow-up null menu")
    result = {
        "started_utc": started, "finished_utc": clock_time(), "seconds": perf_counter() - wall,
        "controls": checks, "line_windows": per_line, "independent_rate_evaluations": rates_tested,
        "summary": summary, "nulls": nulls,
    }
    destination = output_path if output_path is not None else p.RESULTS / "TRIANGLE_CLOCK.json"
    with destination.open("x", encoding="utf-8") as output:
        json.dump(result, output, ensure_ascii=False, separators=(",", ":"))
        output.write("\n")
    print(json.dumps({key: value for key, value in result.items() if key != "nulls"}, indent=2))


if __name__ == "__main__":
    main()
