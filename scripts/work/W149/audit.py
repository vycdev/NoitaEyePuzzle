"""Brute-force small charts and replay the sealed W149 results independently."""

import argparse
import itertools
from collections import Counter
from time import perf_counter, process_time

import run
import common as c
import opaque
from grade import W049, packed_profiles

import model


def valid_chart(sizes, bodies, phase, chart):
    return (tuple(Counter(chart)[cls] for cls in range(3)) == sizes
            and (sizes[0] != sizes[1] or tuple(chart) == c.prior.canonical(chart))
            and valid_classes(bodies, phase, chart))


def valid_classes(bodies, phase, chart):
    classes = [[chart[glyph] for glyph in body] for body in bodies]
    row = W049.score_split(classes, phase)
    return row["class_violations"] == row["recurrence_violations"] == 0


def projected_witness(sizes, bodies, phase, members):
    if len(set(members)) != sizes[2] or any(not 0 <= x < sum(sizes) for x in members):
        return False
    for body in bodies:
        balance = 0
        reach = {0}
        for start in range(phase, len(body) - 2, 3):
            balance += sum(glyph in members for glyph in body[start:start + 3]) - 1
            reach.add(balance)
        if max(reach) - min(reach) > 1:
            return False
    return True


def literal_counts(triple, chart):
    encoded = sum(4 ** int(chart[glyph]) for glyph in triple)
    return encoded % 4, encoded // 4 % 4, encoded // 16


def tiny():
    start, wall = c.utc(), perf_counter()
    totals = Counter()
    for sizes, bodies in c.prior.tiny_cases():
        size = sum(sizes)
        charts = [key for key in itertools.product(range(3), repeat=size)
                  if tuple(key.count(cls) for cls in range(3)) == sizes
                  and (sizes[0] != sizes[1] or key == c.prior.canonical(key))]
        triples = list(itertools.combinations_with_replacement(range(size), 3))
        subsets = list(itertools.combinations(range(size), sizes[2]))
        totals["tiny_packets"] += 1
        for phase in range(3):
            legal = [key for key in charts if valid_classes(bodies, phase, key)]
            projected = [part for part in subsets if projected_witness(sizes, bodies, phase, part)]
            boolean, chart, _ = model.phase_boolean(sizes, bodies, phase, process_time() + 3)
            assert boolean == ("sat" if legal else "unsat")
            if legal:
                assert chart in legal
            projection, member, _ = model.phase_projected(sizes, bodies, phase, process_time() + 3)
            assert projection == ("sat" if projected else "unsat")
            if projected:
                assert tuple(member) in projected
            count_state, witness, _ = model.phase_count_state(sizes, bodies, phase, process_time() + 3)
            assert count_state == boolean
            if legal:
                assert witness in legal
            totals["phase_comparisons"] += 1
            totals["phase_sat"] += bool(legal)
            totals["projection_unsat"] += not projected
            totals["projected_only_sat"] += bool(projected) and not legal
            result = model.certify(sizes, bodies, phase, triples, process_time() + 3)
            assert result["training_status"] == boolean
            if not legal:
                continue
            fixed = {i for i, t in enumerate(triples) if len({literal_counts(t, key) for key in legal}) == 1}
            assert fixed == set(result["certified"])
            assert set(range(len(triples))) - fixed == set(result["disputed"])
            assert not result["unresolved"]
            totals["forecast_cells_checked"] += len(triples)
            totals["forecast_cells_certified"] += len(fixed)
    row = {"began_utc": start, "ended_utc": c.utc(), "wall_seconds": perf_counter() - wall,
           "totals": dict(totals)}
    c.save(run.RESULTS / "tiny.json", row)
    print(row, flush=True)


def link_score(rows):
    links, broken, adjacent, bad = [], [], [], []
    for body, profiles in enumerate(rows):
        saved = dict((p, (a, b, d)) for p, a, b, d in profiles)
        imperfections = [p for p, profile in sorted(saved.items()) if 2 in profile]
        bad.extend((body, p) for p, profile in saved.items() if 3 in profile)
        for left, right in zip(imperfections, imperfections[1:]):
            middle = range(left + 3, right, 3)
            if any(saved.get(p) != (1, 1, 1) for p in middle):
                continue
            link = (body, left, right)
            if saved[left].index(0) != saved[right].index(2):
                broken.append(link)
            elif left + 3 == right:
                adjacent.append(link)
            else:
                links.append(link)
    return {"profiles": sum(map(len, rows)), "verified": links, "bad": bad,
            "broken": broken, "adjacent": adjacent}


