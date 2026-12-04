#!/usr/bin/env python3
"""Check longer ciphertext horizons and supplied-deck completion on late aliases."""

import argparse
import signal
import subprocess
import sys
from collections import Counter
from pathlib import Path

from continuations import NODE_CAP, full_unchanged_suffix, status_for, with_named_key
from late_banks import path_for
from prose import ALPHABET, WIDTH
from study_prose import BULK, HOLD, READERS, RESULT, SIZE, bounded, engine, menu, protocol_pin
from veto_all import setting_result, verify_witness

import audit
import exact
from run import file_pin, load, save
from study import CpuCap


LEVELS = (40, 64, "full")
WORK = BULK / "longer"
CAP = 90.0


def prepare(seed, path):
    source = path_for(seed)
    library_path, veto_path = source / "late.library.sealed.json.gz", source / "veto.sealed.json.gz"
    library, veto = load(library_path), load(veto_path)
    assert veto["late_library"] == file_pin(library_path)
    answers = load(source / "answers.json.gz")
    prefix = load(source / "prefix.json.gz")
    truth = prefix["bank"][answers["truth"]]
    tasks = []
    for record in veto["records"]:
        rows = truth.copy()
        for (i, boundary), tail in zip(library["panels"], record["tails"]):
            rows[i] = rows[i][:boundary] + tail
        tasks.append({"rows": rows, **record})
    save(path / "cipher.json.gz", {
        "wire": answers["wire"], "targets": tasks, "veto": file_pin(veto_path),
    })
    save(path / "evaluation.json.gz", {"bodies": answers["bodies"], "deck": answers["deck"],
                                       "schedule": answers["schedule"]})


def seek(crib, wire, setting, initial):
    dead = initial["state"] == "infeasible"
    known = initial.get("witness")
    decks = [known["deck"]] if known else []
    output = {}
    early = [row[:WIDTH] for row in wire]
    for level in LEVELS:
        if dead:
            output[str(level)] = {"state": "infeasible", "route": "inherited"}
            continue
        selected = wire if level == "full" else [row[:level] for row in wire]
        later = [row[WIDTH:] for row in selected]
        old = next((w for deck in decks if (w := with_named_key(crib, later, setting, deck)) is not None), None)
        if old is not None:
            verify_witness(old, crib, selected, setting)
            result = {"state": "feasible", "route": "reused-deck", "witness": old}
        else:
            result = setting_result(crib, early, later, selected, setting)
        if result.get("witness") and result["witness"]["deck"] not in decks:
            decks.append(result["witness"]["deck"])
        output[str(level)] = result
        dead = result["state"] == "infeasible"
    return output


def search(path):
    cipher = path / "cipher.json.gz"
    data = load(cipher)
    output = []
    for record in data["targets"]:
        crib = engine.encode(record["rows"], ALPHABET)
        resolutions = {
            i: seek(crib, data["wire"], menu()[int(i)], preceding)
            for i, preceding in record["settings"].items()
        }
        output.append(resolutions)
    save(path / "longer.sealed.json.gz", {"cipher": file_pin(cipher), "resolutions": output})


def nearest_completion(crib, wire, setting, planted_deck):
    bindings = engine.checked_bindings(crib, wire, setting, SIZE, READERS)
    by_slot = {slot: glyph for slot, glyph, _ in bindings}
    used = set(by_slot.values())
    for slot, glyph in enumerate(planted_deck):
        if slot not in by_slot and glyph not in used:
            by_slot[slot] = glyph
            used.add(glyph)
    remaining = iter(sorted(set(range(SIZE)) - used))
    deck = [by_slot[slot] if slot in by_slot else next(remaining) for slot in range(SIZE)]
    assert sorted(deck) == list(range(SIZE))
    assert all(audit.reencrypt(row, deck, setting) == expected for row, expected in zip(crib, wire))
    return deck


def different_chars(crib, witness, truth):
    return sum(a != b for prefix, extra, target in zip(crib, witness["plaintext"], truth)
               for a, b in zip(list(prefix) + extra, target))


