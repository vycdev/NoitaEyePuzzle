#!/usr/bin/env python3
"""Check exact continuation of fresh false-singleton opening banks."""

import argparse
import itertools
import signal
import subprocess
import sys
from collections import Counter
from pathlib import Path

import audit
from late_banks import ARMS, path_for
from prose import ALPHABET, WIDTH, model
from study_prose import BULK, READERS, RESULT, SIZE, bounded, engine, menu, protocol_pin

import exact
import oracle
from run import file_pin, load, save
from study import CpuCap


CAP = 70.0
NODE_CAP = 5_000
HORIZONS = (32, 40, 64, "full")
WORK = BULK / "continuation"
exact.NODE_CAP = NODE_CAP


def observed_targets():
    case_summary = load(RESULT / "late_banks.json")
    targets = {}
    for packet in case_summary["packets"]:
        if "unknown" in packet:
            continue
        members = {}
        for arm, record in packet["groups"].items():
            if record["false_singleton"]:
                [rival] = record["legal_wrong"]
                members.setdefault(rival["index"], rival["schedules"])
        if members:
            targets[packet["seed"]] = {"plant": None, "targets": members}
    return targets


def constructed_targets():
    targets = {}
    for packet in load(RESULT / "sweep.json")["rows"]:
        if "unknown" in packet:
            continue
        seed = packet["seed"]
        source = path_for(seed)
        groups = load(source / "prefix.json.gz")["groups"]
        sweep = load(source / "sweep.sealed.json.gz")["wrong_by_plant_schedule"]
        arm_members = [set(groups[arm]) for arm in ARMS]
        for plant, candidates in sorted(sweep.items(), key=lambda row: int(row[0])):
            wrong = set(map(int, candidates))
            retained = set()
            for group in arm_members:
                in_arm = wrong & group
                if len(in_arm) == 1:
                    retained.update(in_arm)
            if retained:
                targets[seed] = {
                    "plant": int(plant), "targets": {i: candidates[str(i)] for i in sorted(retained)},
                }
                break
    return targets


def compensated_targets():
    targets = {}
    for packet in load(RESULT / "late_library.json")["rows"]:
        if packet.get("compensated", 0) == 0:
            continue
        seed = packet["seed"]
        source = path_for(seed)
        library = load(source / "late.library.sealed.json.gz")
        closest = min(library["compensated"], key=lambda row: (row["distance"], row["tails"]))
        rows = load(source / "prefix.json.gz")["bank"]
        truth = load(source / "answers.json.gz")["truth"]
        alternate = rows[truth].copy()
        for (panel, boundary), tail in zip(library["panels"], closest["tails"]):
            alternate[panel] = alternate[panel][:boundary] + tail
        model.check_tree(alternate, clipped=True)
        targets[seed] = {
            "plant": None, "targets": {"compensated": closest["settings"]},
            "extra": {"compensated": alternate},
        }
    return targets


def prepare(seed, target):
    source, path = path_for(seed), WORK / str(seed)
    path.mkdir(exist_ok=True)
    prefix_path = source / "prefix.json.gz"
    bank, answers = load(prefix_path)["bank"], load(source / "answers.json.gz")
    index = target["plant"]
    if index is None:
        schedule, deck, wire = tuple(answers["schedule"]), answers["deck"], answers["wire"]
    else:
        schedule, deck = menu()[index], list(range(SIZE))
        wave = engine.encode(answers["bodies"], ALPHABET)
        wire = [audit.reencrypt(row, deck, schedule) for row in wave]
    target_rows = {
        member: [bank[member] if isinstance(member, int) else target["extra"][member], indices]
        for member, indices in target["targets"].items()
    }
    save(path / "cipher.json.gz", {
        "wire": wire, "targets": target_rows, "source_bank": file_pin(prefix_path),
    })
    save(path / "evaluation.json.gz", {
        "schedule": schedule, "deck": deck, "bodies": answers["bodies"],
        "source_answers": file_pin(source / "answers.json.gz"),
    })


def with_named_key(cribs, extra, schedule, deck):
    rows = [oracle.decode_toy(crib, wire, schedule, deck, READERS) for crib, wire in zip(cribs, extra)]
    if not all(len(decoded) == len(row) for decoded, row in zip(rows, extra)):
        return None
    return {"deck": deck, "plaintext": rows}


def solve_one(cribs, wire, index):
    schedule = menu()[index]
    prefix = [row[:WIDTH] for row in wire]
    engine.checked_bindings(cribs, prefix, schedule, SIZE, READERS)
    keys, stages = [], {}
    exhausted = False
    for horizon in HORIZONS:
        if exhausted:
            stages[str(horizon)] = {"state": "infeasible", "inherited": True}
            continue
        extra = [row[WIDTH:] if horizon == "full" else row[WIDTH:horizon] for row in wire]
        witness = next((w for key in keys if (w := with_named_key(cribs, extra, schedule, key)) is not None), None)
        phase = exact.Continuation(cribs, prefix, extra, schedule, SIZE, READERS)
        if witness is None:
            state, witness = phase.query()
            exhausted = state == "infeasible"
        else:
            state = "feasible"
        if witness:
            deck = witness["deck"]
            assert sorted(deck) == list(range(SIZE))
            for crib, plain, early, later in zip(cribs, witness["plaintext"], prefix, extra):
                assert audit.reencrypt(list(crib) + plain, deck, schedule) == early + later
            if deck not in keys:
                keys.append(deck)
        stages[str(horizon)] = {"state": state, "stats": phase.stats, "witness": witness}
    return stages


def solve(path):
    cipher = path / "cipher.json.gz"
    data = load(cipher)
    records = {
        index: {i: solve_one(engine.encode(rows, ALPHABET), data["wire"], i) for i in indices}
        for index, (rows, indices) in data["targets"].items()
    }
    save(path / "continuation.sealed.json.gz", {"cipher": file_pin(cipher), "records": records})


