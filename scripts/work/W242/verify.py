"""Independently replay W242 models, phase exclusions and registered links."""

import argparse
import itertools
import json
import resource
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from random import Random
from time import perf_counter, process_time

import work as w
import check
import independent as ind
import shared as s
import solve
import two_sided
from experiment import canonical, tiny_cases
from opaque import CUTS
from plant import seed_set

REPLAY_CAP = 48
UNKNOWN = ["unknown"] * 36


def direct_windows(arms, phase):
    return [tuple(tuple(body[k:k + 3]) for k in range(phase + 3 * left, phase + 3 * (right + 1), 3))
            for arm in s.ARMS for body in arms[arm] for left, right in s.PAIRS]


def replay_positions(key, task, truth, audit):
    raw = tuple(truth["chart"])
    chart = canonical(raw)
    phase, training, arms = truth["phase"], task["training"], task["arms"]
    assert seed_set(int(key), truth["attempt"], w.COHORT) == truth["seeds"]
    assert check.literal_legal_chart(s.SIZES, training + arms["plant"], phase, chart)
    for body in training + arms["plant"]:
        assert all(a != b for a, b in zip(body, body[1:]))
        score = ind.complete_score(body, phase, chart)
        assert not score["invalid"] and all(a == b for _, _, a, b in score["links"])
    bodies = training + arms["plant"]
    assert tuple(map(len, bodies)) == s.LENGTHS
    family = {i: group for group, members in enumerate(s.GROUPS) for i in members}
    close = {frozenset((first, held)) for first, _, held in s.GROUPS}
    for i, j in itertools.combinations(range(len(bodies)), 2):
        cut = CUTS[0] if family[i] != family[j] else CUTS[2] if frozenset((i, j)) in close else CUTS[1]
        assert bodies[i][:cut] == bodies[j][:cut] and bodies[i][cut] != bodies[j][cut]
        audit["opening_checks"] += 1
    reserved = set()
    for body, edit in zip(arms["plant"], truth["edits"]):
        reserved.update(body[k] for k in {pos for pair in [edit["swap"], *edit["rotation"]] for pos in pair})
    counts = Counter(itertools.chain.from_iterable(arms["plant"]))
    assert len(reserved) == truth["special_glyphs"] and all(counts[g] == 1 for g in reserved)
    audit["reserved_glyphs"] += len(reserved)
    trace = [[chart[g] for g in body] for body in arms["plant"]]
    for arm in s.ARMS[1:]:
        rival_chart = tuple(truth["rival_charts"][arm])
        assert check.literal_legal_chart(s.SIZES, arms[arm], phase, rival_chart)
        alternative = [[rival_chart[g] for g in body] for body in arms[arm]]
        renaming = [[1 - c if c < 2 else c for c in body] for body in alternative]
        assert trace in (alternative, renaming)
        audit["heldout_only_charts"] += 1
        for base, changed, edit in zip(arms["plant"], arms[arm], truth["edits"]):
            replay = base.copy()
            pairs = [edit["swap"]] if arm == "swap" else edit["rotation"]
            actual_pair = [(phase + 3*k, phase + 3*k + 3) for k in s.PAIRS[edit["target"]]]
            if arm == "swap":
                a, b = ((x - phase) // 3 for x in pairs[0])
                assert a != b and {a, b} <= s.ENDPOINTS
            else:
                a_values, b_values = zip(*pairs)
                assert a_values in [tuple(range(a, b)) for a, b in actual_pair]
                assert len(set(b_values)) == 3 and min(b_values) >= phase + 3*s.WINDOW_TRIPLETS
                assert all((raw[base[a]] + edit["cycle"]) % 3 == raw[base[b]] for a, b in pairs)
            for a, b in pairs:
                assert a >= 21 and b >= 21
                replay[a], replay[b] = replay[b], replay[a]
            assert replay == changed
            assert base[:21] == changed[:21] and Counter(base) == Counter(changed)
            assert all(a != b for a, b in zip(changed, changed[1:]))
            assert [max(row) for row in check.complete_body(chart, base, phase)] == [
                max(row) for row in check.complete_body(chart, changed, phase)]
            audit["edit_replays"] += 1
    windows = [direct_windows(arms, p) for p in range(3)]
    for p in range(3):
        assert windows[p] == s.queries(arms, p)
        audit["window_index_checks"] += len(windows[p])
    actual = []
    for arm in s.ARMS:
        flags = [ind.true_link(body, phase, chart, pair) for body in arms[arm] for pair in s.PAIRS]
        target = [] if arm == "plant" else [4 * b + edit["target"] for b, edit in enumerate(truth["edits"])]
        assert [i for i, flag in enumerate(flags) if not flag] == target
        actual.extend(flags)
    assert [check.literal_link(chart, window) for window in windows[phase]] == actual
    audit["known_link_values"] += len(actual)
    return chart, windows, actual


def model_checks(task, truth, result, windows, counts):
    training = task["training"]
    for mode in w.METHODS:
        run = result[mode]
        assert run["cpu_seconds"] <= w.CAPS[mode]
        for phase, hint in enumerate(run.get("hints") or []):
            valid = check.literal_legal_chart(s.SIZES, training, phase, tuple(map(int, hint["chart"])))
            assert valid == bool(hint["legal_candidates"])
            counts["hint_replays"] += 1
        for row in run.get("phases", []):
            phase = row["phase"]
            if row["status"] == "unsat":
                assert truth["phase"] != phase
            names = list(row.get("individual", {}).get("observations", []))
            if row["witness"]:
                assert any(obs["chart"] == row["witness"] for obs in names)
            assert bool(row["witness"]) == (row["status"] == "sat")
            votes = [set() for _ in windows[phase]]
            for item in names:
                chart = tuple(map(int, item["chart"]))
                assert check.literal_legal_chart(s.SIZES, training, phase, chart)
                values = [int(check.literal_link(chart, win)) for win in windows[phase]]
                assert values == item["values"]
                for i, value in enumerate(values):
                    votes[i].add(value)
                counts["individual_witnesses"] += 1
                counts["individual_witness_links"] += len(values)
            for i, forbidden in row.get("individual", {}).get("ruled_out", {}).items():
                assert forbidden not in votes[int(i)]
            if "individual" in row:
                assert [sorted(values) for values in votes] == row["individual"]["observed_values"]
        if "phases" in run:
            reloaded = run["phases"]
            for row in reloaded:
                if "individual" in row:
                    ruled_out = row["individual"]["ruled_out"]
                    row["individual"]["ruled_out"] = {int(i): v for i, v in ruled_out.items()}
            assert two_sided.predict(reloaded, 36) == run["predictions"]
            for i, state in enumerate(run["predictions"]):
                if state not in ("forced_true", "forced_false"):
                    continue
                opposite = int(state == "forced_false")
                assert any(row.get("individual", {}).get("observations") for row in reloaded)
                assert all(row["status"] == "unsat"
                           or row["individual"]["ruled_out"].get(i) == opposite for row in reloaded)
                counts["all_phase_certificate_checks"] += 1
    for phase, statuses in enumerate(result["joint"].get("phases", [])):
        for i, arm in enumerate(s.ARMS):
            decision = statuses[arm]
            if decision["status"] != "sat":
                continue
            chart = tuple(map(int, decision["chart"]))
            assert check.literal_legal_chart(s.SIZES, training, phase, chart)
            assert all(check.literal_link(chart, window) for window in windows[phase][i*12:(i+1)*12])
            counts["joint_witnesses"] += 1


def summarize():
    begin, wall = s.utc(), perf_counter()
    files = w.inputs()
    tasks, truth = [s.checked(w.bulk(name), files[name]) for name in ("tasks", "answers")]
    sealed = w.forecasts()
    audit, packets = Counter(), {}
    totals = {mode: {arm: Counter() for arm in s.ARMS} for mode in w.METHODS}
    joint_totals = {arm: Counter() for arm in s.ARMS}
    by_gap = {mode: {arm: {gap: Counter() for gap in (3, 5, 7, 9)} for arm in s.ARMS} for mode in w.METHODS}
    for key, result in sealed["packets"].items():
        task, answer = tasks[key], truth[key]
        if task is None:
            audit["unavailable"] += 1
            continue
        chart, windows, actual = replay_positions(key, task, answer, audit)
        model_checks(task, answer, result, windows, audit)
        packet = {"phase": answer["phase"], "draws": answer["attempt"] + 1, "methods": {}, "joint": {},
                  "targets": [edit["target"] for edit in answer["edits"]],
                  "cpu": {mode: run["cpu_seconds"] for mode, run in result.items()}}
        for mode in w.METHODS:
            run = result[mode]
            packet["methods"][mode] = {}
            packet[f"{mode}_phase_search"] = [[r["status"], r["start_cpu"], r.get("query_cpu"),
                                               r["start_stats"]["conflicts"], r.get("end_stats", {}).get("conflicts"),
                                               r.get("individual", {}).get("batches", [])]
                                              for r in run.get("phases", [])]
            if run.get("hints"):
                picked = run["hints"][answer["phase"]]
                c = tuple(map(int, picked["chart"]))
                same = sum(a == b for a, b in zip(chart, c))
                renamed = sum((1-a if a < 2 else a) == b for a, b in zip(chart, c))
                packet["spectral_start"] = {"true_phase_legal": bool(picked["legal_candidates"]),
                                            "true_phase_agreement": max(same, renamed),
                                            "phase_candidates": [h["candidates"] for h in run["hints"]],
                                            "legal_candidates": [h["legal_candidates"] for h in run["hints"]],
                                            "cpu": run["hint_cpu"]}
            if run.get("hard_cap"):
                audit[f"{mode}_hard_cap"] += 1
            states = run.get("predictions", UNKNOWN)
            for i, arm in enumerate(s.ARMS):
                predictions = states[i*12:(i+1)*12]
                stats = Counter(predictions)
                for k, (state, flag) in enumerate(zip(predictions, actual[i*12:(i+1)*12])):
                    stats["certified_false_link"] += state == "forced_true" and not flag
                    stats["certified_true_link_false"] += state == "forced_false" and flag
                    by_gap[mode][arm][s.PAIRS[k % 4][1] - s.PAIRS[k % 4][0]][state] += 1
                stats["eight_positive"] = stats["forced_true"] >= 8
                stats["eight_two_sided"] = stats["eight_positive"] and stats["forced_false"] == 0
                packet["methods"][mode][arm] = predictions
                totals[mode][arm].update(stats)
        for i, arm in enumerate(s.ARMS):
            decisions = [row[arm]["status"] for row in result["joint"].get("phases", [])]
            status = "sat" if "sat" in decisions else "veto" if decisions == ["unsat"] * 3 else "unknown"
            assert status != "veto" or arm != "plant"
            joint_totals[arm][status] += 1
            packet["joint"][arm] = {"status": status, "phases": decisions}
        packets[key] = packet
    delta = totals["spectral"]["plant"]["eight_positive"] - totals["plain"]["plant"]["eight_positive"]
    false = sum(totals["spectral"][arm]["certified_false_link"] for arm in s.ARMS[1:])
    qualified = totals["spectral"]["plant"]["eight_positive"] >= 18 and delta >= 4 and false == 0
    report = {"began": begin, "ended": s.utc(), "wall_seconds": perf_counter() - wall,
              "forecast_wall_seconds": sealed["wall_seconds"], "qualified": qualified, "delta": delta,
              "audited": dict(audit), "totals": totals, "joint_totals": joint_totals,
              "by_gap": by_gap, "packets": packets}
    s.save(w.receipt("grade"), report)
    print({k: report[k] for k in ("qualified", "delta", "totals", "joint_totals", "audited")}, flush=True)


def proof_worker():
    resource.setrlimit(resource.RLIMIT_CPU, (REPLAY_CAP, REPLAY_CAP))
    start = process_time()
    task = json.load(sys.stdin)
    training, arms, plan = task["training"], task["arms"], task["plan"]
    rows = []
    for p, phase in enumerate(plan):
        remaining = max(0, REPLAY_CAP - 0.3 - process_time()) / (3 - p)
        end = process_time() + remaining
        batch, empty = phase["batch"], phase["empty"]
        windows = direct_windows(arms, p)
        row = {"phase": p, "joint": {}, "batch": "not_claimed", "empty": "not_claimed"}
        if phase["projected"]:
            projection = ind.projected(s.SIZES, training, p, min(5, remaining / 2))
            row["projection"] = projection["status"]
            assert projection["status"] != "sat", (task["serial"], p, projection)
        labels, clauses, _ = ind.deterministic_model(s.SIZES, training, p)
        with ind.Glucose42(bootstrap_with=clauses) as solver:
            encoder = ind.EqualityLinks(labels, solver.nof_vars(), solver)
            if empty:
                if row.get("projection") == "unsat":
                    row["empty"] = "unsat"
                else:
                    activation = encoder.fresh()
                    solver.add_clause([activation])
                    row["empty"] = ind.query(solver, activation, min(end, process_time() + remaining/2))
                assert row["empty"] != "sat", (task["serial"], p, "empty")
            if row["empty"] == "unsat":
                if batch:
                    row["batch"] = "unsat"
                row["joint"] = {arm: "unsat" for arm in phase["joint"]}
            else:
                if batch:
                    terms = [encoder.link(windows[i]) * (1 if v else -1) for i, v in batch]
                    any_disagreement = -encoder.conjunction([-v for v in terms])
                    row["batch"] = ind.query(solver, any_disagreement, min(end, process_time() + remaining/2))
                    assert row["batch"] != "sat", (task["serial"], p, "batch", batch)
                for i, arm in enumerate(phase["joint"]):
                    k = s.ARMS.index(arm) * 12
                    terms = [encoder.link(win) for win in windows[k:k+12]]
                    end_query = process_time() + max(0, end - process_time()) / (len(phase["joint"]) - i)
                    status = ind.query(solver, encoder.conjunction(terms), end_query)
                    assert status != "sat", (task["serial"], p, "joint", arm)
                    row["joint"][arm] = status
        rows.append(row)
    json.dump({"phases": rows, "cpu_seconds": process_time(), "work_cpu": process_time()-start},
              sys.stdout, separators=(",", ":"))


def replay_packet(item):
    key, payload = item
    result = w.launch("proof_worker", payload, REPLAY_CAP, script=w.HERE / "verify.py")
    print(f"Replay {key}: {result['cpu_seconds']:.2f} CPU s", flush=True)
    return key, result


def proof_replay():
    begin, wall = s.utc(), perf_counter()
    tasks = s.checked(w.bulk("tasks"), w.inputs()["tasks"])
    packets = w.forecasts()["packets"]
    jobs = {}
    counts = Counter()
    for key, task in tasks.items():
        if task is None:
            continue
        packet = packets[key]
        plan = []
        for phase in range(3):
            rows = [packet[mode]["phases"][phase] for mode in w.METHODS if "phases" in packet[mode]]
            projected = any(["projection", "unsat"] in row["attempts"] for row in rows)
            excluded = any(row["status"] == "unsat" for row in rows)
            batch = {(int(i), val) for row in rows
                     for i, val in row.get("individual", {}).get("ruled_out", {}).items()}
            claims = [arm for arm in s.ARMS if "phases" in packet["joint"]
                      and packet["joint"]["phases"][phase][arm]["status"] == "unsat"]
            plan.append({"projected": projected, "empty": excluded, "batch": sorted(batch), "joint": claims})
            counts["queried_local_polarities"] += len(batch)
        jobs[key] = {**task, "serial": int(key), "plan": plan}
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(pool.map(replay_packet, jobs.items()))
    for result in results.values():
        counts["hard_caps"] += result.get("hard_cap", False)
        for row in result.get("phases", []):
            for field in ("projection", "empty", "batch"):
                if row.get(field, "not_claimed") != "not_claimed":
                    counts[f"{field}_{row[field]}"] += 1
            for status in row["joint"].values():
                counts[f"joint_{status}"] += 1
    s.save(w.receipt("proof_replay"), {"began": begin, "ended": s.utc(),
           "wall_seconds": perf_counter() - wall, "cap": REPLAY_CAP, "counts": dict(counts),
           "source": s.record(w.HERE / "verify.py"), "forecasts": s.record(w.bulk("forecasts")),
           "packets": results})
    print(dict(counts), flush=True)


def tiny():
    begin, wall = s.utc(), perf_counter()
    rng = Random(242067)
    tally = Counter()
    fixtures = list(tiny_cases())
    fixed = [[0, 1, 0, 0, 1, 2, 0, 1, 2, 2, 1, 2],
             [1, 0, 0, 0, 1, 2], [0, 1, 2, 2, 2, 0]]
    fixtures.append(((2, 2, 2), fixed))
    for sizes, training in fixtures:
        pool = check.chart_pool(sizes)
        legal = [[c for c in pool if check.literal_legal_chart(sizes, training, p, c)]
                 for p in range(3)]
        windows = [[tuple(tuple(rng.choices(range(sum(sizes)), k=3)) for _ in range(length))
                    for length in (4, 6, 8, 10)] for p in range(3)]
        if training is fixed:
            assert legal[0] and not legal[1] and not legal[2]
            win = tuple(s.triplets(fixed[0], 0))
            windows[0] = [win, ((0, 0, 0), *win[1:]), (*win[:-1], (3, 1, 3)), win]
        exact = []
        for i in range(len(windows[0])):
            flags = {check.literal_link(chart, windows[p][i]) for p in range(3) for chart in legal[p]}
            exact.append({frozenset(): "unknown", frozenset({True}): "forced_true",
                          frozenset({False}): "forced_false", frozenset({False, True}): "variable"}[frozenset(flags)])
        hint = [{"chart": "".join(map(str, rng.choice(pool)))} for _ in range(3)]
        for hints in (None, hint):
            result = w.forecast(sizes, training, windows, process_time() + 3, hints)
            assert result["predictions"] == exact, (sizes, training, exact, result)
            tally.update(exact)
            tally["forecast_comparisons"] += len(exact)
        for p in range(3):
            rows, clauses, _ = ind.deterministic_model(sizes, training, p)
            with ind.Glucose42(bootstrap_with=clauses) as solver:
                encoding = ind.EqualityLinks(rows, solver.nof_vars(), solver)
                vs = [encoding.link(win) for win in windows[p]]
                assert solver.solve() == bool(legal[p])
                tally["phase_decisions"] += 1
                for win, var in zip(windows[p], vs):
                    flags = {check.literal_link(chart, win) for chart in legal[p]}
                    assert solver.solve(assumptions=[var]) == (True in flags)
                    assert solver.solve(assumptions=[-var]) == (False in flags)
                    tally["link_polarities"] += 2
                for joined in (vs[:2], vs[2:], vs):
                    subset = [windows[p][vs.index(v)] for v in joined]
                    assert solver.solve(assumptions=joined) == any(
                        all(check.literal_link(c, win) for win in subset) for c in legal[p])
                    tally["joint_decisions"] += 1
        tally["packets"] += 1
    assert tally["forced_true"] and tally["forced_false"] and tally["variable"]
    s.save(w.receipt("tiny"), {"began": begin, "ended": s.utc(), "wall_seconds": perf_counter() - wall,
                              "counts": dict(tally), "source": s.record(w.HERE / "verify.py")})
    print(dict(tally), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("tiny", "grade", "proof", "proof_worker"))
    {"tiny": tiny, "grade": summarize, "proof": proof_replay, "proof_worker": proof_worker}[
        parser.parse_args().stage]()
