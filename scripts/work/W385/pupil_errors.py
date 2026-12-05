"""Bounded one-pupil error certificates and conditional additive near-fit nulls."""

from collections import Counter
from itertools import combinations, product
from random import Random
from time import perf_counter

import additive
import alternatives as alt
import clock_nulls
import replay
import replay_additive
import replay_alternatives
import screen


def pupils(rank):
    high, remainder = divmod(rank, 25)
    middle, low = divmod(remainder, 5)
    return high, middle, low


def variants(rank):
    return sorted({rank + (value - digit) * weight
                   for digit, weight in zip(pupils(rank), (25, 5, 1))
                   for value in range(5) if value != digit and 0 <= rank + (value - digit) * weight < 83})


def independent_variants(rank):
    digits = f"{rank // 25}{rank // 5 % 5}{rank % 5}"
    return [other for other in range(83)
            if sum(a != b for a, b in zip(digits, f"{other // 25}{other // 5 % 5}{other % 5}")) == 1]


def physical_search(bodies, site, fork, minimum, alternate=False):
    edges = additive.derive_edges(bodies, site)
    if alternate:
        left, right = replay_alternatives.absolute_cells(screen.SOURCE, site, bodies)
        edges = [(t, left[t][0], right[t][0], (left[t][1] - right[t][1]) % 83)
                 for t in sorted(left.keys() & right.keys())]
        feasible = lambda rows: replay_additive.gaussian(rows, additive.LETTERS, 83)
        replacement = independent_variants
    else:
        feasible = lambda rows: additive.contradiction(rows)[0] is None
        replacement = variants
    (p, _), (q, _) = site
    candidate_cells = [(actor, t) for t, *_ in edges if t > fork for actor in (p, q)]
    choices = {(panel, t): replacement(bodies[panel][t]) for panel, t in candidate_cells}
    needed = {t for t, a, b, d in edges if (a == b) != (d == 0)}
    possible_sets = 0
    rank_tests = 0
    for k in range(minimum, 3):
        for selected in combinations(candidate_cells, k):
            times = {t for _, t in selected}
            if needed - times or not feasible([edge for edge in edges if edge[0] not in times]):
                continue
            possible_sets += 1
            for changed in product(*(choices[cell] for cell in selected)):
                rank_tests += 1
                correction = dict(zip(selected, changed))
                if any(correction.get((panel, t + step), bodies[panel][t + step]) == g
                       for (panel, t), g in correction.items() for step in (-1, 1)):
                    continue
                edited = [(t, a, b, (correction.get((p, t), bodies[p][t]) -
                                     correction.get((q, t), bodies[q][t])) % 83) for t, a, b, _ in edges]
                if feasible(edited):
                    return k, possible_sets, rank_tests
    return None, possible_sets, rank_tests


def physical_controls(eye):
    truth = replay_alternatives.pair_forks(eye)
    cross = {(p, q): fork for (p, q), fork in truth.items() if fork in (20, 24)}
    found = Counter()
    saved = replay.load("additive_controls.json")
    for ticket in saved["tickets"]:
        for trial in ticket["trials"]:
            kind = trial["kind"]
            if kind == "positive":
                continue
            site = tuple(tuple(leg) for leg in ticket["site"])
            (p, _), (q, _) = site
            fork = cross[p, q]
            planted, _, _ = additive.carrier(site, ticket["seeds"][0])
            for t in trial["edits"]:
                body = planted[q]
                blocked = {body[t - 1], body[t + 1], planted[p][t]}
                body[t] = next(v for v in variants(body[t]) if v not in blocked)
            replay_alternatives.audit_corpus_packet(planted, truth)
            answer = additive.grade(planted, site)
            assert answer[3] == len(trial["edits"])
            if kind == "cycle_edit":
                assert answer[0] == 0
            observed = physical_search(planted, site, fork, answer[3])
            audited = physical_search(planted, site, fork, answer[3], alternate=True)
            assert observed[0] == audited[0] == answer[3]
            found[kind] += 1
    return found