def status_for(states):
    values = set(states)
    if "feasible" in values:
        return "feasible"
    if values == {"infeasible"}:
        return "infeasible"
    return "unknown"


def full_unchanged_suffix(cribs, truth, wire, schedule):
    candidate = [list(crib) + list(row[WIDTH:]) for crib, row in zip(cribs, truth)]
    conflict, bindings = oracle.scan(candidate, wire, schedule, SIZE)
    trace = list(itertools.chain.from_iterable(
        audit.reencrypt(row, list(range(SIZE)), schedule) for row in candidate
    ))
    glyphs = list(itertools.chain.from_iterable(wire))
    assert (conflict is None) == (len(set(zip(trace, glyphs))) == len(set(trace)) == len(set(glyphs)))
    if conflict is not None:
        return {"feasible": False, "conflict": conflict}
    assigned = {slot: glyph for slot, glyph, _ in bindings}
    unused = iter(sorted(set(range(SIZE)) - set(assigned.values())))
    deck = [assigned[i] if i in assigned else next(unused) for i in range(SIZE)]
    assert sorted(deck) == list(range(SIZE))
    assert all(audit.reencrypt(row, deck, schedule) == actual for row, actual in zip(candidate, wire))
    chars = sum(a != b for row, actual in zip(candidate, truth) for a, b in zip(row, actual))
    return {"feasible": True, "deck": deck, "different_characters": chars}


def evaluate(path):
    cipher, final = path / "cipher.json.gz", path / "continuation.sealed.json.gz"
    data, sealed = load(cipher), load(final)
    assert sealed["cipher"] == file_pin(cipher)
    answers = load(path / "evaluation.json.gz")
    truth = engine.encode(answers["bodies"], ALPHABET)
    wire = data["wire"]
    assert all(audit.reencrypt(row, answers["deck"], answers["schedule"]) == actual
               for row, actual in zip(truth, wire))
    metrics = {}
    for member, schedules in sealed["records"].items():
        rows, _ = data["targets"][member]
        cribs = engine.encode(rows, ALPHABET)
        result = {
            str(level): status_for([records[str(level)]["state"] for records in schedules.values()])
            for level in HORIZONS
        }
        suffix = {}
        for i, stages in schedules.items():
            suffix[i] = full_unchanged_suffix(cribs, truth, wire, menu()[int(i)])
            if suffix[i]["feasible"]:
                assert all(row["state"] != "infeasible" for row in stages.values())
        metrics[member] = {
            "horizons": result,
            "settings": {i: {level: row["state"] for level, row in stages.items()}
                         for i, stages in schedules.items()},
            "fixed_suffix": suffix,
        }
    save(path / "score.json", {"metrics": metrics, "sealed": file_pin(final)})


def worker(stage, seed, compensated):
    command = [sys.executable, "-B", __file__, stage, "--seed", str(seed)]
    if compensated:
        command.append("--compensated")
    child = subprocess.run(command)
    if child.returncode in (124, -signal.SIGXCPU):
        save(WORK / str(seed) / "cap.json", {"stage": stage, "budget": CAP})
        return f"{seed} {stage} cap"
    child.check_returncode()
    return f"{seed} {stage} {load(WORK / str(seed) / (stage + '.time.json'))['cpu_seconds']:.3f}"


def main():
    global WORK
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "solve", "evaluate"))
    parser.add_argument("--seed", type=int)
    parser.add_argument("--compensated", action="store_true")
    args = parser.parse_args()
    if args.compensated:
        WORK = BULK / "compensated-continuation"
    if args.seed is not None:
        path = WORK / str(args.seed)
        previous = load(path / "solve.time.json")["cpu_seconds"] if args.stage == "evaluate" else 0
        operation = solve if args.stage == "solve" else evaluate
        try:
            bounded(path, args.stage, CAP - previous, lambda: operation(path))
        except CpuCap:
            sys.exit(124)
        return
    targets = compensated_targets() if args.compensated else observed_targets()
    conditional = not targets and not args.compensated
    if conditional:
        targets = constructed_targets()
    WORK.mkdir(exist_ok=True)
    save(WORK / "selection.json", {"targets": targets, "constructed": conditional})
    for seed, target in targets.items():
        prepare(seed, target)
    for stage in ("solve", "evaluate"):
        for seed in targets:
            if not (WORK / str(seed) / "cap.json").exists():
                print(worker(stage, seed, args.compensated), flush=True)
    rows, totals = [], {str(horizon): Counter() for horizon in HORIZONS}
    for seed in targets:
        path = WORK / str(seed)
        if (path / "cap.json").exists():
            rows.append({"seed": seed, "unknown": load(path / "cap.json")})
            continue
        result = load(path / "score.json")
        for record in result["metrics"].values():
            for horizon in HORIZONS:
                totals[str(horizon)][record["horizons"][str(horizon)]] += 1
        rows.append({
            "seed": seed, **result,
            "timing": {stage: load(path / f"{stage}.time.json") for stage in ("solve", "evaluate")},
        })
    filename = "compensated_continuations.json" if args.compensated else "continuations.json"
    title = ("### Follow-up 9 — Follow compensated pairs past training\n" if args.compensated
             else "### Follow-up 5 — Ask whether fresh false singletons extend\n")
    save(RESULT / filename, {
        "rows": rows, "horizons": totals, "constructed": conditional,
        "protocol": protocol_pin(title, "\n## Results\n"),
        "files": {"driver": file_pin(Path(__file__)), "exact": file_pin(Path(exact.__file__))},
    })
    print("continuations", len(rows), totals, flush=True)


if __name__ == "__main__":
    main()
