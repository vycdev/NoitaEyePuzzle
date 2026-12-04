"""Engineered rivals with legal holdout-only charts and genuine training dependence."""
import itertools
import signal
from collections import Counter
from random import Random
from time import perf_counter, process_time

import shared as s
import check
import plant
import solve
import two_sided
from experiment import canonical
from joint_ablation import joint
from saturation import chart_inventory


def locked_training(phase, groups, rng):
    anchors = [row[0] for row in groups]
    training = []
    for body, length in enumerate(s.LENGTHS[:6]):
        stream = rng.sample(anchors[1:], phase)
        allocated = [row[1:][body::6] for row in groups]
        for index in range((length - phase) // 3):
            cycle, group = divmod(index, 3)
            choices = allocated[group]
            glyph = choices[cycle - 1] if 1 <= cycle <= len(choices) else anchors[group]
            stream.extend((glyph, anchors[group - 1], glyph))
        for _ in range(length - len(stream)):
            stream.append(rng.choice([glyph for glyph in anchors if glyph != stream[-1]]))
        training.append(stream)
    return training


def reemit(task, truth, seed):
    rng = Random(seed)
    actual = truth["chart"]
    phase = truth["phase"]
    class_trace = [[actual[glyph] for glyph in body] for body in task["arms"]["plant"]]
    groups = [[glyph for glyph, label in enumerate(actual) if label == cls] for cls in range(3)]
    for row in groups:
        rng.shuffle(row)
    hidden = [groups[0].pop(), groups[1].pop()]
    common = [group.copy() for group in groups]
    special = {}
    for body, edit in enumerate(truth["edits"]):
        changes = [edit["swap"], *edit["rotation"]]
        for pos in sorted(set(itertools.chain.from_iterable(changes))):
            special[body, pos] = common[class_trace[body][pos]].pop()
    assert min(map(len, common)) >= 3
    emitted = []
    for body, trace in enumerate(class_trace):
        stream = []
        for pos, cls in enumerate(trace):
            if (body, pos) in special:
                glyph = special[body, pos]
            else:
                glyph = rng.choice([g for g in common[cls] if not stream or stream[-1] != g])
            stream.append(glyph)
        emitted.append(stream)
    planted = check.literal_legal_chart(s.SIZES, emitted, phase, canonical(actual))
    assert planted
    arms = {"plant": emitted}
    alternatives = {}
    for mode in s.ARMS[1:]:
        bodies = [body.copy() for body in emitted]
        witness = actual.copy()
        changed_glyphs = set()
        for bi, edit in enumerate(truth["edits"]):
            operations = [edit["swap"]] if mode == "swap" else edit["rotation"]
            for left, right in operations:
                assert min(left, right) >= 21
                first, second = bodies[bi][left], bodies[bi][right]
                assert not ({first, second} & changed_glyphs)
                changed_glyphs.update((first, second))
                bodies[bi][left], bodies[bi][right] = second, first
                witness[first], witness[second] = witness[second], witness[first]
        assert [[witness[glyph] for glyph in body] for body in bodies] == class_trace
        alternatives[mode] = canonical(witness)
        arms[mode] = bodies
    return locked_training(phase, groups, rng), arms, hidden, alternatives


def test_case(case):
    start = process_time()
    task, truth = plant.packet(case, "compatible")
    if task is None:
        return {"unavailable": True, "cpu_seconds": process_time() - start}
    phase, actual = truth["phase"], tuple(truth["chart"])
    training, arms, hidden, witnesses = reemit(task, truth, truth["seeds"][2])
    expected, groups, unknown = chart_inventory(training, phase)
    assert len(expected) > 1 and set(unknown) == set(hidden)
    assert tuple(Counter(groups.values())[i] for i in range(3)) == (27, 27, 27)
    assert tuple(map(len, training + arms["plant"])) == s.LENGTHS
    windows = s.queries(arms, phase)
    planted = canonical(actual)
    assert planted in expected
    assert all(check.literal_legal_chart(s.SIZES, [], phase, chart)
               for chart in [planted, *witnesses.values()])
    literal = [[check.literal_link(chart, window) for window in windows] for chart in sorted(expected)]
    assert all(row == literal[0] for row in literal)
    expected_flags = literal[0]
    for i, arm in enumerate(s.ARMS):
        bodies = arms[arm]
        assert tuple(map(len, bodies)) == s.LENGTHS[6:]
        for b, (new, base) in enumerate(zip(bodies, arms["plant"])):
            assert all(a != c for a, c in zip(new, new[1:]))
            assert new[:21] == base[:21]
            assert Counter(new) == Counter(base)
            assert [max(row) for row in check.complete_body(actual, new, phase)] == [
                max(row) for row in check.complete_body(actual, base, phase)]
            targets = expected_flags[i * 12 + b * 4:i * 12 + b * 4 + 4]
            assert [k for k, ok in enumerate(targets) if not ok] == (
                [] if arm == "plant" else [truth["edits"][b]["target"]])
        chart = witnesses[arm] if arm != "plant" else planted
        assert all(check.literal_link(chart, window) for window in windows[i * 12:(i + 1) * 12])
        assert check.literal_legal_chart(s.SIZES, bodies, phase, chart)
    labels, clauses, top = solve.sat_search.model(s.SIZES, training, phase)
    with solve.w149.solver_for(clauses) as solver:
        end = min(start + 24, process_time() + 24)
        status, chart = solve.full_status(solver, labels, end)
        phased = {"phase": phase, "status": status, "witness": chart}
        encoding = solve.LinkClauses(labels, top, solver)
        two_sided.individual(windows, phased, labels, encoding, solver, end, None)
        direct = two_sided.predict([phased], len(windows))
    for observation in phased["individual"]["observations"]:
        chart = tuple(map(int, observation["chart"]))
        assert chart in expected
        assert [int(check.literal_link(chart, window)) for window in windows] == observation["values"]
    for found, expected_value in zip(direct, expected_flags):
        assert found in ("unknown", "forced_true" if expected_value else "forced_false")
    compatibility = {}
    for i, arm in enumerate(s.ARMS):
        queries = windows[i * 12:(i + 1) * 12]
        compatibility[arm] = {}
        for mode, bodies in (("trained", training), ("holdout_only", [])):
            verdict = joint(bodies, phase, queries, process_time() + 5)
            expected_status = "sat" if not bodies or arm == "plant" else "unsat"
            assert verdict["status"] in ("unknown", expected_status)
            compatibility[arm][mode] = verdict
    exemplars = {}
    if case == 0:
        exemplars = {"legal_charts": ["".join(map(str, chart)) for chart in sorted(expected)],
                     "rival_only_charts": {arm: "".join(map(str, chart)) for arm, chart in witnesses.items()},
                     "hidden_glyphs": hidden}
    return {"phase": phase, "attempt": truth["attempt"], "direct": direct,
            "compatibility": compatibility, "legal_chart_count": len(expected), "example": exemplars,
            "cpu_seconds": process_time() - start}


def solve_timeout(*_):
    raise TimeoutError("Matched-set CPU cap")


def main():
    start, wall = s.utc(), perf_counter()
    protocol = s.GENERATED / "compatible_protocol.md"
    with protocol.open("xb") as stream:
        stream.write(s.NOTE.read_bytes())
    s.save(s.RESULTS / "compatible_freeze.json", {"utc": s.utc(), "protocol": s.record(protocol),
           "source": s.record(s.HERE / "compatible.py")})
    cases = []
    signal.signal(signal.SIGPROF, solve_timeout)
    for case in range(12):
        signal.setitimer(signal.ITIMER_PROF, 60)
        try:
            cases.append(test_case(case))
        except TimeoutError:
            cases.append({"hard_cap": True, "case": case})
        finally:
            signal.setitimer(signal.ITIMER_PROF, 0)
    totals = {arm: Counter() for arm in s.ARMS}
    for result in cases:
        for i, arm in enumerate(s.ARMS):
            if result.get("hard_cap") or result.get("unavailable"):
                totals[arm]["unresolved_cases"] += 1
                continue
            states = result["direct"][i * 12:(i + 1) * 12]
            totals[arm].update(states)
            totals[arm]["at_least_eight_true"] += states.count("forced_true") >= 8
            totals[arm]["two_sided_pass"] += states.count("forced_true") >= 8 and "forced_false" not in states
            totals[arm]["alternative_chart_replay"] += arm in s.ARMS[1:]
            for mode, row in result["compatibility"][arm].items():
                totals[arm][f"{mode}_{row['status']}"] += 1
    s.save(s.RESULTS / "compatible.json", {"began": start, "ended": s.utc(),
           "wall_seconds": perf_counter() - wall, "totals": {arm: dict(c) for arm, c in totals.items()},
           "cases": cases})
    print({arm: dict(count) for arm, count in totals.items()}, flush=True)


if __name__ == "__main__":
    main()