def score_again(rows):
    """Scan all cells from left to right with an explicit lost-state marker."""
    links, broken = set(), set()
    for bi, body in enumerate(rows):
        prev, zero, last = None, None, None
        for p, *profile in body:
            if last is None or p != last + 3 or max(profile) == 3:
                prev = None
            if max(profile) == 2:
                if prev is not None:
                    if profile[zero] != 2:
                        broken.add((bi, prev, p))
                    elif p - prev >= 6:
                        links.add((bi, prev, p))
                prev, zero = p, profile.index(0)
            last = p
    return links, broken


def reference(arms, phase, chart):
    profiles = {arm: packed_profiles(bodies, phase, chart) for arm, bodies in arms.items()}
    return {arm: [[row for row in body if row[0] >= opaque.PROTECT][:12] for body in bodies]
            for arm, bodies in profiles.items()}


def sealed(stage):
    path = run.GENERATED / f"{stage}.json"
    seal = c.load(run.RESULTS / f"{stage}_seal.json")
    c.verify(path, seal["artifact"])
    result = c.load(path)
    assert seal["utc"] >= result["sealed_utc"]
    return result


def verify_queries(queried, arms):
    for phase in range(3):
        for arm, bodies in arms.items():
            for rows, body in zip(queried[phase][arm], bodies):
                starts = [p for p in range(phase, len(body) - 2, 3) if p >= opaque.PROTECT][:12]
                assert rows == [[p, body[p:p + 3]] for p in starts]


def replay_probe(training, queries, scored):
    phase, probe = scored["phase"], scored["probe"]
    groups = sorted({tuple(sorted(triple)) for rows in queries[phase].values()
                     for body in rows for _, triple in body})
    assert len(groups) == probe["multisets"]
    unresolved = set(range(len(groups)))
    disputed, certified = set(), set()
    if probe["chart"] is not None:
        assert valid_chart(c.SIZES, training, phase, probe["chart"])
        profiles = [literal_counts(t, probe["chart"]) for t in groups]
        for batch in probe["batches"]:
            assert sorted(unresolved) == batch["queried"]
            if batch["status"] == "sat":
                assert valid_chart(c.SIZES, training, phase, batch["chart"])
                changed = {i for i in unresolved if literal_counts(groups[i], batch["chart"]) != profiles[i]}
                assert changed and changed == set(batch["different"])
                disputed |= changed
                unresolved -= changed
            elif batch["status"] == "unsat":
                certified |= unresolved
                unresolved.clear()
            else:
                assert batch == probe["batches"][-1]
    assert set(probe["disputed"]) == disputed and set(probe["certified"]) == certified
    assert set(probe["unresolved"]) == unresolved
    expected = {groups[i]: profiles[i] for i in certified}
    for arm, bodies in queries[phase].items():
        rows = [[[p, *expected[tuple(sorted(t))]] for p, t in body if tuple(sorted(t)) in expected]
                for body in bodies]
        assert rows == scored["arms"][arm]


def replay_finite(training, pick, queries, scored):
    if scored is None:
        assert not pick["finite"].get("selected")
        return
    phase = scored["phase"]
    charts = [tuple(map(int, key)) for key in pick["finite"]["phases"][phase]["legal"]]
    for chart in charts:
        assert valid_chart(c.SIZES, training, phase, chart)
    for arm, bodies in queries[phase].items():
        reference_rows = []
        for body in bodies:
            rows = []
            for p, triplet in body:
                alternatives = {literal_counts(triplet, chart) for chart in charts}
                if len(alternatives) == 1:
                    rows.append([p, *alternatives.pop()])
            reference_rows.append(rows)
        assert reference_rows == scored["arms"][arm]


def summarize_arm(rows, truth, phase_correct):
    score = link_score(rows)
    links, broken = score_again(rows)
    assert links == set(score["verified"]) and broken == set(score["broken"])
    wrong = sum(row not in actual or not phase_correct for body, actual in zip(rows, truth) for row in body)
    score["wrong_profiles"] = wrong
    score["accept"] = score["profiles"] >= 18 and len(links) >= 4
    return score


