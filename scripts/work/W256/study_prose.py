#!/usr/bin/env python3
"""Run the frozen W256 bank screen with separate prepare, fit, predict and score stages."""

import argparse
import hashlib
import math
import resource
import signal
import subprocess
import sys
import time
from collections import Counter

from prose import ALPHABET, GRIMM, KALEVALA, ROOT, WIDTH, draw_bank, model, pools, stream
import audit
import engine
import oracle
from run import file_pin, json_bytes, load, save
from study import CpuCap, grade, stop_at_cap

BULK = ROOT / "generated/work_W256"
RESULT = ROOT / "results/work/W256"
NOTE = ROOT / "notes/work/WORK_W256.md"
CAP = 90.0
SEEDS = range(256010, 256026)
STAGES = ("prepare", "fit", "predict", "score")
NAME = "FI30"
SIZE, READERS, HOLD = model.SIZE, len(ALPHABET), model.HOLD
CASES = ("planted", "anchored")
FILES = (
    GRIMM, KALEVALA,
    "scripts/tier1_affine_rank_insertion.py", "scripts/tier1_insertion_crib_projection.py",
    *(f"scripts/work/W122/{name}.py" for name in (
        "model", "run", "oracle", "slots", "force", "natural_library", "wrong_extension", "continuation",
    )),
    *(f"scripts/work/W240/{name}" for name in (
        "source.py", "engine.py", "exact.py", "menu.c", "study.py", "stress.py",
    )),
    *(f"scripts/work/W256/{name}.py" for name in ("prose", "audit", "study_prose")),
)
engine.BULK = BULK


def menu():
    return engine.action_menu(NAME)


def protocol_pin(start="## Test as fixed before running\n", stop="\n## What was run\n"):
    text = NOTE.read_text(encoding="utf-8").split(start, 1)[1].split(stop, 1)[0]
    return hashlib.sha256(text.encode()).hexdigest()


def manifest():
    files = {path: file_pin(ROOT / path) for path in FILES}
    files[str((BULK / "menu.so").relative_to(ROOT))] = file_pin(BULK / "menu.so")
    data = {
        "files": files, "protocol_sha256": protocol_pin(), "python": sys.version,
        "menu_sha256": hashlib.sha256(json_bytes(menu())).hexdigest(),
        "schedule_representatives": len(menu()), "packet_cpu_cap_seconds": CAP,
        "planned_seeds": list(SEEDS), "sources": pools()[3], "eye_data": False,
    }
    save(BULK / "inputs.json", data)
    return data


def prepare(path, seed):
    data = draw_bank(seed)
    if data is None:
        save(path / "unavailable.json", {"reason": "source support exhausted", "source_attempts": 128})
        return
    bodies, members, origins = data
    deck = list(range(SIZE))
    schedule = stream(seed, "schedule").choice(menu())
    stream(seed, "deck").shuffle(deck)
    a, b, depth = schedule
    ranks = {p: (a * i + b) % SIZE for i, p in enumerate(ALPHABET)}
    plant = [model.encrypt(body, deck, depth, ranks)[0] for body in bodies]
    control, permutations = audit.anchored(seed, plant, SIZE, model.FORKS)
    for wire in (plant, control):
        model.check_tree(wire)
        assert not any(a == b for row in wire for a, b in zip(row, row[1:]))
    wires = dict(zip(CASES, (plant, control)))
    save(path / "prefix.json.gz", {
        "bank": [member[0] for member in members],
        "wires": {case: [row[:WIDTH] for row in wire] for case, wire in wires.items()},
    })
    save(path / "hold-cipher.json.gz", {
        "wires": {case: [row[WIDTH:WIDTH + HOLD] for row in wire] for case, wire in wires.items()},
    })
    save(path / "answers.json.gz", {
        "bodies": bodies, "deck": deck, "schedule": schedule,
        "wires": wires, "maps": permutations, "source": origins,
        "labels": [member[1] for member in members],
        "origins": [member[2] for member in members],
    })


def fit(path, seed):
    prefix_path = path / "prefix.json.gz"
    prefix = load(prefix_path)
    bank = [engine.encode(rows, ALPHABET) for rows in prefix["bank"]]
    records, checks = {}, {}
    for case, wire in prefix["wires"].items():
        matches = engine.census(bank, wire, menu(), SIZE, READERS)
        records[case] = matches
        checks[case] = engine.binding_replays(bank, wire, menu(), matches, SIZE, READERS)
    assert records["planted"]["separate"] == records["anchored"]["separate"]
    save(path / "fit.sealed.json.gz", {
        "prefix": file_pin(prefix_path), "matches": records, "replays": checks,
    })


