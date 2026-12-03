"""Fresh hidden-phase replay with alternate class naming and wider observations."""

import argparse
import itertools
import json
import os
import resource
import signal
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter, process_time

import run
import common as c
import opaque
from grade import W049, packed_profiles

import audit
import locality
import model
import replay


NCASES = 48
GUARDS = {"fit": 75, "forecast": 13}
WIDTHS = (12, None)
GAUGES = ("size", "exposure")
PRIMARY = "all_exposure"


def saved(stage):
    return run.GENERATED / f"anchored_{stage}.json"


def receipt(stage):
    return run.RESULTS / f"anchored_{stage}.json"


def tag(width, gauge):
    return f"{width or 'all'}_{gauge}"


def generate():
    start, wall = c.utc(), perf_counter()
    protocol = run.GENERATED / "anchored_protocol.md"
    with protocol.open("xb") as f:
        f.write(run.NOTE.read_bytes())
    sources = run.source_paths() + [run.SCRIPTS / f"{name}.py" for name in ("replay", "locality", "anchored")]
    freeze = {"protocol": c.record(protocol),
              "sources": {str(path.relative_to(run.ROOT)): c.record(path) for path in sources}}
    c.save(receipt("freeze"), {"utc": c.utc(), **freeze})
    cases = {stage: {} for stage in ("train", "queries", "truth")}
    for serial in range(NCASES):
        case = f"a{serial:02d}"
        training, arms, truth = opaque.make_packet(run.seeds(serial, "anchored"))
        cases["train"][case] = training
        cases["queries"][case] = [
            {arm: [locality.windows(body, phase, None) for body in bodies] for arm, bodies in arms.items()}
            for phase in range(3)
        ]
        cases["truth"][case] = {"arms": arms, "answer": truth}
    for stage, payload in cases.items():
        c.save(saved(stage), payload)
    c.save(receipt("inputs"), {"began_utc": start, "sealed_utc": c.utc(),
           "wall_seconds": perf_counter() - wall, "freeze": c.record(receipt("freeze")),
           "files": {name: c.record(saved(name)) for name in cases}})
    print(f"Sealed {NCASES} fresh anchored packets", flush=True)


def inputs():
    manifest = c.load(receipt("inputs"))
    path = receipt("freeze")
    c.verify(path, manifest["freeze"])
    freeze = c.load(path)
    c.verify(run.GENERATED / "anchored_protocol.md", freeze["protocol"])
    for name, metadata in freeze["sources"].items():
        c.verify(run.ROOT / name, metadata)
    return manifest["files"]


def load(stage, files):
    path = saved(stage)
    c.verify(path, files[stage])
    return c.load(path)


def load_sealed(stage):
    return load(stage, c.load(receipt(f"{stage}_seal"))["files"])


def fit(training):
    checks = [
        replay.search(c.SIZES, training, phase, seconds=16, census_seconds=0, maximum=1)
        for phase in range(3)
    ]
    statuses = [row["status"] for row in checks]
    result = {"statuses": statuses, "phase_times": [row["first_cpu_seconds"] for row in checks]}
    if Counter(statuses) != {"sat": 1, "unsat": 2}:
        return result
    phase = statuses.index("sat")
    first = process_time()
    if first >= 73:
        return {**result, "phase": phase, "census": "unknown", "charts": []}
    # The census is a fresh solve with a shared 24-second first-witness and enumeration allowance.
    labels, clauses, _ = replay.deterministic_model(c.SIZES, training, phase)
    deadline = min(first + 24, 73)
    charts = []
    with replay.Glucose42(bootstrap_with=clauses) as solver:
        outcome = replay.ask(solver, deadline)
        while outcome is True and len(charts) < 512:
            key = replay.extract(labels, solver)
            charts.append("".join(map(str, key)))
            solver.add_clause([-row[cls] for row, cls in zip(labels, key)])
            outcome = replay.ask(solver, deadline)
    status = {False: "complete", None: "unknown", True: "limit"}[outcome]
    if status == "complete":
        assert charts
    return {**result, "phase": phase, "census": status, "charts": charts,
            "census_cpu_seconds": process_time() - first}


def glyph_order(training):
    counts = Counter(itertools.chain.from_iterable(training))
    return sorted(range(sum(c.SIZES)), key=lambda g: (-counts[g], g))


def rename(chart, order):
    named = {original: new for new, original in enumerate(dict.fromkeys(chart[glyph] for glyph in order))}
    return tuple(named[value] for value in chart)


def inside(rows, charts):
    by_chart = []
    for chart in charts:
        all_profiles = [[[p, *model.counts(triple, chart)] for p, triple in body] for body in rows]
        links, broken = audit.score_again(all_profiles)
        admissible = not broken and all(3 not in row[1:] for body in all_profiles for row in body)
        by_chart.append((all_profiles, links, admissible))
    profiles = [
        [list(item) for item in sorted(set.intersection(*(set(map(tuple, values[0][bi])) for values in by_chart)))]
        for bi in range(len(rows))
    ]
    joint = set.intersection(*(values[1] for values in by_chart))
    return {"profiles": profiles, "joint_links": sorted(joint),
            "legal_charts": [i for i, (_, _, legal) in enumerate(by_chart) if legal]}


