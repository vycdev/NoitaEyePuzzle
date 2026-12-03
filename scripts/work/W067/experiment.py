"""Generate, fit and independently grade W067 in distinct commands."""

import argparse
import hashlib
import importlib.util
import itertools
import json
import random
import subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
GENERATED = ROOT / "generated/work_W067"
RESULTS = ROOT / "results/work/W067"
SIZES = (28, 28, 27)
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
CPU_SECONDS = 60
ARMS = ("plant", "null")
PREDICTION = {
    "split": [7, 8, 9],
    "invalid_triplets": 0,
    "recurrence_violations": 0,
    "minimum_links": 8,
}


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path, value):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, separators=(",", ":"), sort_keys=True)
        handle.write("\n")


def w049():
    source = ROOT / "scripts/work/W049/screen.py"
    spec = importlib.util.spec_from_file_location("w049_generator", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def generate():
    generator = w049()
    pairs = [generator.generate_pair(index) for index in range(18000, 18008)]
    identities = [(idx, arm) for idx in range(len(pairs)) for arm in ARMS]
    random.Random(6718000).shuffle(identities)
    train, holdout, answers = {}, {}, {}
    for serial, (idx, arm) in enumerate(identities):
        pair = pairs[idx]
        packet = f"p{serial:02d}"
        train[packet] = pair[arm]["bodies"][:6]
        holdout[packet] = pair[arm]["bodies"][6:]
        answers[packet] = {
            "pair": idx,
            "arm": arm,
            "seed": pair["seed"],
            "phase": pair["phase"],
            "chart": pair["chart"],
            "classes": pair[arm]["classes"],
        }
    files = {"training": train, "holdout": holdout, "answers": answers}
    for name, value in files.items():
        save_json(GENERATED / f"{name}.json", value)
    save_json(RESULTS / "inputs.json", {
        "generated_utc": utc(),
        "packet_count": len(identities),
        "generator_sha256": digest(ROOT / "scripts/work/W049/screen.py"),
        "inputs": {
            name: {"bytes": path.stat().st_size, "sha256": digest(path)}
            for name in files
            for path in [GENERATED / f"{name}.json"]
        },
    })


def run_solver(sizes, bodies, budget=CPU_SECONDS, binary="search"):
    lines = [" ".join(map(str, (*sizes, len(bodies))))]
    lines.extend(" ".join(map(str, (len(body), *body))) for body in bodies)
    run = subprocess.run(
        [str(GENERATED / binary), str(budget)],
        input="\n".join(lines) + "\n",
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(run.stdout)


def select():
    source = GENERATED / "training.json"
    training = load_json(source)
    assert len(training) == 16
    assert all(tuple(map(len, bodies)) == LENGTHS[:6] for bodies in training.values())
    started = utc()
    wall = perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = dict(zip(training, pool.map(lambda bodies: run_solver(SIZES, bodies), training.values())))
    seal = {
        "opened_input": "training.json",
        "training_sha256": digest(source),
        "prediction": PREDICTION,
        "candidate_rule": "first phase, then lexicographic chart, with classes 0/1 canonical",
        "cpu_seconds_per_packet": CPU_SECONDS,
        "started_utc": started,
        "sealed_utc": utc(),
        "wall_seconds": perf_counter() - wall,
        "packets": results,
    }
    path = RESULTS / "selection.json"
    save_json(path, seal)
    save_json(RESULTS / "seal.json", {"selection_sha256": digest(path), "sealed_utc": utc()})
    print(f"Sealed {len(results)} training-only selections")


def inspect(body, phase, chart):
    """Derive profiles first, then compare consecutive imperfect profiles."""
    invalid, imperfect = [], []
    triples = range(phase, len(body) - 2, 3)
    for cell in triples:
        values = [chart[label] for label in body[cell:cell + 3]]
        distinct = set(values)
        if len(distinct) == 1:
            invalid.append(cell)
        elif len(distinct) == 2:
            doubled = next(c for c in distinct if values.count(c) == 2)
            missing = (set(range(3)) - distinct).pop()
            imperfect.append((cell, doubled, missing))
    return {
        "triplets": len(triples),
        "invalid": invalid,
        "imperfect": imperfect,
        "links": len(imperfect[1:]),
        "violations": [
            [p[0], q[0], p[2], q[1]] for p, q in zip(imperfect, imperfect[1:]) if p[2] != q[1]
        ],
    }


def split_score(bodies, phase, chart):
    profiles = [inspect(body, phase, chart) for body in bodies]
    return {
        "triplets": sum(p["triplets"] for p in profiles),
        "invalid_triplets": sum(len(p["invalid"]) for p in profiles),
        "imperfect_triplets": sum(len(p["imperfect"]) for p in profiles),
        "links": sum(p["links"] for p in profiles),
        "recurrence_violations": sum(len(p["violations"]) for p in profiles),
    }


def valid(score):
    return score["invalid_triplets"] == score["recurrence_violations"] == 0


def passes(score):
    return valid(score) and score["links"] >= PREDICTION["minimum_links"]


def canonical(chart):
    swap = next(c for c in chart if c != 2) == 1
    return tuple(1 - cls if swap and cls < 2 else cls for cls in chart)


def literal_first(sizes, bodies):
    n = sum(sizes)
    candidates = []
    for chart in itertools.product(range(3), repeat=n):
        if any(chart.count(c) != size for c, size in enumerate(sizes)):
            continue
        if sizes[0] == sizes[1] and chart != canonical(chart):
            continue
        candidates.append(chart)
    attempts = []
    for phase in range(3):
        winner = next((chart for chart in candidates if valid(split_score(bodies, phase, chart))), None)
        attempts.append((phase, winner))
        if winner is not None:
            break
    return attempts, len(candidates)


def tiny_cases():
    yield (2, 2, 1), [[], [0], [1, 2]]
    yield (2, 2, 1), [[0] * 11]
    yield (2, 2, 1), [[0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3]]
    yield (2, 2, 1), [[0, 1, 0], [1, 0, 1]]
    yield (2, 2, 1), [[0, 1, 0, 2, 3, 4, 2, 4, 2]]
    yield (2, 2, 1), [[0, 0, 1, 1, 0, 1]]
    rng = random.Random(670042)
    for sizes in ((1, 1, 1), (2, 2, 1), (2, 2, 2), (3, 3, 2), (1, 3, 2)):
        for _ in range(48):
            yield sizes, [
                rng.choices(range(sum(sizes)), k=rng.randrange(3, 24))
                for _ in range(rng.randrange(1, 5))
            ]


def tiny():
    counts = Counter()
    started = utc()
    wall = perf_counter()
    for sizes, bodies in tiny_cases():
        expected, num_charts = literal_first(sizes, bodies)
        actual = run_solver(sizes, bodies, budget=3)
        found = [
            (row["phase"], tuple(row["chart"]) if row["status"] == "sat" else None)
            for row in actual["attempts"]
        ]
        assert all(row["status"] != "unknown" for row in actual["attempts"]), actual
        assert expected == found, (sizes, bodies, expected, actual)
        counts["cases"] += 1
        counts["candidate_charts_before_phase_checks"] += num_charts
        counts["attempts"] += len(actual["attempts"])
        for row in actual["attempts"]:
            counts[f"{row['status']}_{row['phase']}"] += 1
    counts = dict(counts)
    counts.update(started_utc=started, ended_utc=utc(), wall_seconds=perf_counter() - wall)
    save_json(RESULTS / "tiny.json", counts)
    print(f"Verified {counts['cases']} exhaustive tiny cases")


def verify_inputs(selection):
    manifest = load_json(RESULTS / "inputs.json")
    for name, expected in manifest["inputs"].items():
        path = GENERATED / f"{name}.json"
        assert digest(path) == expected["sha256"]
        assert path.stat().st_size == expected["bytes"]
    assert manifest["inputs"]["training"]["sha256"] == selection["training_sha256"]
    training, holdout, truth = (
        load_json(GENERATED / f"{name}.json") for name in ("training", "holdout", "answers")
    )
    assert set(training) == set(holdout) == set(truth) == set(selection["packets"])
    return training, holdout, truth


def match_patterns(plant, null, phase):
    matched, renamed = 0, 0
    for b0, b1 in zip(plant, null):
        stop = phase + 3 * ((len(b0) - phase) // 3)
        assert b0[:phase] == b1[:phase] and b0[stop:] == b1[stop:]
        for cell in range(phase, stop, 3):
            t0, t1 = b0[cell:cell + 3], b1[cell:cell + 3]
            equality = lambda t: (t[0] == t[1], t[0] == t[2], t[1] == t[2])
            assert equality(t0) == equality(t1) and len(set(t0)) >= 2
            if len(set(t0)) == 3:
                assert t0 == t1
            elif t0 != t1:
                renamed += 1
            matched += 1
    return matched, renamed


def grade():
    started = utc()
    wall = perf_counter()
    path = RESULTS / "selection.json"
    seal = load_json(RESULTS / "seal.json")
    assert digest(path) == seal["selection_sha256"]
    selection = load_json(path)
    assert selection["prediction"] == PREDICTION
    training, holdout, truth = verify_inputs(selection)
    graded, counters, pairs = {}, Counter(), {}
    for packet, predicted in selection["packets"].items():
        answer = truth[packet]
        chart, phase, arm = answer["chart"], answer["phase"], answer["arm"]
        bodies = training[packet] + holdout[packet]
        assert tuple(map(len, bodies)) == LENGTHS
        assert tuple(chart.count(c) for c in range(3)) == SIZES
        assert all(all(a != b for a, b in zip(body, body[1:])) for body in bodies)
        assert all(all(0 <= label < len(chart) for label in body) for body in bodies)
        trace = [[chart[label] for label in body] for body in bodies]
        assert trace == answer["classes"]
        counters["generated_label_cells_replayed"] += sum(map(len, bodies))
        supplied_fit = split_score(training[packet], phase, chart)
        supplied_test = split_score(holdout[packet], phase, chart)
        assert supplied_fit["invalid_triplets"] == supplied_test["invalid_triplets"] == 0
        if arm == "plant":
            assert valid(supplied_fit) and valid(supplied_test)
        pairs.setdefault(answer["pair"], {})[arm] = answer

        attempts = predicted["attempts"]
        assert [row["phase"] for row in attempts] == list(range(len(attempts)))
        assert all(row["status"] == "unsat" for row in attempts[:-1])
        last = attempts[-1]
        status = last["status"]
        row = {
            "pair": answer["pair"], "arm": arm, "true_phase": phase,
            "oracle_train": supplied_fit, "oracle_holdout": supplied_test,
            "status": status, "selected_phase": None, "pass": None,
        }
        if status == "sat":
            guess = last["chart"]
            selected = last["phase"]
            assert tuple(guess.count(c) for c in range(3)) == SIZES
            assert tuple(guess) == canonical(guess)
            fit = split_score(training[packet], selected, guess)
            assert valid(fit)
            test = split_score(holdout[packet], selected, guess)
            observed = set(itertools.chain.from_iterable(training[packet]))
            row.update(
                selected_phase=selected, train=fit, holdout=test, **{"pass": passes(test)},
                chart_match=max(
                    sum(a == b for a, b in zip(guess, chart)),
                    sum(a == (1 - b if b < 2 else b) for a, b in zip(guess, chart)),
                ),
                labels_seen=len(observed),
            )
            counters["selected_label_cells_replayed"] += sum(map(len, bodies))
        elif status == "unsat":
            assert len(attempts) == 3
            row["pass"] = False
        else:
            assert status == "unknown"
        counters[f"{arm}_{status}"] += 1
        counters[f"{arm}_pass"] += row["pass"] is True
        counters[f"{arm}_supplied_pass"] += passes(supplied_test)
        graded[packet] = row

    for pair in pairs.values():
        plant, null = pair["plant"], pair["null"]
        assert plant["chart"] == null["chart"] and plant["phase"] == null["phase"]
        matched, renamed = match_patterns(plant["classes"], null["classes"], plant["phase"])
        counters["matched_triplet_profiles"] += matched
        counters["renamed_imperfect_triplets"] += renamed

    lower_p, lower_n = counters["plant_pass"], counters["null_pass"]
    upper_p, upper_n = lower_p + counters["plant_unknown"], lower_n + counters["null_unknown"]
    could_pass = upper_p >= 7 and lower_n <= 1
    guaranteed = lower_p >= 7 and upper_n <= 1
    result = {
        "started_utc": started,
        "ended_utc": utc(),
        "wall_seconds": perf_counter() - wall,
        "selection_sha256": seal["selection_sha256"],
        "counts": dict(counters),
        "plant_pass_interval": [lower_p, upper_p],
        "null_pass_interval": [lower_n, upper_n],
        "qualification": "qualified" if guaranteed else "unknown" if could_pass else "failed",
        "packets": graded,
    }
    save_json(RESULTS / "grade.json", result)
    print(json.dumps({key: result[key] for key in ("qualification", "plant_pass_interval", "null_pass_interval")}))


def main():
    commands = {"generate": generate, "tiny": tiny, "select": select, "grade": grade}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=commands)
    argument = parser.parse_args()
    commands[argument.command]()


if __name__ == "__main__":
    main()