def predict(path, seed):
    prefix = load(path / "prefix.json.gz")
    hold_path = path / "hold-cipher.json.gz"
    fit_path = path / "fit.sealed.json.gz"
    hold, fit_record = load(hold_path), load(fit_path)
    assert fit_record["prefix"] == file_pin(path / "prefix.json.gz")
    bank = [engine.encode(rows, ALPHABET) for rows in prefix["bank"]]
    forecasts = {}
    for case in CASES:
        forecasts[case] = engine.forecast_bank(
            bank, prefix["wires"][case], hold["wires"][case],
            menu(), fit_record["matches"][case], SIZE, READERS
        )
    assert forecasts["planted"]["separate"] == forecasts["anchored"]["separate"]
    save(path / "forecast.sealed.json.gz", {
        "fit": file_pin(fit_path), "hold": file_pin(hold_path), "forecasts": forecasts,
    })


def mode_metrics(fits, forecasts, answers, actual):
    truth = answers["labels"].index("truth")
    members = [i for i, schedules in enumerate(fits) if schedules]
    absent = [i for i in members if i != truth]
    return {
        "legal_members": [dict(index=i, kind=answers["labels"][i], schedule_indices=fits[i]) for i in members],
        "truth_survives": truth in members,
        "sole_true": members == [truth],
        "sole_false_control": len(absent) == 1,
        "wrong_survivors": len(absent),
        "false_control_empty": not absent,
        "sole_member_independent_deck": len(members) == 1,
        "forecast": grade(forecasts["present"], actual, ALPHABET),
        "truth_removed_forecast": grade(forecasts["leave_one_out"][truth], actual, ALPHABET),
        "continuation_contradictions": sum(forecasts["contradictions"]),
    }


def score(path, seed):
    keys = ("prefix", "hold-cipher", "fit.sealed", "forecast.sealed", "answers")
    paths = {name: path / f"{name}.json.gz" for name in keys}
    pins = {name: file_pin(file) for name, file in paths.items()}
    prefix, hold, fitted, predictions, answers = [load(paths[name]) for name in keys]
    assert fitted["prefix"] == pins["prefix"] and predictions["fit"] == pins["fit.sealed"]
    assert predictions["hold"] == pins["hold-cipher"]
    audit.verify_bank(prefix["bank"], answers)
    schedule, deck = tuple(answers["schedule"]), answers["deck"]
    assert sorted(deck) == list(range(SIZE))
    plant_index = menu().index(schedule)
    a, b, depth = schedule
    mirror = SIZE - a, SIZE - 1 - b, SIZE - 1 - depth
    truth = answers["labels"].index("truth")
    coded = engine.encode(answers["bodies"], ALPHABET)
    actual = [row[WIDTH:WIDTH + HOLD] for row in answers["bodies"]]
    results = {}
    for case in CASES:
        wire = answers["wires"][case]
        assert [row[:WIDTH] for row in wire] == prefix["wires"][case]
        assert [row[WIDTH:WIDTH + HOLD] for row in wire] == hold["wires"][case]
        for panel, (plaintext, row) in enumerate(zip(coded, wire)):
            key = deck if case == "planted" else [answers["maps"][panel][g] for g in deck]
            assert oracle.trace(plaintext, key, schedule)[0] == row
            assert audit.reencrypt(plaintext, key, schedule) == row
            assert audit.reencrypt(plaintext, key[::-1], mirror) == row
        results[case] = {}
        for mode in engine.MODES:
            matches = fitted["matches"][case][mode]
            if case == "planted" or mode == "separate":
                assert plant_index in matches[truth]
            results[case][mode] = mode_metrics(matches, predictions["forecasts"][case][mode], answers, actual)
    save(path / "score.json", {
        "seed": seed, "source": answers["source"], "truth": truth, "schedule": schedule,
        "full_labels": len({g for row in answers["wires"]["planted"] for g in row}),
        "changed_glyphs": sum(
            x != y for a, b in zip(*[answers["wires"][case] for case in CASES]) for x, y in zip(a, b)
        ),
        "actual_hold": actual, "modes": results, "replays": fitted["replays"], "pins": pins,
    })


OPERATIONS = dict(zip(STAGES, (prepare, fit, predict, score)))