def forecast(packet):
    fitted, training, query = (packet[key] for key in ("fit", "train", "queries"))
    if fitted.get("census") != "complete":
        return {"abstained": True}
    phase = fitted["phase"]
    charts = [tuple(map(int, key)) for key in fitted["charts"]]
    exposed = [rename(chart, glyph_order(training)) for chart in charts]
    predict = {}
    for width in WIDTHS:
        settings = {arm: [body[:width] for body in bodies] for arm, bodies in query[phase].items()}
        for gauge, bank in zip(GAUGES, (charts, exposed)):
            predict[tag(width, gauge)] = {arm: inside(bodies, bank) for arm, bodies in settings.items()}
    return {"phase": phase, "menu": predict}


def worker(stage):
    guard = GUARDS[stage]
    resource.setrlimit(resource.RLIMIT_CPU, (guard, guard + 1))
    task = json.load(sys.stdin)
    result = fit(task) if stage == "fit" else forecast(task)
    cpu = process_time()
    if cpu >= guard:
        result = {"cap": "measured"}
    print(json.dumps({**result, "cpu_seconds": cpu}), flush=True)


def job(stage, task):
    key, payload = task
    result = subprocess.run([sys.executable, "-B", __file__, stage + "_worker"], input=json.dumps(payload),
                            text=True, capture_output=True, check=False,
                            env={**os.environ, "TMPDIR": str(run.GENERATED), "OMP_NUM_THREADS": "1"})
    if result.returncode == -signal.SIGXCPU:
        row = {"cap": "SIGXCPU", "cpu_seconds": GUARDS[stage]}
    elif result.returncode:
        raise RuntimeError(f"{key} {stage} exited with {result.returncode}\n{result.stderr}")
    else:
        row = json.loads(result.stdout)
    print(f"anchored {stage} {key} {row['cpu_seconds']:.2f} CPU s", flush=True)
    return key, row


def run_stage(stage):
    began, wall = c.utc(), perf_counter()
    files = inputs()
    training = load("train", files)
    if stage == "fit":
        tasks = training
    else:
        fitted = load_sealed("fit")["packets"]
        queries = load("queries", files)
        tasks = {case: {"fit": fitted[case], "train": body, "queries": queries[case]}
                 for case, body in training.items()}
    with ThreadPoolExecutor(max_workers=2) as pool:
        result = dict(pool.map(lambda task: job(stage, task), tasks.items()))
    if stage == "forecast":
        assert all(result[key]["cpu_seconds"] + fitted[key]["cpu_seconds"] < 90 for key in result)
    c.save(saved(stage), {"began_utc": began, "sealed_utc": c.utc(), "wall_seconds": perf_counter() - wall,
                         "cpu_seconds": sum(row["cpu_seconds"] for row in result.values()), "packets": result})
    c.save(receipt(f"{stage}_seal"), {"utc": c.utc(), "files": {stage: c.record(saved(stage))}})


def reference(bodies, phase, width, chart):
    forecasts = [[row for row in body if row[0] >= opaque.PROTECT][:width]
                 for body in packed_profiles(bodies, phase, chart)]
    links = set()
    for bi, rows in enumerate(forecasts):
        for left, right in itertools.combinations(range(len(rows)), 2):
            a, b = rows[left], rows[right]
            if right - left < 2 or 2 not in a[1:] or 2 not in b[1:]:
                continue
            if all(row[1:] == [1, 1, 1] for row in rows[left + 1:right]) and a[1:].index(0) == b[1:].index(2):
                links.add((bi, a[0], b[0]))
    sliced = [[chart[glyph] for glyph in body[rows[0][0]:rows[-1][0] + 3]]
              for body, rows in zip(bodies, forecasts)]
    stats = W049.score_split(sliced, 0)
    return forecasts, links, not (stats["recurrence_violations"] or stats["class_violations"])


def reference_naming(training, chart):
    observed = [glyph for body in training for glyph in body]
    ordered = sorted(range(len(chart)), key=lambda g: (-observed.count(g), g))
    names = sorted(range(3), key=lambda cls: next(index for index, glyph in enumerate(ordered)
                                                 if chart[glyph] == cls))
    return tuple(names.index(cls) for cls in chart)


def independent_output(bodies, phase, width, chart_set, recorded, actual):
    references = [reference(bodies, phase, width, key) for key in chart_set]
    anchor = references[0][0]
    shared = [[row for i, row in enumerate(sample) if all(alt[0][bi][i] == row for alt in references)]
              for bi, sample in enumerate(anchor)]
    joint = sorted(set.intersection(*(row[1] for row in references)))
    survives = [i for i, row in enumerate(references) if row[2]]
    assert shared == recorded["profiles"]
    assert joint == list(map(tuple, recorded["joint_links"]))
    assert survives == recorded["legal_charts"]
    exact = reference(bodies, phase, width, actual)[0]
    wrong = sum(row not in expected for body, expected in zip(shared, exact) for row in body)
    assert wrong == 0
    links = audit.link_score(shared)
    coverage = links["profiles"]
    assert set(links["verified"]) <= set(joint)
    return {
        "profiles": coverage, "wrong": wrong, "marginal_links": len(links["verified"]), "joint_links": len(joint),
        "admissible_charts": len(survives),
        "marginal_accept": coverage >= 18 and len(links["verified"]) >= 4,
        "joint_accept": coverage >= 18 and len(joint) >= 4,
        "joint_veto_accept": coverage >= 18 and len(joint) >= 4 and bool(survives),
    }


