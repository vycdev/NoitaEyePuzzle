#!/usr/bin/env python3
"""Fresh matched banks with first-pair and short late-pair replacements."""

import argparse
import itertools
import math
import signal
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import audit
from closest_pairs import closest
from prose import ALPHABET, CLIPPED, TREE_ORDER, WIDTH, model, pools, replace, rival_trees, source, stream
from study_prose import (
    BULK, HOLD, READERS, RESULT, SIZE, bounded, engine, grade, menu, protocol_pin,
)
from run import consensus, file_pin, load, save
from study import CpuCap
from stress import verify_origins


SEEDS = range(256100, 256196)
ARMS = ("first_uniform", "late_uniform", "late_closest")
STAGES = ("prepare", "fit", "forecast", "score")
CAP = 75.0


def path_for(seed):
    return BULK / "late" / str(seed)


def pair_rank(branches):
    remaining = [WIDTH - row[1] for row in branches]
    return sum(remaining), tuple(TREE_ORDER.index(row[0]) for row in branches)


def supported_pair(pair):
    return len(pair) == 2 and math.prod(len(row[2]) for row in pair) >= 15


def choose_branches(available):
    order = [available[panel] for panel in TREE_ORDER if panel in available]
    first = order[:2]
    if not supported_pair(first):
        return None
    late = [row for row in order if row[0] in (6, 7, 8)]
    alternatives = [pair for pair in itertools.combinations(late, 2)
                    if list(pair) != first and supported_pair(pair)]
    return (first, min(alternatives, key=pair_rank)) if alternatives else None


def uniform_pair(branches, rng):
    left, right = [sorted(branch[2]) for branch in branches]
    return [(left[i], right[j]) for i, j in [
        divmod(k, len(right)) for k in rng.sample(range(len(left) * len(right)), 15)
    ]]


def prepare(path, seed):
    early, late, verse, _ = pools()
    trees = stream(seed, "late-tree")
    first_rng = stream(seed, "late-first-uniform")
    paired_rng = stream(seed, "late-pair-uniform")
    prose_rng = stream(seed, "late-prose-rivals")
    verse_rng = stream(seed, "late-verse-rivals")
    missed = Counter()
    for attempt in range(1, 129):
        bodies, origins = source.tree(late, trees, model.LENGTHS)
        truth = tuple(row[:WIDTH] for row in bodies)
        available = {row[0]: row for row in source.libraries(early, truth)}
        pair = choose_branches(available)
        if pair is None:
            missed["boundary_support"] += 1
            continue
        first, late_pair = pair
        close_pairs, close_distances, _ = closest(truth, late_pair)
        libraries = (first, late_pair, late_pair)
        selected = (uniform_pair(first, first_rng), uniform_pair(late_pair, paired_rng), close_pairs)
        alternate_entries = [
            [replace(truth, branches, tails) for tails in pairs]
            for branches, pairs in zip(libraries, selected)
        ]
        seen = {truth, *itertools.chain.from_iterable(alternate_entries)}
        prose_rivals, prose_draws = rival_trees(early, "early_prose", prose_rng, seen)
        verse_rivals, verse_draws = rival_trees(verse, "verse", verse_rng, seen)
        if len(prose_rivals) == len(verse_rivals) == 8:
            break
        missed["rival_support"] += 1
    else:
        save(path / "unavailable.json", {"source_attempts": 128, "missed": missed})
        return

    rivals = prose_rivals + verse_rivals
    shared = [truth, *(row for row, _, _ in rivals)]
    precise_union = sorted(seen)
    stream(seed, "late-bank-order").shuffle(precise_union)
    inverse = {row: i for i, row in enumerate(precise_union)}
    common = [inverse[row] for row in shared]
    groups = {arm: sorted(common + [inverse[row] for row in entries])
              for arm, entries in zip(ARMS, alternate_entries)}
    assert all(len(group) == len(set(group)) == 32 for group in groups.values())
    for row in precise_union:
        model.check_tree(row, clipped=True)

    deck = list(range(SIZE))
    schedule = stream(seed, "late-schedule").choice(menu())
    stream(seed, "late-deck").shuffle(deck)
    a, b, depth = schedule
    reads = {p: (a * i + b) % SIZE for i, p in enumerate(ALPHABET)}
    wire = [model.encrypt(body, deck, depth, reads)[0] for body in bodies]
    model.check_tree(wire)
    save(path / "prefix.json.gz", {
        "bank": precise_union, "groups": groups, "wire": [row[:WIDTH] for row in wire],
    })
    save(path / "hold-cipher.json.gz", {"wire": [row[WIDTH:WIDTH + HOLD] for row in wire]})
    save(path / "answers.json.gz", {
        "source_attempts": attempt, "source_misses": missed, "rival_attempts": [prose_draws, verse_draws],
        "bodies": bodies, "origins": origins, "deck": deck, "schedule": schedule, "wire": wire,
        "pair_branches": [[(row[0], row[1]) for row in branches] for branches in pair],
        "selected": {arm: [
            (inverse[entry], tails, [item[2][tail] for item, tail in zip(branches, tails)])
            for entry, tails in zip(entries, pairs)
        ] for arm, entries, branches, pairs in zip(ARMS, alternate_entries, libraries, selected)},
        "truth": inverse[truth],
        "rivals": [(inverse[row], kind, segments) for row, kind, segments in rivals],
        "close_distances": close_distances,
    })