def bounded(path, label, seconds, operation):
    began, wall = time.process_time(), time.monotonic()
    if seconds <= 0:
        raise CpuCap()
    signal.signal(signal.SIGPROF, stop_at_cap)
    signal.setitimer(signal.ITIMER_PROF, seconds)
    resource.setrlimit(resource.RLIMIT_CPU, (math.ceil(began + seconds), math.ceil(began + seconds) + 1))
    try:
        operation()
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    elapsed = time.process_time() - began
    if elapsed > seconds:
        raise CpuCap()
    save(path / f"{label}.time.json", {"cpu_seconds": elapsed, "wall_seconds": time.monotonic() - wall})


def ticket(seed):
    return BULK / f"FI30-{seed}"


def run_stage(stage):
    for seed in SEEDS:
        path = ticket(seed)
        if any((path / name).exists() for name in ("cap.json", "unavailable.json", f"{stage}.time.json")):
            continue
        path.mkdir(exist_ok=True)
        cmd = [sys.executable, "-B", __file__, stage, "--seed", str(seed)]
        child = subprocess.run(cmd)
        if child.returncode in (124, -signal.SIGXCPU):
            save(path / "cap.json", {"stage": stage, "budget": CAP})
            print(seed, stage, "CPU cap", flush=True)
        else:
            child.check_returncode()
            print(seed, stage, f'{load(path / (stage + ".time.json"))["cpu_seconds"]:.3f} CPU s', flush=True)


def summarize():
    rows = []
    for seed in SEEDS:
        path = ticket(seed)
        cap, unavailable = path / "cap.json", path / "unavailable.json"
        if cap.exists() or unavailable.exists():
            problem = cap if cap.exists() else unavailable
            row = {"seed": seed, "incomplete": load(problem)}
        else:
            row = load(path / "score.json")
        row["timing"] = {
            stage: load(path / f"{stage}.time.json")
            for stage in STAGES if (path / f"{stage}.time.json").is_file()
        }
        rows.append(row)
    summary = {}
    for case in CASES:
        summary[case] = {}
        for mode in engine.MODES:
            count = Counter()
            for row in rows:
                if "incomplete" in row:
                    count["incomplete"] += 1
                    continue
                stats = row["modes"][case][mode]
                count["complete"] += 1
                for key in ("truth_survives", "sole_true", "sole_false_control", "wrong_survivors",
                            "false_control_empty", "sole_member_independent_deck"):
                    count[key] += stats[key]
                count["any_member"] += bool(stats["legal_members"])
                count["schedule_memberships"] += sum(len(x["schedule_indices"]) for x in stats["legal_members"])
                for key in ("forecast", "truth_removed_forecast"):
                    score = stats[key]
                    for amount in ("correct", "errors", "complete_panels", "qualifies"):
                        count[f"{key}_{amount}"] += score[amount]
            summary[case][mode] = count
    primary = summary["planted"]["shared"]
    passed = (primary["complete"] == len(SEEDS) and primary["sole_true"] >= 12
              and primary["sole_false_control"] <= 1 and primary["forecast_qualifies"] >= 11
              and primary["forecast_errors"] == 0)
    save(RESULT / "primary.json", {
        "manifest": load(BULK / "inputs.json"), "tiny": load(RESULT / "tiny.json"),
        "summary": summary, "thresholds_met": passed, "rows": rows,
    })
    print(json_bytes({"summary": summary, "thresholds_met": passed}).decode(), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "manifest", "toys", *STAGES, "summarize"))
    parser.add_argument("--seed", type=int, choices=SEEDS)
    args = parser.parse_args()
    if args.seed is not None:
        path = ticket(args.seed)
        previous = STAGES[:STAGES.index(args.stage)]
        used = sum(load(path / f"{stage}.time.json")["cpu_seconds"] for stage in previous)
        try:
            bounded(path, args.stage, CAP - used, lambda: OPERATIONS[args.stage](path, args.seed))
        except CpuCap:
            sys.exit(124)
    elif args.stage == "manifest":
        manifest()
    elif args.stage == "toys":
        began = time.process_time()
        counts = audit.toys()
        save(RESULT / "tiny.json", {"counts": counts, "cpu_seconds": time.process_time() - began})
    elif args.stage in STAGES:
        run_stage(args.stage)
    elif args.stage == "summarize":
        summarize()
    else:
        manifest()
        if not (RESULT / "tiny.json").exists():
            subprocess.run([sys.executable, "-B", __file__, "toys"], check=True)
        for stage in STAGES:
            run_stage(stage)
        summarize()


if __name__ == "__main__":
    main()
