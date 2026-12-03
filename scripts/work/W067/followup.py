"""Verify the independent solver and grade fresh recurrence and chart nulls."""

import argparse
import itertools
import json
import random
import signal
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter

import experiment as base
from sat_search import truth_table_check


SOURCE = Path(__file__).with_name("sat_search.py")


def run_sat(sizes, bodies, budget=base.CPU_SECONDS):
    child = subprocess.run(
        [sys.executable, "-B", str(SOURCE), str(budget)],
        input=json.dumps({"sizes": sizes, "bodies": bodies}),
        text=True,
        capture_output=True,
        check=False,
    )
    rows = [json.loads(line) for line in child.stdout.splitlines()]
    if child.returncode == -signal.SIGXCPU:
        if not rows or "status" in rows[-1]:
            if not rows or (rows[-1]["status"] == "unsat" and rows[-1]["phase"] != 2):
                rows.append({"phase": len(rows), "status": "unknown", "hard_cpu_signal": True})
            rows.append({"cpu_seconds": budget})
    else:
        child.check_returncode()
    assert rows[-1].keys() == {"cpu_seconds"}
    return {"attempts": rows[:-1], **rows[-1]}


def tiny_sat():
    counts = Counter(truth_table_check())
    started, wall = base.utc(), perf_counter()
    cases = list(base.tiny_cases())
    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = pool.map(lambda case: run_sat(*case, budget=3), cases)
        for (sizes, bodies), candidate in zip(cases, outcomes):
            exhaustive, _ = base.literal_first(sizes, bodies)
            assert all(row["status"] in ("sat", "unsat") for row in candidate["attempts"])
            selected = [
                (r["phase"], tuple(r["chart"]) if r["status"] == "sat" else None)
                for r in candidate["attempts"]
            ]
            assert selected == exhaustive, (sizes, bodies, candidate, exhaustive)
            counts["tiny_cases"] += 1
            counts["phase_attempts"] += len(selected)
    receipt = dict(counts, started_utc=started, ended_utc=base.utc(), wall_seconds=perf_counter() - wall)
    base.save_json(base.RESULTS / "sat_tiny.json", receipt)
    print(json.dumps(receipt), flush=True)


def fresh_generate(stem="fresh", packet_letter="f", start=18100,
                   identity_seed=6718100, chart_seed=6718200, draw_seed=6718300):
    gen = base.w049()
    pairs = [gen.generate_pair(index) for index in range(start, start + 8)]
    identities = [(idx, arm) for idx in range(len(pairs)) for arm in base.ARMS]
    random.Random(identity_seed).shuffle(identities)
    training, holdout, answers, reset = {}, {}, {}, {}
    for serial, (idx, arm) in enumerate(identities):
        pair = pairs[idx]
        packet = f"{packet_letter}{serial:02d}"
        training[packet] = pair[arm]["bodies"][:6]
        holdout[packet] = pair[arm]["bodies"][6:]
        answers[packet] = {
            "pair": idx, "arm": arm, "seed": pair["seed"],
            "phase": pair["phase"], "chart": pair["chart"], "classes": pair[arm]["classes"],
        }
        if arm == "plant":
            shuffled = list(range(sum(base.SIZES)))
            random.Random(chart_seed + idx).shuffle(shuffled)
            a, b = base.SIZES[:2]
            groups = [sorted(section) for section in (shuffled[:a], shuffled[a:a + b], shuffled[a + b:])]
            reset_chart = [next(c for c, group in enumerate(groups) if label in group)
                           for label in range(sum(base.SIZES))]
            rng = random.Random(draw_seed + idx)
            reset[packet] = {
                "chart": reset_chart,
                "holdout": [gen.draw_labels(trace, groups, rng) for trace in pair[arm]["classes"][6:]],
            }
    files = {"training": training, "holdout": holdout, "answers": answers, "reset": reset}
    fingerprints = {}
    for suffix, payload in files.items():
        path = base.GENERATED / f"{stem}_{suffix}.json"
        base.save_json(path, payload)
        fingerprints[suffix] = {"bytes": path.stat().st_size, "sha256": base.digest(path)}
    base.save_json(base.RESULTS / f"{stem}_inputs.json", {
        "generated_utc": base.utc(), "generator_sha256": base.digest(base.ROOT / "scripts/work/W049/screen.py"),
        "fingerprints": fingerprints,
    })