def fit(path, seed):
    prefix_path = path / "prefix.json.gz"
    prefix = load(prefix_path)
    bank = [engine.encode(row, ALPHABET) for row in prefix["bank"]]
    wire = prefix["wire"]
    fits = engine.census(bank, wire, menu(), SIZE, READERS)["shared"]
    audit_counts = engine.binding_replays(
        bank, wire, menu(), {"shared": fits, "separate": [[] for _ in bank]}, SIZE, READERS
    )
    save(path / "fit.sealed.json.gz", {"prefix": file_pin(prefix_path), "matches": fits, "replays": audit_counts})


def forecast(path, seed):
    prefix_path, fit_path = path / "prefix.json.gz", path / "fit.sealed.json.gz"
    prefix, fitted = load(prefix_path), load(fit_path)
    assert fitted["prefix"] == file_pin(prefix_path)
    hold_path = path / "hold-cipher.json.gz"
    extra = load(hold_path)["wire"]
    bank = [engine.encode(row, ALPHABET) for row in prefix["bank"]]
    matches = fitted["matches"]
    forecasts = engine.forecast_bank(
        bank, prefix["wire"], extra, menu(),
        {"shared": matches, "separate": [[] for _ in bank]}, SIZE, READERS
    )["shared"]["members"]

    def votes(group, except_for=None):
        return consensus(
            [forecasts[i] for i in group if i != except_for and forecasts[i] is not None],
            HOLD, len(model.NAMES),
        )

    save(path / "forecast.sealed.json.gz", {
        "fit": file_pin(fit_path), "hold": file_pin(hold_path),
        "groups": {
            name: {"present": votes(group), "omissions": {str(i): votes(group, i) for i in group}}
            for name, group in prefix["groups"].items()
        },
    })


