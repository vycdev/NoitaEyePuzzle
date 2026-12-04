#!/usr/bin/env python3
"""Fresh matched banks with uniform and minimum-distance natural tails."""

import argparse
import json
import signal
import subprocess
import sys
from collections import Counter

from source import ROOT, libraries, model, prepare, stream, verse_halves
from engine import BULK, MODES, RESULT, action_menu, encode
from run import consensus, file_pin, load, save
from stress import bounded
from study import CAP, STAGES, CpuCap, fit, grade, packet_path, pin_note, predict

import oracle


SEEDS = {"EN27": range(240110, 240122), "FI30": range(240130, 240142)}
ARMS = ("uniform", "closest")


def build(path, inventory, seed):
    prefix, hold, answers = prepare(inventory, seed, action_menu(inventory))
    uniform = list(map(tuple, prefix["bank"]))
    truth = uniform[answers["labels"].index("truth")]
    early, _ = verse_halves(inventory)
    ranked = {}
    for panel, boundary, tails, _, _ in libraries(early, truth):
        correct = truth[panel][boundary:]
        for tail, origin in tails.items():
            distance = sum(a != b for a, b in zip(tail, correct))
            ranked.setdefault(distance, []).append((panel, boundary, tail, origin))
    rng = stream(seed, "closest-ties")
    selected = []
    for distance in sorted(ranked):
        pool = ranked[distance]
        selected.extend(rng.sample(pool, min(len(pool), 15 - len(selected))))
        if len(selected) == 15:
            break
    assert len(selected) == 15
    close_labels = {rows: label for rows, label in zip(uniform, answers["labels"]) if label != "terminal"}
    for panel, boundary, tail, _ in selected:
        replacement = truth[:panel] + (truth[panel][:boundary] + tail,) + truth[panel + 1:]
        model.check_tree(replacement, clipped=True)
        assert replacement not in close_labels
        close_labels[replacement] = "terminal"
    close = list(close_labels)
    assert len(close) == 32
    stream(seed, "closest-bank-order").shuffle(close)
    union = sorted(set(uniform) | set(close))
    groups = {name: [union.index(entry) for entry in bank] for name, bank in zip(ARMS, (uniform, close))}
    prefix["bank"], prefix["groups"] = union, groups
    answers["closest"] = selected
    answers["labelled_uniform"] = dict(zip(groups["uniform"], answers["labels"]))
    answers["labelled_closest"] = {i: close_labels[union[i]] for i in groups["closest"]}
    answers["truth_index"] = union.index(truth)
    answers["available_distances"] = {distance: len(rivals) for distance, rivals in ranked.items()}
    for name, value in (("prefix", prefix), ("hold-cipher", hold), ("answers", answers)):
        save(path / f"{name}.json.gz", value)


def predict_groups(path, inventory, seed):
    predict(path, inventory, seed)
    prefix_path = path / "prefix.json.gz"
    union_path = path / "forecast.sealed.json.gz"
    fitted_path = path / "fitted.sealed.json.gz"
    prefix, union = load(prefix_path), load(union_path)
    assert union["fit"] == file_pin(fitted_path)
    answer_free = {}
    for mode in MODES:
        predictions = union["forecasts"][mode]["members"]
        answer_free[mode] = {}
        for arm, members in prefix["groups"].items():
            def combine(excluded):
                return consensus(
                    [predictions[i] for i in members if predictions[i] is not None and i != excluded],
                    model.HOLD, len(model.NAMES),
                )

            answer_free[mode][arm] = {
                "present": combine(None),
                "leave_one_out": {str(i): combine(i) for i in members},
            }
    save(path / "groups.sealed.json.gz", {"union_pin": file_pin(union_path), "forecasts": answer_free})


