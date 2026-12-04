#!/usr/bin/env python3
"""Check common versus separate resets on the full hard prose-bank union."""

import argparse
import signal
import subprocess
import sys
from collections import Counter
from pathlib import Path

import audit
from late_banks import SEEDS, path_for
from prose import ALPHABET, WIDTH, model
from study_prose import HOLD, READERS, RESULT, SIZE, bounded, engine, grade, menu, protocol_pin

from run import file_pin, load, save
from study import CpuCap


def collect_union(path, prefix, truth):
    bank = [tuple(row) for row in prefix["bank"]]
    groups = {name: list(entries) for name, entries in prefix["groups"].items()}
    extra = load(path / "late.library.sealed.json.gz")
    ranks = {rows: i for i, rows in enumerate(bank)}
    exhaustive = []
    for record in extra["wrong"]:
        candidate = list(bank[truth])
        for (panel, boundary), tail in zip(extra["panels"], record["tails"]):
            candidate[panel] = candidate[panel][:boundary] + tail
        key = tuple(candidate)
        if key not in ranks:
            ranks[key] = len(bank)
            bank.append(key)
        exhaustive.append(ranks[key])
    groups["full_late_witnesses"] = [truth, *exhaustive]
    return bank, groups


def partition(row):
    seen = {}
    return [seen.setdefault(glyph, i) for i, glyph in enumerate(row)]


def packet(path, seed):
    prefix_path = path / "prefix.json.gz"
    fitted_path = path / "fit.sealed.json.gz"
    prefix, fitted = load(prefix_path), load(fitted_path)
    assert fitted["prefix"] == file_pin(prefix_path)
    answers = load(path / "answers.json.gz")
    truth = answers["truth"]
    bank, groups = collect_union(path, prefix, truth)
    encoded = [engine.encode(row, ALPHABET) for row in bank]
    plant = answers["wire"]
    reset, changes = audit.anchored(seed, plant, SIZE, model.FORKS)
    schedule = answers["schedule"]
    model.check_tree(reset)
    for plain, anchor, original, mapping in zip(engine.encode(answers["bodies"], ALPHABET), reset, plant, changes):
        assert partition(anchor) == partition(original)
        assert sorted(mapping) == list(range(SIZE))
        assert audit.reencrypt(plain, [mapping[g] for g in answers["deck"]], schedule) == anchor
    results, replays = {}, {}
    for name, wire in (("planted", plant), ("anchored", reset)):
        disclosed = [row[:WIDTH] for row in wire]
        results[name] = engine.census(encoded, disclosed, menu(), SIZE, READERS)
        replays[name] = engine.binding_replays(encoded, disclosed, menu(), results[name], SIZE, READERS)
    assert results["planted"]["shared"][:len(prefix["bank"])] == fitted["matches"]
    assert results["anchored"]["separate"] == results["planted"]["separate"]
    output = {}
    for name, members in groups.items():
        shared = [i for i in members if results["planted"]["shared"][i]]
        separate = [i for i in members if results["planted"]["separate"][i]]
        control = [i for i in members if results["anchored"]["shared"][i]]
        assert truth in shared and set(shared) <= set(separate)
        output[name] = {
            "wrong_original_shared": len(shared) - 1,
            "wrong_original_separate": len(separate) - 1,
            "wrong_rejected_by_common_reset": len(separate) - len(shared),
            "anchored_members": len(control),
            "anchored_sole": len(control) == 1,
        }
    seal = path / "hard_reset.sealed.json.gz"
    save(seal, {"training": file_pin(fitted_path), "matches": results})
    extra = [row[WIDTH:WIDTH + HOLD] for row in reset]
    actual = [row[WIDTH:WIDTH + HOLD] for row in answers["bodies"]]
    for name, members in groups.items():
        if not output[name]["anchored_members"]:
            continue
        indices = set(members)
        selected = {
            "shared": [row if i in indices else [] for i, row in enumerate(results["anchored"]["shared"])],
            "separate": [[] for _ in bank],
        }
        predictions = engine.forecast_bank(
            encoded, [row[:WIDTH] for row in reset], extra, menu(), selected, SIZE, READERS
        )["shared"]
        output[name]["anchored_forecast"] = grade(predictions["present"], actual, ALPHABET)
    save(path / "hard_reset.score.json", {
        "seed": seed, "menu": len(menu()), "union_members": len(bank), "groups": output,
        "replays": replays, "seal": file_pin(seal),
        "changed_glyphs": sum(a != b for row, control in zip(plant, reset) for a, b in zip(row, control)),
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, choices=SEEDS)
    args = parser.parse_args()
    if args.seed is not None:
        path = path_for(args.seed)
        try:
            bounded(path, "hard_reset", 60, lambda: packet(path, args.seed))
        except CpuCap:
            sys.exit(124)
        return
    rows, totals = [], {}
    for seed in SEEDS:
        path = path_for(seed)
        if not (path / "late.library.time.json").is_file():
            rows.append({"seed": seed, "unknown": "late library unavailable"})
            continue
        child = subprocess.run([sys.executable, "-B", __file__, "--seed", str(seed)])
        if child.returncode in (124, -signal.SIGXCPU):
            rows.append({"seed": seed, "unknown": "60 CPU second cap"})
            print(seed, "cap", flush=True)
            continue
        child.check_returncode()
        row = load(path / "hard_reset.score.json")
        row["time"] = load(path / "hard_reset.time.json")
        rows.append(row)
        for group, metrics in row["groups"].items():
            aggregate = totals.setdefault(group, Counter())
            aggregate.update({key: value for key, value in metrics.items() if isinstance(value, int)})
            aggregate["complete"] += 1
        print(seed, sum(x["anchored_members"] for x in row["groups"].values()),
              row["groups"]["late_closest"]["wrong_rejected_by_common_reset"], flush=True)
    save(RESULT / "hard_reset.json", {
        "rows": rows, "totals": totals, "script": file_pin(Path(__file__)),
        "protocol": protocol_pin(
            "### Follow-up 12 — Repeat the matched deck control on the hard banks\n", "\n## Results\n"
        ),
    })
    print("hard reset", totals, flush=True)


if __name__ == "__main__":
    main()
