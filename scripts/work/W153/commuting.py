"""Verify that two commuting actions can leave an irreducible repair ambiguity."""

import argparse
from itertools import combinations, permutations, product
from time import perf_counter

from full_disclosure import RECEIPT as FULL_RECEIPT, chart_transport, forward_action
from screen import AUDIT, BOOKS, RESULTS, Problem, cpu_seconds, dump, load, physical_replay, read_book, rng_for
from sensitivity import RECOUNT, SENSITIVITY, check_cpu, remaining_cpu
from run import check_witness


def sources(edition, occupied):
    used = [(row["rune"], row["index"])
            for name, pair in occupied.items() if name.startswith(edition) for row in pair]
    runes = read_book(edition)
    remaining = [(rune, start) for rune, data in runes.items() for start in range(len(data) - 31)
                 if all(rune != r or abs(start - i) >= 32 for r, i in used)]
    rng = rng_for("commute", edition, "source")
    for _ in range(64):
        rune, start = rng.choice(remaining)
        used.append((rune, start))
        remaining = [(r, i) for r, i in remaining if r != rune or abs(start - i) >= 32]
        excerpt = runes[rune][start:start + 32]
        yield {"rune": rune, "index": start, "line": excerpt[0][1], "last_line": excerpt[-1][1],
               "actions": [action for action, _ in excerpt]}
    assert all(r1 != r2 or abs(i - j) >= 32 for (r1, i), (r2, j) in combinations(used, 2))


def tiny_check():
    cases = 0
    for q in (5, 7):
        for a, b in product(range(1, q), repeat=2):
            for r, s in permutations(range(1, q), 2):
                equal_map = all((b * (a * (x - r) - s) - a * (b * (x - s) - r)) % q == 0
                                for x in range(q))
                equal_formula = (a * (b - 1) * r - b * (a - 1) * s) % q == 0
                assert equal_map == equal_formula
                cases += 1
    return cases


def legal_perturbation(edition, index, left, right, t):
    q = 83
    rng = rng_for("commute", edition, index, "key")
    chart = rng.sample(range(q), q)
    i, j = right[t:t + 2]
    a, b = rng.sample(range(2, q), 2)
    other_slopes = iter(rng.sample([m for m in range(1, q) if m not in (a, b)], 2))
    slopes = [a if action == i else b if action == j else next(other_slopes) for action in range(4)]
    fixed_point = rng.randrange(1, q)
    ri = fixed_point * (1 - pow(a, -1, q)) % q
    rj = fixed_point * (1 - pow(b, -1, q)) % q
    other_selectors = iter(rng.sample([r for r in range(1, q) if r not in (ri, rj)], 2))
    selectors = [ri if action == i else rj if action == j else next(other_selectors) for action in range(4)]
    resets = [rng.randrange(q) for _ in range(2)]
    control_selectors = list(selectors)
    control_selectors[j] = rng.choice([r for r in range(1, q) if r not in selectors])
    swap = [*right[:t], j, i, *right[t + 2:]]
    for arm, book in (("commuting", selectors), ("noncommuting", control_selectors)):
        traces = [physical_replay(q, slopes, book, chart, actions, reset)
                  for actions, reset in zip((left, right), resets)]
        left_coords, right_coords, swapped_coords = [
            physical_replay(q, slopes, book, list(range(q)), actions, reset)
            for actions, reset in ((left, resets[0]), (right, resets[1]), (swap, resets[1]))
        ]
        same_tail_map = (forward_action(right, t + 2, slopes, book, q) ==
                         forward_action(swap, t + 2, slopes, book, q))
        assert same_tail_map == (arm == "commuting")
        if same_tail_map:
            assert [k for k, (x, y) in enumerate(zip(right_coords, swapped_coords)) if x != y] == [t]
        results = {}
        full_chart = None
        for left_n, right_n in ((20, 26), (32, 32)):
            transport = chart_transport(left_coords[:left_n] + right_coords[:right_n],
                                        left_coords[:left_n] + swapped_coords[:right_n], q)
            if same_tail_map:
                others = set(left_coords[:left_n] + right_coords[:t] + right_coords[t + 1:right_n])
                disjoint = right_coords[t] not in others and swapped_coords[t] not in others
                assert (transport is not None) == disjoint
            if transport is not None:
                alternate_chart = [transport[x] for x in chart]
                for cut, actions, reset, truth in zip((left_n, right_n), (left, swap), resets, traces):
                    assert physical_replay(q, slopes, book, alternate_chart, actions, reset)[:cut] == truth[:cut]
                if left_n == right_n == 32:
                    full_chart = alternate_chart
            compatible = {}
            for name, actions in (("true", right), ("swapped", swap)):
                entry = {"q": q, "slopes": slopes, "windows": [
                    {"actions": left, "seen": traces[0][:left_n]},
                    {"actions": actions, "seen": traces[1][:right_n]},
                ]}
                model = Problem(entry, (0, 1))
                point = next(model.space.points(), None) if model.parameters is not None else None
                compatible[name] = point is not None
                if point is not None:
                    check_witness(entry, (0, 1), model.witness(point))
            assert compatible["true"] and (transport is None or compatible["swapped"])
            results[f"{left_n}/{right_n}"] = {"same_key_chart": transport is not None,
                                             "swapped_feasible": compatible["swapped"]}
        certificate = None
        if full_chart is not None:
            assert sum(a != b for a, b in zip(right, swap)) == 2
            certificate = {"slopes": slopes, "selectors": book, "resets": resets, "chart": chart,
                           "alternate_chart": full_chart, "actions": [left, right, swap], "glyphs": traces}
        yield arm, {"site": t, "results": results, "certificate": certificate}


def run():
    main = load(RESULTS / "screen.json")["cases"]
    fresh_path = RESULTS / "allocation.json"
    fresh = load(fresh_path)["source"]
    occupied = {**{f"{name}/main": case["source"] for name, case in main.items()}, **fresh}
    budget = remaining_cpu(load(AUDIT), RECOUNT, SENSITIVITY, fresh_path, FULL_RECEIPT)
    start_cpu, start_wall = cpu_seconds(), perf_counter()
    cases = {}
    tiny_pairs = tiny_check()
    for edition in BOOKS:
        pairs = list(sources(edition, occupied))
        for index in range(32):
            origins = pairs[2 * index:2 * index + 2]
            left, right = [row["actions"] for row in origins]
            site = next((t for t in range(19) if right[t] != right[t + 1]), None)
            cases[f"{edition}{index:02}"] = {
                "origins": [{k: v for k, v in row.items() if k != "actions"} for row in origins],
                "arms": None if site is None else dict(legal_perturbation(edition, index, left, right, site)),
            }
            check_cpu(start_cpu, budget)
    summary = {}
    for arm in ("commuting", "noncommuting"):
        settings = {}
        for setting in ("20/26", "32/32"):
            tests = [case["arms"][arm]["results"][setting] for case in cases.values() if case["arms"]]
            settings[setting] = {key: sum(test[key] for test in tests)
                                 for key in ("same_key_chart", "swapped_feasible")}
            settings[setting]["cases"] = len(tests)
        summary[arm] = settings
    dump(RESULTS / "commuting.json", {"summary": summary, "cases": cases, "tiny_pairs": tiny_pairs,
                                     "cpu_seconds": check_cpu(start_cpu, budget),
                                     "wall_seconds": perf_counter() - start_wall})
    print(summary, flush=True)


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    run()
