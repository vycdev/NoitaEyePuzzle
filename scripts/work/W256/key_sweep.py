#!/usr/bin/env python3
"""Measure exact training alias rates over the full planting-schedule population."""

import argparse
import ctypes
import itertools
import signal
import subprocess
import sys
import time
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

from late_banks import ARMS, path_for
from prose import ALPHABET, WIDTH, stream
from study_prose import BULK, READERS, RESULT, SIZE, bounded, engine, menu, protocol_pin
import oracle
from run import file_pin, load, save
from study import CpuCap


SEEDS = range(256100, 256116)
CAP = 180.0


@lru_cache(maxsize=1)
def native():
    fn = ctypes.CDLL(str(BULK / "profiles.so")).profiles
    fn.argtypes = [ctypes.c_char_p] * 3 + [ctypes.c_int] * 6
    fn.restype = None
    return fn


def profiles(rows, settings, size, readers, audit):
    panels, width = len(rows), len(rows[0])
    assert 0 < panels * width < 255
    assert all(len(row) == width for row in rows)
    buffer = ctypes.create_string_buffer(panels * width * len(settings))
    native()(engine.flatten(rows), engine.flatten(settings), buffer, size, readers,
             panels, width, len(settings), audit)
    raw = buffer.raw
    return (raw[i:i + panels * width] for i in range(0, len(raw), panels * width))


def indexes(rows, settings, size, readers):
    results = []
    for audit in range(2):
        groups = defaultdict(list)
        for setting, signature in enumerate(profiles(rows, settings, size, readers, audit)):
            groups[signature].append(setting)
        results.append(groups)
    return results


def matching(rows, settings, size, readers, reference):
    results = []
    for audit in range(2):
        matches = {}
        for candidate, signature in enumerate(profiles(rows, settings, size, readers, audit)):
            plants = reference[audit].get(signature)
            if plants is not None:
                for plant in plants:
                    matches.setdefault(plant, []).append(candidate)
        results.append(matches)
    assert results[0] == results[1]
    return results[0]


def full_replay(planted, alternate, settings, size, pairs):
    reference, trial = (planted, alternate)
    base = list(range(size))

    @lru_cache(maxsize=4096)
    def observed(index):
        return [oracle.trace(row, base, settings[index])[0] for row in reference]

    @lru_cache(maxsize=4096)
    def slots(index):
        return tuple(itertools.chain.from_iterable(
            oracle.trace(row, base, settings[index])[0] for row in trial
        ))

    count, witness = 0, None
    for planted_index, candidates in pairs.items():
        wire = observed(planted_index)
        expected = tuple(itertools.chain.from_iterable(wire))
        for candidate_index in candidates:
            traced = slots(candidate_index)
            bindings = dict(zip(traced, expected))
            assert len(bindings) == len(set(bindings.values())) and len(bindings) == len(set(expected))
            free = iter(sorted(set(base) - set(bindings.values())))
            deck = [bindings[p] if p in bindings else next(free) for p in base]
            assert [deck[slot] for slot in traced] == list(expected)
            # Slot relabeling commutes with every fixed rank move. Check the
            # actual physical ciphertext on the completed deck on every hit.
            assert [oracle.trace(row, deck, settings[candidate_index])[0] for row in trial] == wire
            count += 1
            if witness is None:
                witness = {"plant": planted_index, "candidate": candidate_index, "deck": deck}
    return count, witness


def tiny():
    counts = Counter()
    size, readers = 5, 3
    settings = oracle.menu(size, readers)
    complete_keys = list(itertools.permutations(range(size)))
    for seed in range(256900, 256916):
        rng = stream(seed, "sweep-tiny")
        stem = tuple(rng.randrange(readers) for _ in range(2))
        plain = [stem + (p, rng.randrange(readers), rng.randrange(readers)) for p in range(readers)]
        reference = indexes(plain, settings, size, readers)
        for left_edit, right_edit in itertools.product(range(readers), repeat=2):
            rows = plain.copy()
            rows[0] = rows[0][:-1] + (left_edit,)
            rows[1] = rows[1][:-1] + (right_edit,)
            screened = matching(rows, settings, size, readers, reference)
            expected = {}
            for planted_index, plant in enumerate(settings):
                wire = [oracle.trace(row, range(size), plant)[0] for row in plain]
                for i, setting in enumerate(settings):
                    valid = False
                    for deck in complete_keys:
                        agrees = all(
                            oracle.trace(row, deck, setting)[0] == shown
                            for row, shown in zip(rows, wire)
                        )
                        valid = valid or agrees
                        counts["complete_deck_trials"] += 1
                    if valid:
                        expected.setdefault(planted_index, []).append(i)
            assert screened == expected
            checked, _ = full_replay(plain, rows, settings, size, screened)
            counts["replays"] += checked
            counts["bank_entries"] += 1
        counts["packets"] += 1
    return counts


def one_edit(truth, entry, panel):
    return truth[:panel] + (entry[panel],) + truth[panel + 1:]


