"""Fit circular reader differences by exact weighted agreement with clock noise."""
from collections import Counter, defaultdict
from itertools import combinations
from math import exp
from time import process_time

from ortools.sat.python import cp_model

from lr1776_data import N
from ls1748_data import LENGTHS
from nj1775_model import separated

LEVELS = (1027, 840, 720, 480, 240, 120, 60)
CLOCK_SUM_LIMIT = 116
BEST_SECONDS = 8
RUNNER_SECONDS = 4
SCALE = 1000


def cuts(total, shape):
    if shape == "whole":
        exposed = []
        for size in LENGTHS:
            exposed.append(min(size, total))
            total -= exposed[-1]
        return exposed
    assert shape == "prefix"
    published = {
        1027: list(LENGTHS),
        840: [78, 81, 96, 81, 114, 102, 97, 98, 93],
        720: [67, 70, 82, 69, 98, 87, 83, 84, 80],
    }
    if total in published:
        return published[total]
    # Extend the 1739 proportional allocation with largest remainders.
    products = [total * size for size in LENGTHS]
    exposed = [value // 1027 for value in products]
    order = sorted(range(len(LENGTHS)), key=lambda i: (-(products[i] % 1027), i))
    for i in order[:total - sum(exposed)]:
        exposed[i] += 1
    assert sum(exposed) == total
    return exposed


def events(packet, exposed):
    by_glyph = defaultdict(set)
    for text, glyphs, cut in zip(packet["crib"], packet["ciphertext"], exposed, strict=True):
        for clock, (letter, glyph) in enumerate(zip(text[:cut], glyphs[:cut], strict=True)):
            by_glyph[glyph].add((letter, clock))
    for cells in by_glyph.values():
        for (a, t), (b, u) in combinations(sorted(cells), 2):
            if a != b:
                yield a, b, t, u


def clock_weight(t, u):
    return round(SCALE * exp(-4 * (t + u) / N)) if t + u <= CLOCK_SUM_LIMIT else 0


def evidence(packet, exposed):
    votes = defaultdict(Counter)
    impossible = event_count = 0
    for a, b, t, u in events(packet, exposed):
        weight = clock_weight(t, u)
        if not weight:
            continue
        event_count += 1
        delta = (t - u) % N
        if delta in (0, 1, N - 1):
            impossible += weight
        else:
            votes[a, b][delta] += weight
    return dict(votes), impossible, event_count


def score(votes, sites):
    return sum(menu.get((sites[b] - sites[a]) % N, 0) for (a, b), menu in votes.items())


def greedy(votes, alphabet, n):
    sites = {0: 0}
    forbidden = {0, 1, n - 1}
    directions = defaultdict(dict)
    for (a, b), menu in votes.items():
        directions[a][b] = menu
        directions[b][a] = {(-delta) % n: weight for delta, weight in menu.items()}
    while len(sites) < alphabet:
        available = set(range(alphabet)) - sites.keys()
        letter = max(available, key=lambda x: (
            sum(max(menu.values()) for a, menu in directions[x].items() if a in sites), -x))
        site = max(set(range(n)) - forbidden, key=lambda x: (
            sum(menu.get((r - x) % n, 0) for a, r in sites.items()
                if (menu := directions[letter].get(a))), -x))
        sites[letter] = site
        forbidden.update({(site + shift) % n for shift in (-1, 0, 1)})
    return [sites[x] for x in range(alphabet)]


def make_model(votes, alphabet, n, *, max_violated_weight=None, total=None):
    model = cp_model.CpModel()
    sites = [model.new_int_var(0, n - 1, f"r_{x}") for x in range(alphabet)]
    neighbors = []
    model.add(sites[0] == 0)
    for x, site in enumerate(sites):
        neighbor = model.new_int_var(0, n - 1, f"after_{x}")
        wrap = model.new_bool_var(f"reader_wrap_{x}")
        model.add(neighbor == site + 1 - n * wrap)
        neighbors.append(neighbor)
    model.add_all_different(sites + neighbors)
    terms = []
    for (a, b), menu in sorted(votes.items()):
        delta = model.new_int_var(2, n - 2, f"delta_{a}_{b}")
        wrap = model.new_bool_var(f"wrap_{a}_{b}")
        model.add(delta == sites[b] - sites[a] + n * wrap)
        labels = []
        for offset, weight in sorted(menu.items()):
            agrees = model.new_bool_var(f"agrees_{a}_{b}_{offset}")
            model.add(delta == offset).only_enforce_if(agrees)
            model.add(delta != offset).only_enforce_if(~agrees)
            labels.append(agrees)
            terms.append(weight * agrees)
        model.add_at_most_one(labels)
    objective = sum(terms)
    if max_violated_weight is not None:
        model.add(objective >= total - max_violated_weight)
    model.maximize(objective)
    for site, hint in zip(sites, greedy(votes, alphabet, n), strict=True):
        model.add_hint(site, hint)
    return model, sites


def solve(model, sites, votes, n, cap):
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 1776
    solver.parameters.max_time_in_seconds = cap
    status = solver.solve(model)
    row = dict(status=solver.status_name(status), seconds=solver.wall_time,
               branches=solver.num_branches)
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        layout = [solver.value(site) for site in sites]
        objective = round(solver.objective_value)
        assert separated(layout, n) and layout[0] == 0 and objective == score(votes, layout)
        row.update(sites=layout, score=objective, upper=round(solver.best_objective_bound))
    return row


def complete(active, sites, alphabet, n):
    layout = dict(zip(active, sites, strict=True))
    forbidden = {(r + offset) % n for r in sites for offset in (-1, 0, 1)}
    for letter in range(alphabet):
        if letter not in layout:
            site = min(set(range(n)) - forbidden)
            layout[letter] = site
            forbidden.update({(site + shift) % n for shift in (-1, 0, 1)})
    return [(layout[letter] - layout[0]) % n for letter in range(alphabet)]


def fit(votes, impossible, alphabet=27, n=N, *, maximum_violation=None,
        best_seconds=BEST_SECONDS, runner_seconds=RUNNER_SECONDS):
    total = impossible + sum(sum(menu.values()) for menu in votes.values())
    independent_upper = sum(max(menu.values()) for menu in votes.values())
    scored = {letter for pair in votes for letter in pair}
    silent = sorted(set(range(alphabet)) - scored)
    # At fewer than 27 readers, the placed sites forbid at most 78 out
    # of 83 sites. Any partial independent bank extends by one more site.
    reduced = len(silent) >= 2 and 3 * (alphabet - 1) < n
    active = sorted(scored or {0}) if reduced else list(range(alphabet))
    index = {letter: j for j, letter in enumerate(active)}
    compressed = {(index[a], index[b]): menu for (a, b), menu in votes.items()}
    model, sites = make_model(compressed, len(active), n, max_violated_weight=maximum_violation, total=total)
    best = solve(model, sites, compressed, n, best_seconds)
    if reduced and "sites" in best:
        best["sites"] = complete(active, best["sites"], alphabet, n)
        assert separated(best["sites"], n) and score(votes, best["sites"]) == best["score"]
    result = dict(vote_weight=total, impossible_weight=impossible, pairwise_upper=independent_upper,
                  best=best, unique=None, margin=None, margin_lower=None, margin_upper=None,
                  unscored_letters=silent, optimization_sites=len(active))
    if "sites" not in best:
        return result
    best["upper"] = min(best["upper"], independent_upper)
    best["violation"] = total - best["score"]
    if len(silent) >= 2:
        a, b = silent[:2]
        layout = best["sites"].copy()
        layout[a], layout[b] = layout[b], layout[a]
        layout = [(r - layout[0]) % n for r in layout]
        assert layout != best["sites"] and score(votes, layout) == best["score"] and separated(layout, n)
        result.update(
            runner=dict(status="TIE_SYMMETRY", sites=layout, score=best["score"],
                        upper=best["upper"], violation=best["violation"], swapped=silent[:2]),
            selected_sites=best["sites"], unique=False, margin=0, margin_lower=0, margin_upper=0,
        )
        return result
    model.add_forbidden_assignments(sites, [best["sites"]])
    model.clear_hints()
    runner = solve(model, sites, votes, n, runner_seconds)
    result["runner"] = runner
    if "sites" not in runner:
        return result
    runner["upper"] = min(runner["upper"], independent_upper)
    runner["violation"] = total - runner["score"]
    # If the first search capped, the second search may improve its incumbent.
    if runner["score"] > best["score"]:
        result["better_runner_incumbent"] = True
        result["selected_sites"] = runner["sites"]
    else:
        result["selected_sites"] = best["sites"]
    global_upper = min(best["upper"], max(best["score"], runner["upper"]))
    strongest = max(best["score"], runner["score"])
    second = min(best["score"], runner["score"])
    result["margin_upper"] = global_upper - second
    if global_upper == strongest:
        if runner["score"] > best["score"]:
            # The second solve excluded the first layout, not its own ties.
            result["margin_lower"] = 0
        else:
            result["margin_lower"] = max(0, best["score"] - runner["upper"])
        if result["margin_upper"] == result["margin_lower"]:
            result["margin"] = result["margin_upper"]
        if result["margin_lower"] > 0:
            result["unique"] = True
        elif result["margin_upper"] == 0:
            result["unique"] = False
    else:
        result["margin_lower"] = 0
    return result


def infer(packet, exposed):
    start = process_time()
    votes, impossible, count = evidence(packet, exposed)
    result = fit(votes, impossible)
    result.setdefault("selected_sites", result["best"].get("sites"))
    result.update(weighted_events=count, cpu_seconds=process_time() - start, cuts=exposed,
                  supplied_letters_seen=sorted({x for text, n in zip(packet["crib"], exposed, strict=True)
                                                for x in text[:n]}))
    return result


def finite_checks():
    # Exhaustive ordered legal layouts at n=9, alphabet=3. Include one
    # tied optimum and one forbidden equation as fixed violation weight.
    from itertools import permutations

    rows = [(0, *p) for p in permutations(range(1, 9), 2) if separated((0, *p), 9)]
    series = [
        {},
        {(0, 1): {2: 4, 3: 2}, (0, 2): {5: 8}, (1, 2): {3: 5}},
        {(0, 1): {3: 4}, (0, 2): {6: 8}, (1, 2): {4: 5}},
    ]
    for votes in series:
        values = sorted((score(votes, row) for row in rows), reverse=True)
        got = fit(votes, 3, 3, 9)
        assert got["best"]["score"] == values[0] and got["runner"]["score"] == values[1]
        assert got["margin"] == values[0] - values[1]
        assert got["unique"] == (values[0] != values[1])
        strict = fit(votes, 3, 3, 9, maximum_violation=0)
        assert strict["best"]["status"] == "INFEASIBLE"
    empty = fit({}, 0, 3, 9)
    assert empty["runner"]["status"] == "TIE_SYMMETRY" and empty["margin"] == 0
    return dict(toy_objectives=len(series), legal_layouts=len(rows),
                strict_negative=len(series), symmetry_witness=True)