def sat_select(dataset):
    filename = "training.json" if dataset == "audit" else f"{dataset}_training.json"
    source = base.GENERATED / filename
    training = base.load_json(source)
    assert len(training) == 16
    assert all(tuple(map(len, bodies)) == base.LENGTHS[:6] for bodies in training.values())
    started, wall = base.utc(), perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        workers = pool.map(lambda bodies: run_sat(base.SIZES, bodies), training.values())
        results = dict(zip(training, workers))
    path = base.RESULTS / f"{dataset}_sat_selection.json"
    base.save_json(path, {
        "started_utc": started, "sealed_utc": base.utc(), "wall_seconds": perf_counter() - wall,
        "opened_input": filename, "training_sha256": base.digest(source), "prediction": base.PREDICTION,
        "cpu_seconds_per_packet": base.CPU_SECONDS, "sat_source_sha256": base.digest(SOURCE),
        "packets": results,
    })
    base.save_json(base.RESULTS / f"{dataset}_sat_seal.json",
                   {"selection_sha256": base.digest(path), "sealed_utc": base.utc()})
    print(f"Sealed {len(results)} SAT selections for {dataset}", flush=True)


def read_sat_selections(dataset):
    path = base.RESULTS / f"{dataset}_sat_selection.json"
    seal = base.load_json(base.RESULTS / f"{dataset}_sat_seal.json")
    assert seal["selection_sha256"] == base.digest(path)
    selection = base.load_json(path)
    assert selection["prediction"] == base.PREDICTION
    return selection


def witness(attempts, training):
    assert [r["phase"] for r in attempts] == list(range(len(attempts)))
    assert all(r["status"] == "unsat" for r in attempts[:-1])
    last = attempts[-1]
    if last["status"] == "sat":
        chart, phase = last["chart"], last["phase"]
        assert tuple(chart.count(c) for c in range(3)) == base.SIZES
        assert base.canonical(chart) == tuple(chart)
        assert base.valid(base.split_score(training, phase, chart))
    elif last["status"] == "unsat":
        assert len(attempts) == 3
    else:
        assert last["status"] == "unknown"
    return last


def grade_audit():
    sat = read_sat_selections("audit")
    cxx = base.load_json(base.RESULTS / "selection.json")
    primary = base.load_json(base.RESULTS / "grade.json")
    assert cxx["training_sha256"] == sat["training_sha256"]
    training = base.load_json(base.GENERATED / "training.json")
    holdout = base.load_json(base.GENERATED / "holdout.json")
    just_phase, rows, counts = Counter(), {}, Counter()
    for packet, predicted in cxx["packets"].items():
        a = predicted["attempts"]
        b = sat["packets"][packet]["attempts"]
        for x, y in zip(a, b):
            assert x["phase"] == y["phase"]
            if "unknown" not in (x["status"], y["status"]):
                assert x["status"] == y["status"]
                just_phase[x["status"]] += 1
                if x["status"] == "sat":
                    assert x["chart"] == y["chart"]
        last = witness(b, training[packet])
        arm = primary["packets"][packet]["arm"]
        row = {"arm": arm, "native": a[-1]["status"], "sat": last["status"],
               "phase": last["phase"], "pass": None}
        if last["status"] == "sat":
            score = base.split_score(holdout[packet], last["phase"], last["chart"])
            row.update(holdout=score, **{"pass": base.passes(score)})
        elif last["status"] == "unsat":
            row["pass"] = False
        counts[f"{arm}_{last['status']}"] += 1
        counts[f"{arm}_pass"] += row["pass"] is True
        rows[packet] = row
    base.save_json(base.RESULTS / "audit_sat_grade.json", {
        "graded_utc": base.utc(), "agree_resolved_phase_status": dict(just_phase),
        "counts": dict(counts), "packets": rows,
    })
    print(json.dumps(dict(counts)), flush=True)


def profile_agreement(bodies, phase, chart, true_chart):
    profile_correct = links_correct = number = link_total = 0
    for body in bodies:
        for cell in range(phase, len(body) - 2, 3):
            def equality(key):
                classes = [key[label] for label in body[cell:cell + 3]]
                a, b, c = classes
                return a == b, a == c, b == c

            number += 1
            profile_correct += equality(chart) == equality(true_chart)
        impl = lambda key: [row[0] for row in base.inspect(body, phase, key)["imperfect"]]
        found, expected = impl(chart), impl(true_chart)
        found_links, expected_links = set(zip(found, found[1:])), set(zip(expected, expected[1:]))
        links_correct += len(found_links & expected_links)
        link_total += len(expected_links)
    return {"profile_matches": profile_correct, "profiles": number,
            "link_position_matches": links_correct, "true_link_positions": link_total}


def assert_no_double(bodies):
    assert all(all(a != b for a, b in zip(body, body[1:])) for body in bodies)