def independent_census(training, frozen):
    rows = []
    for phase, status in enumerate(frozen["statuses"]):
        start = process_time()
        if status != "sat":
            answer, _, _ = model.phase_boolean(c.SIZES, training, phase, start + 5)
            if answer is not None and answer != "unknown" and status != "unknown":
                assert answer == status
            rows.append({"phase": phase, "audit": answer})
            continue
        if frozen.get("census") != "complete":
            rows.append({"phase": phase, "audit": "not_run"})
            continue
        glyphs, clauses, _ = model.sat_search.model(c.SIZES, training, phase)
        blocked = [[-row[int(cls)] for row, cls in zip(glyphs, key)] for key in frozen["charts"]]
        with model.solver_for([*clauses, *blocked]) as alt:
            answer = model.search(alt, [], start + 12)
        assert answer is not True
        rows.append({"phase": phase, "audit": "complete" if answer is False else "unknown"})
    return rows


def grade():
    begin, wall = c.utc(), perf_counter()
    files = inputs()
    fitted, scores = load_sealed("fit"), load_sealed("forecast")
    training = load("train", files)
    truth = load("truth", files)
    cases, totals, summary = {}, Counter(), {}
    for case, true in truth.items():
        bodies, answer = true["arms"], true["answer"]
        true_chart = c.prior.canonical(answer["chart"])
        opaque.audit_tree(training[case], bodies, answer)
        assert answer["seeds"] == run.seeds(int(case[1:]), "anchored")
        selected, forecasted = fitted["packets"][case], scores["packets"][case]
        phase = selected.get("phase")
        row = cases[case] = {
            "phase": phase, "generating_phase": answer["phase"], "statuses": selected.get("statuses"),
            "census": selected.get("census"), "chart_count": len(selected.get("charts", [])),
        }
        totals["binary_phase_certificates"] += phase is not None
        if phase is not None:
            assert phase == answer["phase"]
        if int(case[1:]) < 8 and selected.get("statuses"):
            row["alternate_replay"] = independent_census(training[case], selected)
        if selected.get("census") != "complete" or "menu" not in forecasted:
            totals["abstained"] += 1
            continue
        assert forecasted["phase"] == phase
        keys = [tuple(map(int, chart)) for chart in selected["charts"]]
        exposed = [reference_naming(training[case], chart) for chart in keys]
        assert true_chart in keys
        assert all(audit.valid_chart(c.SIZES, training[case], phase, chart) for chart in keys)
        row["training_restrictions"] = len({tuple(chart[g] for g in set(itertools.chain.from_iterable(training[case])))
                                           for chart in exposed})
        totals["complete_charts"] += len(keys)
        totals["unique_chart"] += len(keys) == 1
        totals["purely_unseen_ambiguity"] += len(keys) > 1 and row["training_restrictions"] == 1
        row["scores"] = {}
        for width in WIDTHS:
            for gauge, chart_set, target in zip(GAUGES, (keys, exposed),
                                                (true_chart, reference_naming(training[case], true_chart))):
                name = tag(width, gauge)
                totals_by_arm = summary.setdefault(name, {arm: Counter() for arm in c.ARMS})
                outcome = row["scores"][name] = {}
                for arm, heldout in bodies.items():
                    scored = independent_output(heldout, phase, width, chart_set,
                                                forecasted["menu"][name][arm], target)
                    outcome[arm] = scored
                    totals_by_arm[arm].update(scored)
    qualification = summary.get(PRIMARY, {})
    passed = (qualification and qualification["plant"]["joint_veto_accept"] >= 36
              and max(qualification[arm]["joint_veto_accept"] for arm in ("swap", "rotation")) <= 3
              and qualification["plant"]["wrong"] == 0)
    c.save(receipt("grade"), {
        "began_utc": begin, "ended_utc": c.utc(), "wall_seconds": perf_counter() - wall,
        "fit": {k: v for k, v in fitted.items() if k != "packets"},
        "forecast": {k: v for k, v in scores.items() if k != "packets"},
        "totals": dict(totals), "summary": summary, "threshold_met": bool(passed), "packets": cases,
    })
    print("Anchored threshold met:", bool(passed), dict(totals), summary, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "fit", "forecast", "grade", "fit_worker", "forecast_worker"))
    stage = parser.parse_args().stage
    if stage == "generate":
        generate()
    elif stage == "grade":
        grade()
    elif stage.endswith("_worker"):
        worker(stage.split("_")[0])
    else:
        run_stage(stage)
