#!/usr/bin/env python3
"""Exhaust every late replacement pair in the fresh matched packets."""

import argparse
import math
import signal
import subprocess
import sys
from collections import Counter
from pathlib import Path

from late_banks import SEEDS, path_for
from library_pairs import common_settings, distance, hypergeom, joined
from prose import ALPHABET, WIDTH, pools
from study_prose import READERS, RESULT, SIZE, bounded, engine, menu, protocol_pin

from run import file_pin, load, save
from study import CpuCap


def scan(path, seed):
    prefix_path, fitted_path = path / "prefix.json.gz", path / "fit.sealed.json.gz"
    prefix, fitted = load(prefix_path), load(fitted_path)
    assert fitted["prefix"] == file_pin(prefix_path)
    answers = load(path / "answers.json.gz")
    truth_index = answers["truth"]
    truth = prefix["bank"][truth_index]
    early, _, _, _ = pools()
    edits = answers["pair_branches"][1]
    stems = [truth[panel][:boundary] for panel, boundary in edits]
    originals = tuple(truth[panel][boundary:] for panel, boundary in edits)
    libraries = []
    for stem, original in zip(stems, originals):
        tails, _, _ = early.tails(stem, original)
        libraries.append(set(tails))
    local = [sorted(rows | {planted}) for rows, planted in zip(libraries, originals)]
    crib, wire = engine.encode(truth, ALPHABET), prefix["wire"]
    fixed, base = common_settings(crib, wire, menu(), SIZE, READERS, edits)
    admitted, counts = joined(crib, wire, menu(), SIZE, ALPHABET, edits, local, base)
    matches = fitted["matches"]
    assert admitted[originals] == matches[truth_index]
    for arm in ("late_uniform", "late_closest"):
        for member, pair, _ in answers["selected"][arm]:
            assert admitted.get(tuple(pair), []) == matches[member]

    late_panels = {i for i, _ in edits}
    duplicates = set()
    for i, _, _ in answers["rivals"]:
        rival = prefix["bank"][i]
        if any(a != b for panel, (a, b) in enumerate(zip(rival, truth)) if panel not in late_panels):
            continue
        if any(rival[panel][:boundary] != stem for (panel, boundary), stem in zip(edits, stems)):
            continue
        pair = tuple(rival[panel][boundary:] for panel, boundary in edits)
        if all(tail in library for tail, library in zip(pair, libraries)):
            duplicates.add(pair)
            assert matches[i] == admitted.get(pair, [])

    wrong, isolated, compensated = [], [], []
    for pair, settings in sorted(admitted.items()):
        changed = sum(actual != trial for actual, trial in zip(originals, pair))
        if not changed:
            continue
        record = {"tails": pair, "settings": settings,
                  "distance": sum(distance(x, y) for x, y in zip(pair, originals))}
        if changed == 1:
            isolated.append(record)
        else:
            wrong.append(record)
            if (pair[0], originals[1]) not in admitted and (originals[0], pair[1]) not in admitted:
                compensated.append(record)
    held_rivals = sum(bool(matches[i]) for i, _, _ in answers["rivals"])
    legal_redraw = len(wrong) - sum(tuple(row["tails"]) in duplicates for row in wrong)
    pop = math.prod(map(len, libraries))
    save(path / "late.library.sealed.json.gz", {
        "prefix": file_pin(prefix_path), "training": file_pin(fitted_path),
        "panels": edits, "originals": originals, "wrong": wrong, "isolated": isolated,
        "compensated": compensated, "rival_duplicates": sorted(duplicates),
    })
    save(path / "late.library.score.json", {
        "seed": seed, "frontiers": [fixed, len(base)], "population": pop,
        "legal_wrong": len(wrong), "isolated": len(isolated), "compensated": len(compensated),
        "compensated_examples": compensated[:2], "duplicates": len(duplicates),
        "wrong_distance_histogram": dict(Counter(row["distance"] for row in wrong)),
        "counts": counts, "rivals": held_rivals,
        "redraw_population": pop - len(duplicates), "redraw_legal": legal_redraw,
        "redraw": hypergeom(pop - len(duplicates), legal_redraw, held_rivals),
        "seal": file_pin(path / "late.library.sealed.json.gz"),
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, choices=SEEDS)
    args = parser.parse_args()
    if args.seed is not None:
        path = path_for(args.seed)
        try:
            bounded(path, "late.library", 45, lambda: scan(path, args.seed))
        except CpuCap:
            sys.exit(124)
        return
    rows = []
    for seed in SEEDS:
        path = path_for(seed)
        if not (path / "score.time.json").is_file():
            rows.append({"seed": seed, "unknown": "late bank unavailable"})
            continue
        child = subprocess.run([sys.executable, "-B", __file__, "--seed", str(seed)])
        if child.returncode in (124, -signal.SIGXCPU):
            rows.append({"seed": seed, "unknown": "45 CPU second cap"})
            print(seed, "cap", flush=True)
            continue
        child.check_returncode()
        row = load(path / "late.library.score.json")
        row["time"] = load(path / "late.library.time.json")
        rows.append(row)
        print(seed, row["legal_wrong"], row["isolated"], row["compensated"], flush=True)
    save(RESULT / "late_library.json", {
        "rows": rows,
        "script": file_pin(Path(__file__)),
        "protocol": protocol_pin(
            "### Follow-up 7 — Exhaust the fresh late-pair libraries\n", "\n## Results\n"
        ),
    })


if __name__ == "__main__":
    main()
