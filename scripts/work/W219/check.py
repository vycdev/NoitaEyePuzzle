"""Literal replays, exhaustive reduced models, and sealed scoring for W219."""
import argparse
import itertools
from collections import Counter
from random import Random
from time import perf_counter

import shared as s
import solve
from experiment import tiny_cases
from opaque import CUTS, PROTECT
from plant import seed_set


def is_canonical(chart, sizes):
    return sizes[0] != sizes[1] or next(value for value in chart if value != 2) == 0


def balanced(chart, sizes):
    return tuple(chart.count(value) for value in range(3)) == tuple(sizes)


def profile(chart, triple):
    counts = Counter(chart[g] for g in triple)
    return tuple(counts[i] for i in range(3))


def complete_body(chart, body, phase):
    return [profile(chart, body[i:i + 3]) for i in range(phase, len(body) - 2, 3)]


def literal_legal_chart(sizes, bodies, phase, chart):
    if not balanced(chart, sizes) or not is_canonical(chart, sizes):
        return False
    for body in bodies:
        rows = complete_body(chart, body, phase)
        if any(max(counts) > 2 for counts in rows):
            return False
        imperfections = [counts for counts in rows if 2 in counts]
        if any(left.index(0) != right.index(2) for left, right in zip(imperfections, imperfections[1:])):
            return False
    return True


def literal_link(chart, window):
    profiles = [profile(chart, triple) for triple in window]
    imperfect = lambda row: sorted(row) == [0, 1, 2]
    first, *inner, last = profiles
    return (imperfect(first) and imperfect(last)
            and all(row == (1, 1, 1) for row in inner)
            and first.index(0) == last.index(2))


def chart_pool(sizes):
    return [chart for chart in itertools.product(range(3), repeat=sum(sizes))
            if balanced(chart, sizes) and is_canonical(chart, sizes)]


def audit_methods(sizes, training, windows, methods, totals):
    for method, result in methods.items():
        for row in result["phases"]:
            phase = row["phase"]
            charts = set(row.get("charts", []))
            assert len(charts) == len(row.get("charts", []))
            if row["witness"]:
                charts.add(row["witness"])
            charts.update(witness["chart"] for witness in row.get("violations", []))
            for encoded in charts:
                chart = tuple(map(int, encoded))
                assert literal_legal_chart(sizes, training, phase, chart), (method, phase, chart)
                totals[f"{method}_witnesses"] += 1
            if row.get("census") == "complete":
                asserted = set(row["forced"])
                computed = {i for i, window in enumerate(windows[phase])
                            if all(literal_link(tuple(map(int, chart)), window) for chart in charts)}
                assert asserted == computed
                totals["completed_census_phases"] += 1
            for witness in row.get("violations", []):
                chart = tuple(map(int, witness["chart"]))
                for idx in witness["violates"]:
                    assert not literal_link(chart, windows[phase][idx])
                    totals[f"{method}_replayed_refutations"] += 1
    for a, b in zip(methods["direct"]["forecast"], methods["census"]["forecast"]):
        assert {a, b} != {"forced", "counterexample"}
        if a != "unknown" and b != "unknown":
            assert a == b
            totals["cross_method_exact_agreements"] += 1