def near_score(bodies, rules):
    value = 0
    for site, _, anchor, _, _ in rules:
        (p, _), (q, _) = site
        mismatches = [t for t, a, b in anchor if (a == b) != (bodies[p][t] == bodies[q][t])]
        if len(mismatches) > 1:
            continue
        edges = [(t, a, b, (bodies[p][t] - bodies[q][t]) % 83) for t, a, b in anchor]
        solved = additive.with_repairs(edges, mismatches, 1 - len(mismatches))
        value += solved is not None
    return value


def near_replay(bodies, rules):
    equal = {}
    for p, q in {(site[0][0], site[1][0]) for site, *_ in rules}:
        equal[p, q] = sum(1 << t for t, (g, k) in enumerate(zip(bodies[p], bodies[q])) if g == k)
    value = 0
    for site, _, anchor, domain, expected in rules:
        (p, _), (q, _) = site
        mask = equal[p, q] & domain ^ expected
        if mask & (mask - 1):
            continue
        edges = [(t, a, b, (bodies[p][t] - bodies[q][t]) % 83) for t, a, b in anchor]
        if mask:
            required = mask.bit_length() - 1
            value += replay_additive.gaussian([edge for edge in edges if edge[0] != required], additive.LETTERS, 83)
        else:
            if replay_additive.gaussian(edges, additive.LETTERS, 83):
                value += 1
            else:
                value += any(replay_additive.gaussian(edges[:i] + edges[i + 1:], additive.LETTERS, 83)
                             for i in range(len(edges)))
    return value


def compare_nulls(bodies, menu, eye):
    rules = []
    for site, fork, _ in menu:
        (p, h), (q, c) = site
        anchor = [(t, alt.H[t - h], alt.C[t - c]) for t in alt.overlapping(site)]
        fixed_mismatches = sum((a == b) != (bodies[p][t] == bodies[q][t]) for t, a, b in anchor if t < clock_nulls.HEAD)
        if fixed_mismatches <= 1:
            domain = sum(1 << t for t, _, _ in anchor)
            expected = sum(1 << t for t, a, b in anchor if a == b)
            rules.append((site, fork, anchor, domain, expected))
    assert eye == near_score(bodies, rules) == near_replay(bodies, rules)
    results = {}
    for kind, seed, shuffle in (("positions", 3853855, clock_nulls.shuffled_tail),
                                ("glyph_names", 3853856, clock_nulls.renamed_tail)):
        rng = Random(seed)
        scores = []
        for _ in range(clock_nulls.DRAWS):
            packet = {p: shuffle(body, rng)[0] for p, body in bodies.items()}
            for panel, original in bodies.items():
                observed = packet[panel]
                assert len(original) == len(observed) and observed[:25] == original[:25]
                assert all(a != b for a, b in zip(observed, observed[1:]))
                if kind == "positions":
                    assert Counter(observed) == Counter(original)
                else:
                    assert replay.relative_history(observed) == replay.relative_history(original)
            score = near_score(packet, rules)
            assert score == near_replay(packet, rules)
            scores.append(score)
        p = alt.rounded_tail(eye, scores)
        results[kind] = {"seed": seed, "raw_p": p, "adjusted_p": min(1.0, 2 * p), "scores": scores,
                         "histogram": sorted(Counter(scores).items())}
    return {"head_eligible_sites": len(rules), "eye": eye, "results": results}


def main():
    start = perf_counter()
    for rank in range(83):
        assert variants(rank) == independent_variants(rank)
    observed = {p: tuple(body) for p, body in replay.physical_csv().items()}
    menu = alt.all_sites()
    saved = replay.load("additive_eyes.json")
    controls = physical_controls(observed)
    details = []
    for (site, fork, group), record in zip(menu, saved["rows"]):
        if record[3] is None:
            continue
        direct = physical_search(observed, site, fork, record[3])
        check = physical_search(observed, site, fork, record[3], alternate=True)
        assert direct == check
        details.append({"site": site, "group": group, "relaxed_minimum": record[3],
                        "pupil_minimum": direct[0], "coordinate_sets": direct[1], "rank_options_tested": direct[2]})
    eye = sum(record[3] is not None and record[3] <= 1 for record in saved["rows"])
    null = compare_nulls(observed, menu, eye)
    receipt = {"controls": controls, "physical": details, "near_null": null, "seconds": perf_counter() - start}
    screen.write("pupil_errors.json", receipt)
    print(receipt["seconds"])


if __name__ == "__main__":
    main()