def source_audit(prefix, truth_id, answers):
    early, late, verse, meta = pools()
    paragraphs = audit.independent_paragraphs()
    cut = meta["early_paragraphs"]
    assert paragraphs[:cut] == early.chunks and paragraphs[cut:] == late.chunks
    bodies = verify_origins(
        paragraphs, model.TREE, model.LENGTHS, answers["origins"], cut + 1, len(paragraphs)
    )
    assert bodies == answers["bodies"]
    truth = tuple(row[:WIDTH] for row in bodies)
    assert list(truth) == prefix["bank"][truth_id]
    assert len(answers["rivals"]) == 16
    for i, kind, origins in answers["rivals"]:
        available = early.chunks if kind == "early_prose" else verse.chunks
        assert verify_origins(available, model.TREE, CLIPPED, origins, 1, len(available)) == prefix["bank"][i]

    eligible = {}
    for panel in TREE_ORDER:
        start = model.FORKS[panel]
        row = truth[panel]
        boundary = next(
            (j for j in range(start + 1, WIDTH) if row[j - 1] == " " and row[j] != " "),
            None,
        )
        if boundary is None:
            continue
        options, width, count = audit.reconstruct_tail_library(early.chunks, row[:boundary], row[boundary:])
        if options:
            eligible[panel] = (panel, boundary, options, width, count)
    pair = choose_branches(eligible)
    assert [[[x[0], x[1]] for x in branch] for branch in pair] == answers["pair_branches"]
    first, late = pair
    common = {truth_id, *(i for i, _, _ in answers["rivals"])}
    for arm, branches in zip(ARMS, (first, late, late)):
        chosen = answers["selected"][arm]
        assert common | {i for i, _, _ in chosen} == set(prefix["groups"][arm])
        for i, tails, indices in chosen:
            assert replace(truth, branches, tails) == tuple(prefix["bank"][i])
            for branch, tail, origin in zip(branches, tails, indices):
                assert branch[2][tail] == tuple(origin)
    nearest, distances, _ = closest(truth, late)
    assert distances == answers["close_distances"]
    assert nearest == [tuple(tails) for _, tails, _ in answers["selected"]["late_closest"]]
    return bodies


def score(path, seed):
    prefix_path, fit_path = path / "prefix.json.gz", path / "fit.sealed.json.gz"
    forecast_path = path / "forecast.sealed.json.gz"
    prefix, fitted, forecasts = load(prefix_path), load(fit_path), load(forecast_path)
    hold_path = path / "hold-cipher.json.gz"
    assert fitted["prefix"] == file_pin(prefix_path) and forecasts["fit"] == file_pin(fit_path)
    assert forecasts["hold"] == file_pin(hold_path)
    answers = load(path / "answers.json.gz")
    truth = answers["truth"]
    bodies = source_audit(prefix, truth, answers)
    a, b, k = schedule = tuple(answers["schedule"])
    mirror = SIZE - a, SIZE - 1 - b, SIZE - 1 - k
    deck, wire = answers["deck"], answers["wire"]
    assert sorted(deck) == list(range(SIZE))
    assert prefix["wire"] == [row[:WIDTH] for row in wire]
    assert load(hold_path)["wire"] == [row[WIDTH:WIDTH + HOLD] for row in wire]
    for crib, row in zip(engine.encode(bodies, ALPHABET), wire):
        assert audit.reencrypt(crib, deck, schedule) == row
        assert audit.reencrypt(crib, deck[::-1], mirror) == row
    actual = [row[WIDTH:WIDTH + HOLD] for row in bodies]
    matches = fitted["matches"]
    assert menu().index(schedule) in matches[truth]
    groups = {}
    for arm, group in prefix["groups"].items():
        wrong = [i for i in group if i != truth and matches[i]]
        votes = forecasts["groups"][arm]
        groups[arm] = {
            "sole_true": not wrong, "false_singleton": len(wrong) == 1, "wrong_members": len(wrong),
            "legal_wrong": [{"index": i, "schedules": matches[i]} for i in wrong],
            "present": grade(votes["present"], actual, ALPHABET),
            "truth_removed": grade(votes["omissions"][str(truth)], actual, ALPHABET),
        }
    save(path / "score.json", {
        "seed": seed, "source_attempts": answers["source_attempts"], "source_misses": answers["source_misses"],
        "rival_attempts": answers["rival_attempts"], "union_size": len(prefix["bank"]),
        "branches": answers["pair_branches"], "groups": groups, "close_distances": answers["close_distances"],
        "training": file_pin(fit_path), "forecast": file_pin(forecast_path), "replays": fitted["replays"],
    })


OPERATIONS = dict(zip(STAGES, (prepare, fit, forecast, score)))