def grade():
    start, wall = c.utc(), perf_counter()
    selections, forecasts = sealed("choose"), sealed("forecast")
    files = run.inputs()
    training = run.load_input("training", files)
    queries = run.load_input("queries", files)
    # This is the first reader of the evaluator answers after both stages were sealed.
    answers = run.load_input("answers", files)
    results, totals = {}, Counter()
    aggregate = {name: {arm: Counter() for arm in c.ARMS}
                 for name in ("finite", "exact", "supplied_phase", "supplied_chart")}
    for serial, (key, bodies) in enumerate(training.items()):
        arm_bodies, truth = (answers[key][item] for item in ("arms", "truth"))
        opaque.audit_tree(bodies, arm_bodies, truth)
        assert truth["seeds"] == run.seeds(serial)
        verify_queries(queries[key], arm_bodies)
        actual = reference(arm_bodies, truth["phase"], c.prior.canonical(truth["chart"]))
        pick, forecasts_row = selections["packets"][key], forecasts["packets"][key]
        phases = pick.get("phases", [])
        finite = pick.get("finite", {})
        results[key] = row = {
            "true_phase": truth["phase"], "certified_phase": pick.get("certified_phase"),
            "phase_status": [entry["status"] for entry in phases],
            "choose_cpu": pick["cpu_seconds"], "forecast_cpu": forecasts_row["cpu_seconds"],
            "finite_phase": finite["selected"]["phase"] if finite.get("selected") else None,
            "finite_members": [len(entry["legal"]) for entry in finite.get("phases", [])],
            "methods": {},
        }
        totals["packet_caps"] += "cap" in pick or "cap" in forecasts_row
        totals["finite_caps"] += finite.get("status") == "unknown"
        totals["unique_phases"] += row["certified_phase"] is not None
        for entry in phases:
            phase = entry["phase"]
            totals["phase_" + entry["status"]] += 1
            if entry["status"] == "sat":
                assert valid_chart(c.SIZES, bodies, phase, entry["chart"])
            if entry["status"] == "unsat":
                assert phase != truth["phase"]
                assert entry["attempts"][-1]["status"] == "unsat"
            for attempt in entry["attempts"]:
                if attempt["method"] == "projection" and attempt["status"] == "sat":
                    assert projected_witness(c.SIZES, bodies, phase, attempt["membership"])
                totals[attempt["method"] + "_" + attempt["status"]] += 1
        if row["certified_phase"] is not None:
            assert row["certified_phase"] == truth["phase"]
            assert Counter(row["phase_status"]) == {"sat": 1, "unsat": 2}
        if "cap" not in forecasts_row and "cap" not in pick:
            replay_finite(bodies, pick, queries[key], forecasts_row.get("finite"))
        readouts = {**forecasts_row, "supplied_chart": {"phase": truth["phase"], "arms": actual}}
        for method in aggregate:
            score = readouts.get(method)
            summary = row["methods"][method] = {}
            if score is not None and "probe" in score:
                replay_probe(bodies, queries[key], score)
                p = score["probe"]
                summary["probe_counts"] = {
                    "distinct": p["multisets"], "certified": len(p["certified"]),
                    "disputed": len(p["disputed"]), "unresolved": len(p["unresolved"]),
                    "calls": len(p["batches"]), "training_status": p["training_status"],
                }
            for arm in c.ARMS:
                rows = score["arms"][arm] if score else [[], [], []]
                phase_correct = score is not None and score["phase"] == truth["phase"]
                outcome = summarize_arm(rows, actual[arm], phase_correct)
                summary[arm] = outcome
                for field in ("profiles", "accept", "wrong_profiles"):
                    aggregate[method][arm][field] += outcome[field]
                for field in ("verified", "broken", "bad", "adjacent"):
                    aggregate[method][arm][field] += len(outcome[field])
                if method in ("exact", "supplied_phase"):
                    assert outcome["wrong_profiles"] == 0
        row["query_equal_at_true_phase"] = {
            arm: queries[key][truth["phase"]]["plant"] == queries[key][truth["phase"]][arm]
            for arm in ("swap", "rotation")
        }
    exact = aggregate["exact"]
    qualified = (exact["plant"]["accept"] >= 12 and exact["plant"]["wrong_profiles"] == 0
                 and max(exact["swap"]["accept"], exact["rotation"]["accept"]) <= 1)
    report = {"began_utc": start, "ended_utc": c.utc(), "wall_seconds": perf_counter() - wall,
              "choose": {k: v for k, v in selections.items() if k != "packets"},
              "forecast": {k: v for k, v in forecasts.items() if k != "packets"},
              "verdict": "TOOL" if qualified else "NOTHING", "totals": dict(totals),
              "aggregate": aggregate, "packets": results}
    c.save(run.RESULTS / "grade.json", report)
    print(report["verdict"], dict(totals), aggregate, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("tiny", "grade"))
    {"tiny": tiny, "grade": grade}[parser.parse_args().stage]()
