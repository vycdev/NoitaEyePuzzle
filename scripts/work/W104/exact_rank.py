"""Training-only phase nomination, exact chart enumeration and ranking."""

import argparse
import itertools
import json
import math
import os
import resource
import signal
import subprocess
import sys
from collections import Counter
from fractions import Fraction
from time import perf_counter, process_time

import common as c
import opaque as op
import weighted as w
from certify import enumerate_charts
from grade import accepts, independent_score, matching_cells, packed_profiles, replay_selection


COHORT = "exact_rank"
MENUS = ("frequency", "exact_lex", "exact_likelihood")
TIE = 1e-10


def training_events(bodies):
    root, medium, long = op.CUTS
    events = [(0, p, ()) for p in range(root)]
    prior_siblings = []
    for first, second, _ in c.GROUPS:
        events.extend((first, p, tuple(prior_siblings) if p == root else ()) for p in range(root, medium))
        prior_siblings.append(bodies[first][root])
        events.extend((first, p, ()) for p in range(medium, long))
        events.extend((second, p, (bodies[first][medium],) if p == medium else ())
                      for p in range(medium, len(bodies[second])))
        events.extend((first, p, ()) for p in range(long, len(bodies[first])))
    assert len({(i, p) for i, p, _ in events}) == len(events)
    return events


def learned_weights(bodies, events, chart):
    observed = Counter(bodies[i][p] for i, p, _ in events)
    weights, totals = {}, []
    for cls in range(3):
        ranks = sorted((i for i, value in enumerate(chart) if value == cls), key=lambda x: (-observed[x], x))
        for rank, glyph in enumerate(ranks, start=1):
            weights[glyph] = rank ** -0.6
        totals.append(math.fsum(weights[glyph] for glyph in ranks))
    return weights, totals


def class_context(body, phase, chart):
    """Return the unfinished-triplet state before every complete-triplet cell."""
    result = {}
    incoming = None
    for p in range(phase, len(body) - 2, 3):
        triple = tuple(chart[x] for x in body[p:p + 3])
        for k in range(3):
            result[p + k] = (incoming, triple[:k])
        if len(set(triple)) == 2:
            incoming = 3 - sum(set(triple))
    return result


def training_likelihood(bodies, phase, chart):
    events = training_events(bodies)
    weights, totals = learned_weights(bodies, events, chart)
    contexts = [class_context(body, phase, chart) for body in bodies]
    logs = []
    for i, p, siblings in events:
        body = bodies[i]
        label = body[p]
        cls = chart[label]
        conditional = contexts[i].get(p)
        probabilities = op.next_counts(*conditional) if conditional is not None else (1, 1, 1)
        banned = set(siblings)
        if p:
            banned.add(body[p - 1])
        allowed_weight = totals[cls] - math.fsum(weights[x] for x in banned if chart[x] == cls)
        assert label not in banned and probabilities[cls] > 0 and allowed_weight > 0
        logs.append(math.log(probabilities[cls] / sum(probabilities)) + math.log(weights[label] / allowed_weight))
    return math.fsum(logs)