def stage_worker(stage, seed):
    path = path_for(seed)
    path.mkdir(exist_ok=True)
    if any((path / name).exists() for name in ("cap.json", "unavailable.json", f"{stage}.time.json")):
        return
    cmd = [sys.executable, "-B", __file__, stage, "--seed", str(seed)]
    child = subprocess.run(cmd)
    if child.returncode in (124, -signal.SIGXCPU):
        save(path / "cap.json", {"stage": stage, "budget": CAP})
        print(stage, seed, "cap", flush=True)
    else:
        child.check_returncode()
        print(stage, seed, round(load(path / f"{stage}.time.json")["cpu_seconds"], 3), flush=True)


def paired_tests(rows):
    results = []
    panels = [(ARMS[0], ARMS[1]), (ARMS[1], ARMS[2])]
    for a, b in panels:
        for metric in ("false_singleton", "wrong_members"):
            before_after = [(bool(row["groups"][a][metric]), bool(row["groups"][b][metric])) for row in rows]
            improved = before_after.count((True, False))
            worse = before_after.count((False, True))
            n = improved + worse
            p = sum(math.comb(n, k) for k in range(worse, n + 1)) / 2**n
            results.append({
                "before": a, "after": b, "metric": metric, "improved": improved, "worsened": worse,
                "matched": len(rows), "raw_p": p,
            })
    adjusted = 0.0
    for rank, record in enumerate(sorted(results, key=lambda x: x["raw_p"])):
        adjusted = max(adjusted, min(1.0, record["raw_p"] * (len(results) - rank)))
        record["holm_p"] = adjusted
    return results


def summarize():
    rows, completed, totals = [], [], {arm: Counter() for arm in ARMS}
    for seed in SEEDS:
        path = path_for(seed)
        if (path / "score.json").is_file() and (path / "score.time.json").is_file():
            row = load(path / "score.json")
            completed.append(row)
            for name, arm in row["groups"].items():
                totals[name].update(
                    sole_true=arm["sole_true"], false_singleton=arm["false_singleton"],
                    wrong_members=arm["wrong_members"], any_wrong=bool(arm["wrong_members"]),
                    forecast_pass=arm["present"]["qualifies"],
                    correct=arm["present"]["correct"], errors=arm["present"]["errors"],
                    correct_absent=arm["truth_removed"]["correct"], errors_absent=arm["truth_removed"]["errors"],
                )
        else:
            issue = (path / "cap.json") if (path / "cap.json").exists() else path / "unavailable.json"
            row = {"seed": seed, "unknown": load(issue)}
        row["timing"] = {name: load(path / f"{name}.time.json")
                         for name in STAGES if (path / f"{name}.time.json").is_file()}
        rows.append(row)
    report = {
        "planned": len(SEEDS), "complete": len(completed), "packets": rows, "totals": totals,
        "paired_tests": paired_tests(completed),
        "protocol": protocol_pin(
            "### Follow-up 3 — Put the shortest private tails into fresh banks\n", "\n## Results\n"
        ),
        "script": file_pin(Path(__file__)),
    }
    save(RESULT / "late_banks.json", report)
    print("summary", totals, report["paired_tests"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "summarize", *STAGES))
    parser.add_argument("--seed", type=int, choices=SEEDS)
    args = parser.parse_args()
    if args.seed is not None:
        path = path_for(args.seed)
        previous = STAGES[:STAGES.index(args.stage)]
        already = sum(load(path / f"{name}.time.json")["cpu_seconds"] for name in previous)
        try:
            bounded(path, args.stage, CAP - already, lambda: OPERATIONS[args.stage](path, args.seed))
        except CpuCap:
            sys.exit(124)
    elif args.stage == "summarize":
        summarize()
    else:
        (BULK / "late").mkdir(exist_ok=True)
        for stage in STAGES if args.stage == "run" else (args.stage,):
            with ThreadPoolExecutor(max_workers=2) as workers:
                tuple(workers.map(lambda seed: stage_worker(stage, seed), SEEDS))
        if args.stage == "run":
            summarize()


if __name__ == "__main__":
    main()
