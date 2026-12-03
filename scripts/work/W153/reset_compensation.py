"""Verify the exact leading-swap alias permitted by an unknown reset offset."""

import argparse
from itertools import permutations, product
from time import perf_counter

from full_disclosure import RECEIPT as FULL_RECEIPT, chart_transport
from screen import ANSWERS, AUDIT, PUBLIC, RESULTS, Problem, cpu_seconds, dump, key_for, load, physical_replay, read_book
from sensitivity import RECOUNT, SENSITIVITY, check_cpu, remaining_cpu
from run import check_witness


def compensated_reset(q, a, b, r, s, reset):
    offset = (s * pow(a, -1, q) - r * pow(b, -1, q)) % q
    return (reset + r - s + offset) % q, offset


def tiny_replay():
    checks = 0
    for q in (5, 7):
        for a, b in product(range(1, q), repeat=2):
            for r, s in permutations(range(1, q), 2):
                for reset in range(q):
                    alternative, offset = compensated_reset(q, a, b, r, s, reset)
                    for x in range(q):
                        before = a * (x - reset - r) % q
                        after = b * (x - alternative - s) % q
                        assert (b * (before - s) - a * (after - r)) % q == 0
                        if before == 0:
                            assert (after + b * offset) % q == 0
                        checks += 1
    return checks


def compare(actions, slopes, selectors, chart, resets):
    q = 83
    left, right = actions
    i, j = right[:2]
    changed = [j, i, *right[2:]]
    shifted, delta = compensated_reset(q, slopes[i], slopes[j], selectors[i], selectors[j], resets[1])
    assert (delta == 0) == ((slopes[j] * selectors[j] - slopes[i] * selectors[i]) % q == 0)
    original_coords = [physical_replay(q, slopes, selectors, list(range(q)), seq, reset)
                       for seq, reset in zip(actions, resets)]
    alternate_coords = physical_replay(q, slopes, selectors, list(range(q)), changed, shifted)
    assert alternate_coords[1:] == original_coords[1][1:]
    assert (alternate_coords[0] - original_coords[1][0]) % q == delta
    glyphs = [physical_replay(q, slopes, selectors, chart, seq, reset) for seq, reset in zip(actions, resets)]
    same_chart = physical_replay(q, slopes, selectors, chart, changed, shifted) == glyphs[1]
    assert same_chart == (delta == 0)

    before = original_coords[0] + original_coords[1]
    after = original_coords[0] + alternate_coords
    transport = chart_transport(before, after, q)
    others = set(original_coords[0] + original_coords[1][1:])
    assert (transport is not None) == (
        same_chart or (original_coords[1][0] not in others and alternate_coords[0] not in others)
    )
    recovered_chart = [transport[x] for x in chart] if transport is not None else None
    if recovered_chart is not None:
        assert physical_replay(q, slopes, selectors, recovered_chart, left, resets[0]) == glyphs[0]
        assert physical_replay(q, slopes, selectors, recovered_chart, changed, shifted) == glyphs[1]
    entry = {"q": q, "slopes": slopes, "windows": [
        {"actions": left, "seen": glyphs[0]}, {"actions": changed, "seen": glyphs[1]},
    ]}
    model = Problem(entry, (0, 1))
    point = next(model.space.points(), None) if model.parameters is not None else None
    if point is not None:
        check_witness(entry, (0, 1), model.witness(point))
    assert transport is None or point is not None
    return {
        "same_chart": same_chart, "chart_transport": transport is not None,
        "exact_feasible": point is not None, "right_reset": resets[1], "alternative_reset": shifted,
        "first_coordinate_delta": delta,
    }, {
        "slopes": slopes, "selectors": selectors, "resets": [*resets, shifted],
        "chart": chart, "alternative_chart": recovered_chart, "actions": [*actions, changed], "glyphs": glyphs,
    }


def run():
    fresh_path = RESULTS / "allocation.json"
    commute_path = RESULTS / "commuting.json"
    budget = remaining_cpu(load(AUDIT), RECOUNT, SENSITIVITY, fresh_path, FULL_RECEIPT, commute_path)
    start_cpu, start_wall = cpu_seconds(), perf_counter()
    tiny_checks = tiny_replay()
    full = load(FULL_RECEIPT)["rows"]["32"]
    answers = load(ANSWERS)
    slopes = {entry["case"]: entry["slopes"] for entry in load(PUBLIC)}
    cases = {"main": {}, "ordinary_key": {}, "equal_first": {}}
    examples = {}
    for name in full:
        truth = answers[name]
        right = truth["actions"][1]
        if right[0] == right[1]:
            continue
        clean_id = truth["packet_ids"]["clean"]["id"]
        args = (truth["actions"], slopes[clean_id], truth["selectors"], truth["chart"], truth["resets"])
        outcome, certificate = compare(*args)
        expected = [[0, right[0], right[1]], [1, right[1], right[0]]]
        known = any(row["edits"] == expected for row in full[name]["surviving_alternatives"])
        assert outcome["exact_feasible"] == known
        cases["main"][name] = outcome
        if outcome["chart_transport"]:
            examples.setdefault("main", {"case": name, **certificate})
    original_sources = load(commute_path)["cases"]
    runes = {edition: read_book(edition) for edition in ("EN", "FI")}
    unavailable = 0
    for name, row in original_sources.items():
        edition, index = name[:2], int(name[2:])
        actions = []
        for origin in row["origins"]:
            start = origin["index"]
            actions.append([action for action, _ in runes[edition][origin["rune"]][start:start + 32]])
        i, j = actions[1][:2]
        if i == j:
            continue
        chart, slopes, selectors, resets = key_for(83, ("reset-compensation", edition, index))
        outcome, certificate = compare(actions, slopes, selectors, chart, resets)
        cases["ordinary_key"][name] = outcome
        if outcome["chart_transport"]:
            examples.setdefault("ordinary_key", {"case": name, **certificate})
        enforced = slopes[i] * selectors[i] * pow(slopes[j], -1, 83) % 83
        if enforced in selectors:
            unavailable += 1
            continue
        selectors[j] = enforced
        outcome, certificate = compare(actions, slopes, selectors, chart, resets)
        assert outcome["same_chart"] and outcome["right_reset"] != outcome["alternative_reset"]
        cases["equal_first"][name] = outcome
        examples.setdefault("equal_first", {"case": name, **certificate})
        check_cpu(start_cpu, budget)
    summary = {arm: {**{field: sum(row[field] for row in rows.values())
                        for field in ("same_chart", "chart_transport", "exact_feasible")},
                     "pairs": len(rows)} for arm, rows in cases.items()}
    dump(RESULTS / "reset_compensation.json", {
        "summary": summary, "cases": cases, "examples": examples, "unavailable_equal_first": unavailable,
        "tiny_position_checks": tiny_checks, "cpu_seconds": check_cpu(start_cpu, budget),
        "wall_seconds": perf_counter() - start_wall,
    })
    print(summary, flush=True)


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    run()