def grade_fresh():
    selection = read_sat_selections("fresh")
    manifest = base.load_json(base.RESULTS / "fresh_inputs.json")["fingerprints"]
    data = {}
    for name, metadata in manifest.items():
        path = base.GENERATED / f"fresh_{name}.json"
        assert path.stat().st_size == metadata["bytes"]
        assert base.digest(path) == metadata["sha256"]
        data[name] = base.load_json(path)
    assert manifest["training"]["sha256"] == selection["training_sha256"]
    training, holdout, answers, resets = (data[name] for name in ("training", "holdout", "answers", "reset"))
    assert set(training) == set(holdout) == set(answers) == set(selection["packets"])
    assert set(resets) == {packet for packet, x in answers.items() if x["arm"] == "plant"}
    arms, pairs, rows, counts = (*base.ARMS, "reset"), {}, {}, Counter()
    for packet, predicted in selection["packets"].items():
        truth, bodies = answers[packet], training[packet] + holdout[packet]
        arm, true_chart, true_phase = truth["arm"], truth["chart"], truth["phase"]
        assert tuple(map(len, bodies)) == base.LENGTHS
        assert_no_double(bodies)
        assert [[true_chart[label] for label in body] for body in bodies] == truth["classes"]
        oracle = base.split_score(holdout[packet], true_phase, true_chart)
        assert oracle["invalid_triplets"] == 0
        if arm == "plant":
            assert base.valid(oracle) and base.valid(base.split_score(training[packet], true_phase, true_chart))
        pairs.setdefault(truth["pair"], {})[arm] = truth
        row = {"pair": truth["pair"], "arm": arm, "true_phase": true_phase, "oracle_holdout": oracle}
        last = witness(predicted["attempts"], training[packet])
        status = last["status"]
        row.update(status=status, selected_phase=None, **{"pass": None})
        if status == "sat":
            phase, chart = last["phase"], last["chart"]
            score = base.split_score(holdout[packet], phase, chart)
            row.update(selected_phase=phase, holdout=score, **{"pass": base.passes(score)})
            row["chart_matches"] = max(
                sum(a == b for a, b in zip(chart, true_chart)),
                sum(a == (1 - b if b < 2 else b) for a, b in zip(chart, true_chart)),
            )
            if phase == true_phase:
                row["profile_agreement"] = profile_agreement(holdout[packet], phase, chart, true_chart)
        elif status == "unsat":
            row["pass"] = False
        rows[packet] = row
        counts[f"{arm}_{status}"] += 1
        counts[f"{arm}_pass"] += row["pass"] is True
        if packet not in resets:
            continue
        reset = resets[packet]
        assert tuple(reset["chart"].count(c) for c in range(3)) == base.SIZES
        assert_no_double(reset["holdout"])
        assert [[reset["chart"][label] for label in body] for body in reset["holdout"]] == truth["classes"][6:]
        reset_oracle = base.split_score(reset["holdout"], true_phase, reset["chart"])
        assert oracle == reset_oracle
        reset_row = {"status": status, "oracle_holdout": reset_oracle, "pass": row["pass"]}
        if status == "sat":
            test = base.split_score(reset["holdout"], last["phase"], last["chart"])
            reset_row.update(holdout=test, **{"pass": base.passes(test)})
        row["reset_control"] = reset_row
        counts[f"reset_{status}"] += 1
        counts["reset_pass"] += reset_row["pass"] is True
    for two in pairs.values():
        p, n = two["plant"], two["null"]
        assert p["chart"] == n["chart"] and p["phase"] == n["phase"]
        matched, renamed = base.match_patterns(p["classes"], n["classes"], p["phase"])
        counts["matched_triplet_profiles"] += matched
        counts["renamed_imperfect_triplets"] += renamed
    intervals = {
        arm: [counts[f"{arm}_pass"], counts[f"{arm}_pass"] + counts[f"{arm}_unknown"]]
        for arm in arms
    }
    lower_p, upper_p = intervals["plant"]
    possible = upper_p >= 7 and all(intervals[arm][0] <= 1 for arm in arms[1:])
    certain = lower_p >= 7 and all(intervals[arm][1] <= 1 for arm in arms[1:])
    base.save_json(base.RESULTS / "fresh_sat_grade.json", {
        "graded_utc": base.utc(), "counts": dict(counts), "pass_intervals": intervals,
        "qualification": "qualified" if certain else "unknown" if possible else "failed",
        "packets": rows,
    })
    print(json.dumps(intervals), flush=True)


def main():
    commands = {
        "tiny": tiny_sat, "generate": fresh_generate,
        "select-audit": lambda: sat_select("audit"), "select-fresh": lambda: sat_select("fresh"),
        "grade-audit": grade_audit, "grade-fresh": grade_fresh,
    }
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=commands)
    commands[parser.parse_args().command]()


if __name__ == "__main__":
    main()