def sweep(path, seed):
    prefix_path, fitted_path = path / "prefix.json.gz", path / "fit.sealed.json.gz"
    prefix, fitted = load(prefix_path), load(fitted_path)
    answers = load(path / "answers.json.gz")
    assert fitted["prefix"] == file_pin(prefix_path)
    truth = answers["truth"]
    settings = menu()
    planted_menu_index = settings.index(tuple(answers["schedule"]))
    encoded = [engine.encode(row, ALPHABET) for row in prefix["bank"]]
    reference = indexes(encoded[truth], settings, SIZE, READERS)
    counts, alias_records, isolation = Counter(), {}, {}
    histogram_by_arm = {}
    wrong = {i: {} for i in range(len(settings))}
    for index, variant in enumerate(encoded):
        matches = matching(variant, settings, SIZE, READERS, reference)
        counts["candidate_schedule_profiles"] += len(settings)
        assert matches.get(planted_menu_index, []) == fitted["matches"][index]
        if index == truth or not matches:
            continue
        physical, example = full_replay(encoded[truth], variant, settings, SIZE, matches)
        counts["physical_replays"] += physical
        counts["same_schedule_aliases"] += sum(plant in retained for plant, retained in matches.items())
        counts["cross_schedule_aliases"] += sum(map(len, matches.values())) - sum(
            plant in retained for plant, retained in matches.items()
        )
        for plant, retained in matches.items():
            wrong[plant][index] = retained
        alias_records[index] = {"plant_schedules": len(matches), "setting_pairs": physical, "example": example}

        edited = [p for p, (a, b) in enumerate(zip(variant, encoded[truth])) if a != b]
        if len(edited) != 2 or index in {i for i, _, _ in answers["rivals"]}:
            continue
        halves = [one_edit(encoded[truth], variant, panel) for panel in edited]
        isolated = []
        for half in halves:
            if half not in isolation:
                isolation[half] = matching(half, settings, SIZE, READERS, reference)
                counts["isolated_schedule_profiles"] += len(settings)
            isolated.append(isolation[half])
        compensated = sorted(set(matches) - set(isolated[0]) - set(isolated[1]))
        counts["compensated_candidate_plant_memberships"] += len(compensated)
        alias_records[index]["compensated_plant_schedules"] = len(compensated)
        if compensated:
            plant = compensated[0]
            _, evidence = full_replay(encoded[truth], variant, settings, SIZE, {plant: matches[plant][:1]})
            alias_records[index]["compensated_example"] = {
                "sites": edited, "rows": [prefix["bank"][index][i] for i in edited],
                "original": [prefix["bank"][truth][i] for i in edited],
                **evidence,
            }
    for arm in ARMS:
        members = set(prefix["groups"][arm]) - {truth}
        histogram = Counter(len(members & admitted.keys()) for admitted in wrong.values())
        assert sum(histogram.values()) == len(settings)
        histogram_by_arm[arm] = histogram
    witnesses = path / "sweep.sealed.json.gz"
    save(witnesses, {
        "prefix": file_pin(prefix_path), "training": file_pin(fitted_path),
        "wrong_by_plant_schedule": wrong,
    })
    save(path / "sweep.score.json", {
        "seed": seed, "plant_menu_index": planted_menu_index, "schedules": len(settings),
        "distinct_true_profiles": [len(group) for group in reference],
        "wrong_histograms": histogram_by_arm, "alias_records": alias_records,
        "counts": counts, "seal": file_pin(witnesses),
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, choices=SEEDS)
    args = parser.parse_args()
    if args.seed is not None:
        try:
            path = path_for(args.seed)
            bounded(path, "sweep", CAP, lambda: sweep(path, args.seed))
        except CpuCap:
            sys.exit(124)
        return
    began = time.process_time()
    counts = tiny()
    tiny_path = RESULT / "sweep_tiny.json"
    if tiny_path.exists():
        assert counts == load(tiny_path)["counts"]
    else:
        save(tiny_path, {"counts": counts, "cpu_seconds": time.process_time() - began})
    rows = []
    for seed in SEEDS:
        path = path_for(seed)
        if not (path / "score.json").is_file() or not (path / "score.time.json").is_file():
            rows.append({"seed": seed, "unknown": "fresh paired bank unavailable"})
            continue
        child = subprocess.run([sys.executable, "-B", __file__, "--seed", str(seed)])
        if child.returncode in (124, -signal.SIGXCPU):
            rows.append({"seed": seed, "unknown": "CPU cap"})
            print(seed, "cap", flush=True)
            continue
        child.check_returncode()
        row = load(path / "sweep.score.json")
        row["time"] = load(path / "sweep.time.json")
        rows.append(row)
        print(seed, row["wrong_histograms"], flush=True)
    save(RESULT / "sweep.json", {
        "rows": rows,
        "protocol": protocol_pin(
            "### Follow-up 4 — Census every legal planting schedule on fixed banks\n", "\n## Results\n"
        ),
        "files": {p.name: file_pin(p) for p in (Path(__file__), Path(__file__).with_name("profiles.c"))},
    })


if __name__ == "__main__":
    main()