def probability_reference(bodies, phase, chart):
    order = training_events(bodies)
    counters = Counter(bodies[i][p] for i, p, _ in order)
    all_prefixes = {tuple(body[:p]) for body in bodies for p in range(1, len(body) + 1)}
    assert counters == Counter(seq[-1] for seq in all_prefixes)
    ranks = [[x for x in sorted(range(len(chart)), key=lambda a: (-counters[a], a)) if chart[x] == cls]
             for cls in range(3)]
    factors = []
    for i, p, siblings in order:
        body = bodies[i]
        glyph = body[p]
        cls = chart[glyph]
        complete_end = phase + 3 * ((len(body) - phase) // 3)
        if phase <= p < complete_end:
            base = p - ((p - phase) % 3)
            history = packed_profiles([body[:base]], phase, chart)[0]
            imperfect = [row[1:] for row in history if 2 in row[1:]]
            incoming = imperfect[-1].index(0) if imperfect else None
            prefix = tuple(chart[x] for x in body[base:p])
            masses = [Fraction(0), Fraction(0), Fraction(0)]
            for triple in itertools.product(range(3), repeat=3):
                if triple[:len(prefix)] != prefix:
                    continue
                if len(set(triple)) == 3:
                    mass = Fraction(1, 9)
                elif len(set(triple)) == 2 and incoming is None:
                    mass = Fraction(1, 54)
                elif len(set(triple)) == 2 and triple.count(incoming) == 2:
                    mass = Fraction(1, 18)
                else:
                    mass = Fraction(0)
                masses[triple[len(prefix)]] += mass
            class_probability = float(masses[cls] / sum(masses))
        else:
            class_probability = 1 / 3
        excluded = {*siblings, *(body[p - 1:p] if p else [])}
        allowed = {x: 1 / (j + 1) ** 0.6 for j, x in enumerate(ranks[cls]) if x not in excluded}
        factors.append(class_probability * allowed[glyph] / math.fsum(allowed.values()))
    return math.fsum(math.log(math.prod(factors[i:i + 16])) for i in range(0, len(factors), 16))


def fit(bodies, serial):
    import numpy as np
    from scipy.linalg import null_space
    import spectral

    basis = null_space(np.ones((1, spectral.N)))
    weights = 1 + w.exposure(bodies, False)
    phase_rows = []
    for phase in range(3):
        q = spectral.gram(bodies, phase)
        raw, _ = w.alternative_candidates(q, basis, phase, serial, weights)
        row = w.certify(raw, phase, bodies)
        raw_score = min((score["invalid_triplets"] + score["recurrence_violations"]
                         for key in raw for score in [c.prior.split_score(bodies, phase, key)]))
        row["least_raw_violations"] = raw_score
        row["priority"] = 0 if row["legal"] else raw_score
        phase_rows.append(row)
    first_phases = [row for row in phase_rows if row["legal"]]
    frequency = ({"phase": first_phases[0]["phase"], "chart": first_phases[0]["legal"][0]} if first_phases else None)
    first = min(phase_rows, key=lambda row: (row["priority"], row["phase"]))
    phase = first["phase"]
    known = [tuple(map(int, chart)) for chart in first["legal"]]
    exact = enumerate_charts(c.SIZES, bodies, phase, known, deadline=44.5)
    legal = sorted([*known, *exact["extra"]])
    ranked = []
    if exact["status"] == "complete" and legal:
        ranked = [training_likelihood(bodies, phase, chart) for chart in legal]
        best = max(ranked)
        best_index = next(i for i, value in enumerate(ranked) if best - value <= TIE)
        lex = {"phase": phase, "chart": "".join(map(str, legal[0]))}
        likelihood = {"phase": phase, "chart": "".join(map(str, legal[best_index]))}
    else:
        lex = likelihood = None
    encoded = ["".join(map(str, chart)) for chart in legal]
    menus = {
        "frequency": {"phases": phase_rows, "selected": frequency},
        "exact_lex": {"selected": lex}, "exact_likelihood": {"selected": likelihood},
    }
    return {"status": "finished", "menus": menus, "exact": {"phase": phase, "status": exact["status"],
           "legal": encoded, "likelihoods": ranked, "known": len(known), "new": len(exact["extra"])}}


def worker(payload):
    resource.setrlimit(resource.RLIMIT_CPU, (c.BUDGET, c.BUDGET + 1))
    row = fit(payload["bodies"], payload["serial"])
    seconds = process_time()
    if seconds >= c.BUDGET:
        row = {"status": "unknown", "cap": "measured"}
    print(json.dumps({**row, "cpu_seconds": seconds}), flush=True)


def run_worker(item):
    packet, bodies = item
    result = subprocess.run([sys.executable, "-B", str(c.SCRIPTS / "exact_rank.py"), "worker"],
                            input=json.dumps({"serial": int(packet[1:]), "bodies": bodies}), text=True,
                            capture_output=True, check=False, env={**os.environ, **dict.fromkeys(w.THREAD_VARS, "1")})
    if result.returncode == -signal.SIGXCPU:
        return packet, {"status": "unknown", "cap": "SIGXCPU", "cpu_seconds": c.BUDGET}
    if result.returncode:
        raise RuntimeError(f"{packet} failed with {result.returncode} {result.stderr}")
    return packet, json.loads(result.stdout)


def generate():
    started, wall = c.utc(), perf_counter()
    outputs = {stage: {} for stage in ("training", "holdout", "answers")}
    protocol = c.GENERATED / "exact_rank_protocol.md"
    with protocol.open("xb") as handle:
        handle.write(c.NOTE.read_bytes())
    known = c.load(c.receipt("opaque", "freeze"))["sources"]
    for name, metadata in known.items():
        c.verify(c.ROOT / name, metadata)
    freeze = c.receipt(COHORT, "freeze")
    others = {f"scripts/work/W104/{name}.py": c.record(c.SCRIPTS / f"{name}.py")
              for name in ("exact_rank", "certify")}
    others["scripts/work/W067/sat_search.py"] = c.record(c.W067 / "sat_search.py")
    c.save(freeze, {"utc": c.utc(), "protocol": c.record(protocol), "sources": {**known, **others}})
    for i in range(op.PACKETS):
        seeds = [104004000 + 16 * i + role for role in range(5)]
        for stage, value in zip(outputs.values(), op.make_packet(seeds)):
            stage[f"p{i:02d}"] = value
    for stage, values in outputs.items():
        c.save(c.datafile(COHORT, stage), values)
    c.save(c.receipt(COHORT, "inputs"), {"started_utc": started, "ended_utc": c.utc(),
           "wall_seconds": perf_counter() - wall, "freeze": c.record(freeze),
           "files": {stage: c.record(c.datafile(COHORT, stage)) for stage in outputs}})
    print(f"Generated {op.PACKETS} fresh phase-opaque packets", flush=True)


def grade():
    import ambiguity

    started, wall = c.utc(), perf_counter()
    path = c.receipt(COHORT, "predictions")
    c.verify(path, c.load(c.receipt(COHORT, "prediction_seal"))["profiles"])
    readout = c.load(path)
    seal = c.receipt(COHORT, "selection")
    c.verify(seal, readout["selection"])
    c.verify(seal, c.load(c.receipt(COHORT, "selection_seal"))["selection"])
    selected = c.load(seal)["packets"]
    files = c.load(c.receipt(COHORT, "inputs"))["files"]
    raw = {}
    for stage in ("training", "holdout", "answers"):
        path = c.datafile(COHORT, stage)
        c.verify(path, files[stage])
        raw[stage] = c.load(path)
    totals, summaries, replay_error, replayed = Counter(), {}, 0.0, 0
    counts = {name: Counter() for name in MENUS}
    for key, chosen in selected.items():
        training, arms, truth = (raw[name][key] for name in ("training", "holdout", "answers"))
        scores = op.audit_tree(training, arms, truth)
        phase = truth["phase"]
        expected = "".join(map(str, c.prior.canonical(truth["chart"])))
        row = {"true_phase": phase, "scores": scores, "status": chosen["status"]}
        summaries[key] = row
        if chosen["status"] == "unknown":
            totals["unknown"] += 1
            totals["entire_cap"] += 1
            continue
        freq = chosen["menus"]["frequency"]
        replay_selection(training, freq)
        exact = chosen["exact"]
        totals["ranked_true_phase"] += phase == exact["phase"]
        totals[exact["status"]] += 1
        totals["enumerated_charts"] += len(exact["legal"])
        totals["new_charts"] += exact["new"]
        totals["unknown"] += exact["status"] != "complete"
        row["exact"] = {**exact}
        if exact["status"] == "complete" and phase == exact["phase"]:
            assert expected in exact["legal"]
        if exact["status"] == "complete" and exact["legal"]:
            windows = ambiguity.triplet_labels(training, exact["phase"])
            for text, expected_ll in zip(exact["legal"], exact["likelihoods"]):
                chart = tuple(map(int, text))
                assert tuple(chart.count(value) for value in range(3)) == c.SIZES
                assert c.prior.canonical(chart) == chart
                assert ambiguity.prefix_identity(windows, chart)
                profiles = packed_profiles(training, exact["phase"], chart)
                score = independent_score(training, exact["phase"], chart, profiles)
                assert score["illegal"] == score["broken"] == 0
                replay_error = max(replay_error, abs(probability_reference(training, exact["phase"], chart) - expected_ll))
                assert replay_error < 1e-10, replay_error
                replayed += 1
            reference = sorted(exact["legal"])
            best = max(exact["likelihoods"])
            check = next(text for text, score in zip(reference, exact["likelihoods"]) if best - score <= TIE)
            assert check == chosen["menus"]["exact_likelihood"]["selected"]["chart"]
            assert reference[0] == chosen["menus"]["exact_lex"]["selected"]["chart"]
        for menu, data in chosen["menus"].items():
            pick = data["selected"]
            row[menu] = {"selected": pick, "arms": {}}
            if not pick:
                continue
            selected_phase, text = pick["phase"], pick["chart"]
            chart = tuple(map(int, text))
            target = counts[menu]
            target["charts_selected"] += 1
            target["generating_chart_selected"] += selected_phase == phase and text == expected
            for arm, test in arms.items():
                counts_rows = packed_profiles(test, selected_phase, chart)
                assert counts_rows == readout["packets"][key][menu][arm]
                exact_profile = counts_rows == truth["profiles"][arm] and selected_phase == phase
                scores = independent_score(test, selected_phase, chart, counts_rows)
                passed = accepts(scores) and (arm != "plant" or exact_profile)
                target[arm] += passed
                target[f"{arm}_observable"] += accepts(scores)
                target[f"{arm}_profiles_matched"] += matching_cells(counts_rows, truth["profiles"][arm])
                row[menu]["arms"][arm] = {**scores, "exact": exact_profile, "pass": passed}
    main = counts["exact_likelihood"]
    if main["plant"] >= 24 and max(main["swap"], main["rotation"]) + totals["unknown"] <= 2:
        verdict = "TOOL"
    elif main["plant"] + totals["unknown"] < 24 or max(main["swap"], main["rotation"]) > 2:
        verdict = "NOTHING"
    else:
        verdict = "UNCLEAR"
    c.save(c.receipt(COHORT, "grade"), {
        "started_utc": started, "ended_utc": c.utc(), "wall_seconds": perf_counter() - wall,
        "verdict": verdict, "totals": dict(totals), "counts": {name: dict(value) for name, value in counts.items()},
        "maximum_replayed_ll_error": replay_error, "ll_charts_replayed": replayed, "packets": summaries,
    })
    print(verdict, dict(totals), {name: dict(value) for name, value in counts.items()}, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "select", "worker", "predict", "grade"))
    stage = parser.parse_args().stage
    if stage == "worker":
        worker(json.load(sys.stdin))
    else:
        w.COHORT = COHORT
        w.run_worker = run_worker
        {"generate": generate, "select": w.select, "predict": w.predict, "grade": grade}[stage]()