def score_groups(path, inventory, seed):
    alphabet, menu = model.ALPHABETS[inventory], action_menu(inventory)
    files = ("prefix", "hold-cipher", "fitted.sealed", "forecast.sealed", "groups.sealed", "answers")
    paths = {name: path / f"{name}.json.gz" for name in files}
    prefix, hold, fitted, union, sealed, answers = (load(paths[name]) for name in files)
    pins = {name: file_pin(file) for name, file in paths.items()}
    assert fitted["prefix"] == pins["prefix"] and union["fit"] == pins["fitted.sealed"]
    assert sealed["union_pin"] == pins["forecast.sealed"] and union["hold"] == pins["hold-cipher"]
    truth = answers["truth_index"]
    expected = [row[model.CRIB:model.CRIB + model.HOLD] for row in answers["bodies"]]
    plant = menu.index(tuple(answers["schedule"]))
    for row, observed, extra in zip(encode(answers["bodies"], alphabet), prefix["wire"], hold["wire"]):
        assert oracle.trace(row[:32], answers["deck"], menu[plant])[0] == observed + extra
    arms = {}
    for arm, members in prefix["groups"].items():
        arms[arm] = {}
        labels = answers["labelled_" + arm]
        assert Counter(labels.values()) == {"truth": 1, "terminal": 15, "rival": 16}
        distances = {
            i: sum(a != b for row, correct in zip(prefix["bank"][i], prefix["bank"][truth])
                   for a, b in zip(row, correct))
            for i in members if labels[str(i)] == "terminal"
        }
        if arm == "closest":
            smallest = [
                int(distance) for distance, count in sorted(
                    answers["available_distances"].items(), key=lambda item: int(item[0])
                ) for _ in range(min(count, 15))
            ][:15]
            assert sorted(distances.values()) == smallest
        for mode in MODES:
            fit_lists = fitted["fits"][mode]
            assert plant in fit_lists[truth]
            legal = [i for i in members if fit_lists[i]]
            removed = [i for i in legal if i != truth]
            forecasts = sealed["forecasts"][mode][arm]
            present = grade(forecasts["present"], expected, alphabet)
            assert present["errors"] == 0
            arms[arm][mode] = {
                "sole_true": legal == [truth], "absent_singleton": len(removed) == 1,
                "absent_count": len(removed), "present": present,
                "absent": grade(forecasts["leave_one_out"][str(truth)], expected, alphabet),
                "legal": [{
                    "member": i, "label": labels[str(i)], "distance": distances.get(i),
                    "schedules": len(fit_lists[i]), "at_planted_schedule": plant in fit_lists[i],
                } for i in legal],
            }
        arms[arm]["terminal_distances"] = dict(Counter(distances.values()))
    return {
        "seed": seed, "inventory": inventory, "union": len(prefix["bank"]), "arms": arms,
        "menu": len(menu), "replays": fitted["replays"], "pins": pins,
    }


OPERATIONS = {
    "prepare": build, "fit": fit, "predict": predict_groups, "score": score_groups,
}


def run(directory):
    packets = [(inv, seed) for inv, seeds in SEEDS.items() for seed in seeds]
    rows = []
    for stage in STAGES:
        for inventory, seed in packets:
            path = packet_path(directory, inventory, seed)
            if (path / "cap.json").exists() or (path / f"{stage}.time.json").exists():
                continue
            command = [sys.executable, "-B", __file__, "--packet", stage, inventory, str(seed)]
            completed = subprocess.run(command)
            if completed.returncode in (124, -signal.SIGXCPU):
                save(path / "cap.json", {"stage": stage})
                print(inventory, seed, stage, "CPU cap", flush=True)
            else:
                completed.check_returncode()
                stat = load(path / f"{stage}.time.json")
                print(inventory, seed, stage, f"{stat['cpu_seconds']:.3f} CPU s", flush=True)
    for inventory, seed in packets:
        path = packet_path(directory, inventory, seed)
        if (path / "cap.json").exists():
            rows.append({"inventory": inventory, "seed": seed, "cap": load(path / "cap.json")})
        else:
            scores = load(path / "score.score.json")
            scores["stages"] = {stage: load(path / f"{stage}.time.json") for stage in STAGES}
            rows.append(scores)
    totals = {}
    for inventory in SEEDS:
        totals[inventory] = {}
        for arm in ARMS:
            totals[inventory][arm] = {}
            for mode in MODES:
                count = Counter()
                for row in rows:
                    if row["inventory"] != inventory:
                        continue
                    if "cap" in row:
                        count["capped"] += 1
                        continue
                    stats = row["arms"][arm][mode]
                    count.update(
                        finished=1, sole_true=stats["sole_true"], absent_singleton=stats["absent_singleton"],
                        absent_any=stats["absent_count"] > 0, correct=stats["present"]["correct"],
                        errors=stats["present"]["errors"], forecasts=stats["present"]["qualifies"],
                        complete_panels=stats["present"]["complete_panels"], absent_errors=stats["absent"]["errors"],
                        wrong_members=stats["absent_count"],
                    )
                totals[inventory][arm][mode] = count
    qualifies = {}
    for arm in ARMS:
        qualifies[arm] = all(
            stat["finished"] == 12 and stat["sole_true"] >= 9 and stat["absent_singleton"] <= 1
            and stat["forecasts"] >= 8 for stat in (totals[inv][arm]["shared"] for inv in SEEDS)
        )
    save(RESULT / "closest.json", {
        "fixed_test_sha256": pin_note(
            "### Follow-up 4 — Put the closest natural rivals in fresh banks\n",
            "\n<!-- End of Follow-up 4 protocol. -->",
        ),
        "code": file_pin(ROOT / "scripts/work/W240/closest.py"),
        "packets": rows, "totals": totals, "qualifies": qualifies,
    })
    print(json.dumps({"qualifies": qualifies, "totals": totals}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet", nargs=3)
    args = parser.parse_args()
    directory = BULK / "closest"
    directory.mkdir(exist_ok=True)
    if args.packet:
        stage, inventory, seed_text = args.packet
        seed = int(seed_text)
        assert seed in SEEDS[inventory]
        path = packet_path(directory, inventory, seed)
        path.mkdir(exist_ok=True)
        try:
            bounded(path, stage, lambda: OPERATIONS[stage](path, inventory, seed) or {}, CAP)
        except CpuCap:
            sys.exit(124)
    else:
        run(directory)


if __name__ == "__main__":
    main()