def tiny():
    start, wall = s.utc(), perf_counter()
    totals = Counter()
    rng = Random(21904)
    ambiguity_example = None
    for case, (sizes, training) in enumerate(tiny_cases()):
        possible = chart_pool(sizes)
        # Random repeated glyphs intentionally exercise invalid and imperfect endpoints.
        windows = [[tuple(tuple(rng.choices(range(sum(sizes)), k=3)) for _ in range(length))
                    for length in (4, 6, 8, 10) for _ in range(3)] for phase in range(3)]
        if case % 5 == 0:
            glyphs = range(min(3, sum(sizes)))
            left, right = tuple(glyphs), tuple(reversed(glyphs))
            windows[0][0] = (left, right, left, right)
        legal = [[chart for chart in possible if literal_legal_chart(sizes, training, phase, chart)]
                 for phase in range(3)]
        expected = []
        for i in range(len(windows[0])):
            values = [literal_link(chart, windows[phase][i])
                      for phase in range(3) for chart in legal[phase]]
            expected.append("forced" if values and all(values) else "counterexample" if values else "unknown")
        methods = {method: solve.compare(sizes, training, windows, method, seconds=3)
                   for method in ("direct", "census")}
        audit_methods(sizes, training, windows, methods, totals)
        for method, result in methods.items():
            assert result["forecast"] == expected, (case, method, expected, result)
            for phase, row in enumerate(result["phases"]):
                assert row["status"] == ("sat" if legal[phase] else "unsat"), (case, row)
                if method == "census" and legal[phase]:
                    assert row["census"] == "complete"
                    assert {tuple(map(int, chart)) for chart in row["charts"]} == set(legal[phase])
        for phase in range(3):
            for i, window in enumerate(windows[phase]):
                for chart in possible:
                    assert solve.link(window, chart) == literal_link(chart, window)
                    totals["literal_predicate_checks"] += 1
                if len(legal[phase]) > 1 and all(literal_link(chart, window) for chart in legal[phase]):
                    totals["forced_phase_links_with_ambiguous_charts"] += 1
                    if ambiguity_example is None:
                        ambiguity_example = {"phase": phase, "sizes": sizes, "training": training,
                                             "window": window, "charts": legal[phase][:2]}
        totals.update({"packets": 1, "phases": 3, "all_phase_forecasts": len(expected),
                       "legal_phase_charts": sum(map(len, legal))})
        totals.update(expected)
    # A separate constructed positive stresses role invariance despite two balanced charts.
    sizes = (2, 2, 2)
    # Register a known forced repeated-glyph example even when all randomized cases disprove their links.
    training = [[0, 1, 0, 0, 1, 2, 0, 1, 2, 2, 1, 2]]
    window = tuple(s.triplets(training[0], 0))
    legal = [chart for chart in chart_pool(sizes) if literal_legal_chart(sizes, training, 0, chart)]
    assert len(legal) > 1 and all(literal_link(chart, window) for chart in legal)
    synthetic = {"training": training, "window": window, "chart_count": len(legal), "sizes": sizes,
                 "two_charts": legal[:2]}
    with solve.w149.solver_for(solve.sat_search.model(sizes, training, 0)[1]) as solver:
        labels, _, top = solve.sat_search.model(sizes, training, 0)
        encoder = solve.LinkClauses(labels, top, solver)
        bad = encoder.bad(window)
        assert not solver.solve(assumptions=[bad])
        assert solver.solve(assumptions=[-bad])
    # Pin every balanced chart, including training-illegal charts, to test both truth polarities.
    sizes = (2, 2, 1)
    labels, clauses, top = solve.sat_search.model(sizes, [], 0)
    with solve.w149.solver_for(clauses) as solver:
        encoder = solve.LinkClauses(labels, top, solver)
        for count in (4, 6, 8, 10):
            for _ in range(24):
                window = tuple(tuple(rng.choices(range(sum(sizes)), k=3)) for _ in range(count))
                bad = encoder.bad(window)
                for chart in chart_pool(sizes):
                    assumption = [row[value] for row, value in zip(labels, chart)]
                    expected = literal_link(chart, window)
                    assert solver.solve(assumptions=assumption + [bad]) == (not expected)
                    assert solver.solve(assumptions=assumption + [-bad]) == expected
                    totals["both_polarities_checks"] += 2
    s.save(s.RESULTS / "tiny.json", {"began": start, "ended": s.utc(),
           "wall_seconds": perf_counter() - wall, "counts": dict(totals),
           "random_ambiguity_example": ambiguity_example, "constructed_ambiguity_example": synthetic})
    print(dict(totals), flush=True)