def score(path):
    cipher, sealed_path = path / "cipher.json.gz", path / "longer.sealed.json.gz"
    data, sealed = load(cipher), load(sealed_path)
    assert sealed["cipher"] == file_pin(cipher)
    info = load(path / "evaluation.json.gz")
    truth = engine.encode(info["bodies"], ALPHABET)
    wire = data["wire"]
    prefix, withheld = [row[:WIDTH] for row in wire], [row[WIDTH:] for row in wire]
    assert all(audit.reencrypt(row, info["deck"], info["schedule"]) == expected for row, expected in zip(truth, wire))
    counts, records = Counter(), []
    for candidate, verdicts in zip(data["targets"], sealed["resolutions"]):
        crib = engine.encode(candidate["rows"], ALPHABET)
        unchanged, assisted = {}, {}
        for i, resolutions in verdicts.items():
            setting = menu()[int(i)]
            suffix = full_unchanged_suffix(crib, truth, wire, setting)
            unchanged[i] = suffix
            counts["fixed_suffix_checks"] += 1
            if suffix["feasible"]:
                assert all(row["state"] != "infeasible" for row in resolutions.values())
                counts["full_unchanged_suffix"] += 1
            full_state = resolutions["full"]
            if full_state["state"] == "feasible":
                witness = full_state["witness"]
                counts["full_unassisted"] += 1
                counts[f"unassisted_changes_{different_chars(crib, witness, truth)}"] += 1
            if full_state["state"] != "unknown":
                continue

            decks = [("training", nearest_completion(crib, prefix, setting, info["deck"]))]
            base_witness = candidate["settings"][i].get("witness")
            if base_witness is not None:
                rows = [list(head) + extra for head, extra in zip(crib, base_witness["plaintext"])]
                hold_prefix = [row[:WIDTH + HOLD] for row in wire]
                conditioned = nearest_completion(rows, hold_prefix, setting, info["deck"])
                if conditioned != decks[0][1]:
                    decks.append(("32-cell", conditioned))
            checks = []
            for source, deck in decks:
                witness = with_named_key(crib, withheld, setting, deck)
                record = {
                    "source": source, "changes_to_deck": sum(a != b for a, b in zip(deck, info["deck"])),
                    "full": witness is not None,
                }
                counts["assisted_checks"] += 1
                if witness is not None:
                    verify_witness(witness, crib, wire, setting)
                    record["different_characters"] = different_chars(crib, witness, truth)
                    record["witness"] = witness
                    counts["assisted_full"] += 1
                checks.append(record)
            assisted[i] = checks

        verdict = {
            str(level): status_for([row[str(level)]["state"] for row in verdicts.values()])
            for level in LEVELS
        }
        for level, state in verdict.items():
            counts[f"all_{level}_{state}"] += 1
            if candidate["status"] != "infeasible":
                counts[f"carried_{level}_{state}"] += 1
        records.append({"tails": candidate["tails"], "horizon": verdict, "unchanged": unchanged, "assisted": assisted})
    save(path / "score.details.json.gz", records)
    save(path / "score.json", {"counts": counts, "details": file_pin(path / "score.details.json.gz"),
                              "blind_queries": file_pin(sealed_path)})


def worker(stage, seed):
    child = subprocess.run([sys.executable, "-B", __file__, stage, "--seed", str(seed)])
    path = WORK / str(seed)
    if child.returncode in (124, -signal.SIGXCPU):
        save(path / "cap.json", {"stage": stage, "budget": CAP})
        print(seed, stage, "cap", flush=True)
    else:
        child.check_returncode()
        print(seed, stage, f'{load(path / (stage + ".time.json"))["cpu_seconds"]:.3f}', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "search", "score"))
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    exact.NODE_CAP = NODE_CAP
    if args.seed is not None:
        path = WORK / str(args.seed)
        previous = load(path / "search.time.json")["cpu_seconds"] if args.stage == "score" else 0
        operation = search if args.stage == "search" else score
        try:
            bounded(path, args.stage, CAP - previous, lambda: operation(path))
        except CpuCap:
            sys.exit(124)
        return
    sources = [row["seed"] for row in load(RESULT / "veto_all.json")["rows"] if "counts" in row]
    WORK.mkdir(exist_ok=True)
    for seed in sources:
        path = WORK / str(seed)
        path.mkdir(exist_ok=True)
        if not (path / "cipher.json.gz").is_file():
            prepare(seed, path)
    for stage in ("search", "score"):
        for seed in sources:
            path = WORK / str(seed)
            if not any((path / name).exists() for name in ("cap.json", f"{stage}.time.json")):
                worker(stage, seed)
    rows, totals = [], Counter()
    for seed in sources:
        path = WORK / str(seed)
        if (path / "cap.json").exists():
            rows.append({"seed": seed, "unknown": load(path / "cap.json")})
            continue
        result = load(path / "score.json")
        totals.update(result["counts"])
        rows.append({"seed": seed, **result, "time": {stage: load(path / f"{stage}.time.json")
                                                       for stage in ("search", "score")}})
    save(RESULT / "longer_horizons.json", {
        "counts": totals, "rows": rows, "script": file_pin(Path(__file__)),
        "protocol": protocol_pin(
            "### Follow-up 11 — Check the remaining legal alternatives at longer horizons\n", "\n## Results\n"
        ),
    })
    print("longer", totals, flush=True)


if __name__ == "__main__":
    main()