def same_prefix(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def replay_plant(key, task, truth):
    phase, chart, edits = (truth[name] for name in ("phase", "chart", "edits"))
    assert truth["seeds"] == seed_set(int(key), truth["attempt"])
    bodies = task["training"] + task["arms"]["plant"]
    assert tuple(map(len, bodies)) == s.LENGTHS
    assert balanced(chart, s.SIZES)
    canonical = chart if is_canonical(chart, s.SIZES) else [1 - x if x < 2 else x for x in chart]
    assert literal_legal_chart(s.SIZES, bodies, phase, canonical)
    family = {i: group for group, members in enumerate(s.GROUPS) for i in members}
    longest = {frozenset((first, held)) for first, _, held in s.GROUPS}
    for i, j in itertools.combinations(range(len(bodies)), 2):
        cut = CUTS[0 if family[i] != family[j] else 2 if frozenset((i, j)) in longest else 1]
        assert same_prefix(bodies[i], bodies[j]) == cut
    for body in bodies:
        assert all(a != b for a, b in zip(body, body[1:]))
    for slot, (body, saved) in enumerate(zip(bodies[6:], edits)):
        triples = s.triplets(body, phase)
        before = complete_body(chart, body, phase)
        target = saved["target"]
        assert target in saved["common_support"] and target in saved["rotation_support"]
        assert saved["swap_support"][target] > 0
        assert all(literal_link(chart, triples[a:b + 1]) for a, b in s.PAIRS)
        for arm in s.ARMS[1:]:
            other = task["arms"][arm][slot]
            assert other[:PROTECT] == body[:PROTECT]
            assert Counter(other) == Counter(body)
            assert all(a != b for a, b in zip(other, other[1:]))
            after = complete_body(chart, other, phase)
            assert [max(x) for x in after] == [max(x) for x in before]
            actual = body.copy()
            if arm == "swap":
                left, right = saved["swap"]
                indices = [(i - phase) // 3 for i in (left, right)]
                assert indices[0] != indices[1] and set(indices) <= s.ENDPOINTS
                pairs = [(left, right)]
            else:
                pairs = saved["rotation"]
                places = [i for i, _ in pairs]
                assert places == list(range(places[0], places[0] + 3))
                assert (places[0] - phase) % 3 == 0
                assert (places[0] - phase) // 3 in s.PAIRS[target]
                donors = [d for _, d in pairs]
                assert len(set(donors)) == 3 and min(donors) >= phase + 3 * s.WINDOW_TRIPLETS
                assert all(chart[other[i]] == (chart[body[i]] + saved["cycle"]) % 3 for i in places)
            for left, right in pairs:
                assert min(left, right) >= PROTECT
                actual[left], actual[right] = actual[right], actual[left]
            assert actual == other
            other_triples = s.triplets(other, phase)
            assert [i for i, (a, b) in enumerate(s.PAIRS)
                    if not literal_link(chart, other_triples[a:b + 1])] == [target]


def phases_summary(result):
    return [{name: row.get(name) for name in ("phase", "status", "attempts", "census")} |
            {"charts": len(row.get("charts", [])), "phase_certificates": len(row.get("forced", [])),
             "refutations": sum(len(w["violates"]) for w in row.get("violations", [])),
             "unknown": len(row.get("unknown", [])), "batch_statuses": [b["status"] for b in row.get("batches", [])]}
            for row in result["phases"]]


def qualify(totals):
    return (totals["plant_threshold"] >= 18 and totals["swap_threshold"] <= 2
            and totals["rotation_threshold"] <= 2 and not totals["false_links"])


def grade():
    begin, wall = s.utc(), perf_counter()
    # Open only the forecast and its hash before releasing the separate evaluator file.
    forecast = s.checked(s.GENERATED / "forecasts.json", s.load(s.RESULTS / "seal.json")["forecasts"])
    files = s.inputs()
    tasks = s.checked(s.GENERATED / "tasks.json", files["tasks"])
    answers = s.checked(s.GENERATED / "answers.json", files["answers"])
    totals = {method: Counter() for method in ("direct", "census")}
    audit, geometry, results = Counter(), Counter(), {}
    examples = []
    for key, task in tasks.items():
        truth = answers[key]
        found = forecast["packets"][key]
        results[key] = packet = {}
        if task is None:
            geometry["unavailable"] += 1
            packet.update(unavailable=True)
            continue
        replay_plant(key, task, truth)
        packet.update(phase=truth["phase"], attempt=truth["attempt"], edits=truth["edits"])
        geometry["redraws"] += truth["attempt"]
        geometry[f"generating_phase_{truth['phase']}"] += 1
        for edit in truth["edits"]:
            geometry[f"break_pair_{edit['target']}"] += 1
            for name in ("swap_candidates_checked", "rotation_candidates_checked"):
                geometry[name] += edit[name]
        if "hard_cap" in found:
            geometry["hard_caps"] += 1
            packet.update(hard_cap=True)
            continue
        packet["cpu_seconds"] = found["cpu_seconds"]
        phase, chart = truth["phase"], truth["chart"]
        windows = [s.queries(task["arms"], p) for p in range(3)]
        methods = found["methods"]
        audit_methods(s.SIZES, task["training"], windows, methods, audit)
        correctness = [literal_link(chart, window) for window in windows[phase]]
        for mode, method in methods.items():
            count = totals[mode]
            by_arm = {}
            rows = method["forecast"]
            assert len(rows) == 36
            for serial, arm in enumerate(s.ARMS):
                start, stop = 12 * serial, 12 * (serial + 1)
                states, true = rows[start:stop], correctness[start:stop]
                copied = sum(states[i] == "forced" for i in (0, 4, 8))
                beyond = states.count("forced") - copied
                wrong = sum(status == "forced" and not yes for status, yes in zip(states, true))
                score = states.count("forced")
                unknown_good = sum(status == "unknown" and yes for status, yes in zip(states, true))
                count[f"{arm}_forced"] += score
                count[f"{arm}_unknown"] += states.count("unknown")
                count[f"{arm}_refuted"] += states.count("counterexample")
                count[f"{arm}_threshold"] += score >= 8 and wrong == 0
                count[f"{arm}_possible_threshold"] += score + unknown_good >= 8 and wrong == 0
                count[f"{arm}_shared_opening_forced"] += copied
                count[f"{arm}_beyond_opening_forced"] += beyond
                count["false_links"] += wrong
                count[f"{arm}_false_link_refuted"] += sum(status == "counterexample" and not yes
                                                          for status, yes in zip(states, true))
                by_arm[arm] = {"states": states, "forced_in_shared_opening": copied,
                               "correct_forced": score - wrong, "false_forced": wrong}
            legal_phase = method["phases"][phase]
            charts = set(legal_phase.get("charts", []))
            charts.update(row["chart"] for row in legal_phase.get("violations", []))
            if legal_phase["witness"]:
                charts.add(legal_phase["witness"])
            count["multiple_chart_packets"] += len(charts) >= 2
            count["packets_forced_with_multiple_charts"] += len(charts) >= 2 and "forced" in rows[:12]
            count["witness_packets"] += any(row["witness"] or row.get("charts") or row.get("violations")
                                            for row in method["phases"])
            count["generating_phase_sat"] += legal_phase["status"] == "sat"
            count["wrong_phases_excluded"] += sum(row["status"] == "unsat" for row in method["phases"]
                                                  if row["phase"] != phase)
            count["generating_phase_complete_census"] += legal_phase.get("census") == "complete"
            always_resolved = all(row["status"] == "unsat" or row.get("census") == "complete"
                                  for row in method["phases"])
            count["all_phase_complete_census"] += always_resolved
            packet[mode] = {"cpu_seconds": method["cpu_seconds"], "phase_rows": phases_summary(method),
                            "arms": by_arm, "generating_phase_chart_lower_bound": len(charts)}
        a, b = methods["direct"]["forecast"], methods["census"]["forecast"]
        audit["direct_only_forced"] += sum(x == "forced" and y != "forced" for x, y in zip(a, b))
        audit["census_only_forced"] += sum(y == "forced" and x != "forced" for x, y in zip(a, b))
        if (len(examples) < 4 and packet["census"]["generating_phase_chart_lower_bound"] >= 2
                and any(x == "forced" for x in a[:12])):
            phase_rows = methods["census"]["phases"][phase]
            examples.append({"case": key, "phase": phase, "coexisting_charts": phase_rows["charts"][:2],
                             "direct_plant_forced": [i for i, x in enumerate(a[:12]) if x == "forced"]})
    passed = qualify(totals["direct"])
    assert all(not counts["false_links"] for counts in totals.values())
    verdict = "TOOL" if passed else "UNCLEAR" if geometry["unavailable"] or geometry["hard_caps"] else "NOTHING"
    receipt = {"begin": begin, "ended": s.utc(), "wall_seconds": perf_counter() - wall,
               "forecast_wall_seconds": forecast["wall_seconds"], "verdict": verdict,
               "totals": {method: dict(count) for method, count in totals.items()},
               "audit": dict(audit), "geometry": dict(geometry), "examples": examples, "packets": results}
    s.save(s.RESULTS / "grade.json", receipt)
    print({k: receipt[k] for k in ("verdict", "totals", "audit", "geometry")}, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("tiny", "grade"))
    {"tiny": tiny, "grade": grade}[parser.parse_args().stage]()
