"""Bound cutoff tradeoffs and replay exact trigram-preserving two-edit controls."""

import argparse
from collections import defaultdict
import itertools
import math
import random
import time

from verify import LiteralModel, counts, expected_selection

from experiment import (
    ALPHABETS, BULK, DENOMINATOR, RESULTS, Model, dump, first_difference, load, pin, read_runes,
    reorder_menu, replace_body, seed, stamp, windows,
)
from models import ARMS, record_scores, select
from close_swaps import local_delta, swap


def swaps(body, target):
    groups = defaultdict(list)
    for i in range(2, len(body) - 2):
        groups[body[i - 2:i], body[i + 1:i + 3]].append(i)
    eligible = [(a, b) for group in groups.values() for a, b in itertools.combinations(group, 2)
                if b - a >= 5 and body[a] != body[b]]
    return sorted(eligible, key=lambda pair: (min(abs(i - target) for i in pair), pair[1] - pair[0], pair))


def decoys(parents):
    b, start, end = first_difference(*parents)
    searched = []
    budgets = [128, 128]
    for left, right in windows(parents[0][b], start, end):
        options = [swaps(packet[b][left:right], start - left) for packet in parents]
        searched.append([left, right, *map(len, options)])
        if any(not opts for opts in options):
            continue
        controls, moves = [], []
        for p, (parent, opts) in enumerate(zip(parents, options)):
            for i, j in opts[:budgets[p]]:
                budgets[p] -= 1
                source = parent[b][left:right]
                changed = swap(source, i, j)
                assert not any(local_delta(source, changed, i, j, 3).values())
                control = replace_body(parent, b, left, right, changed)
                if control not in parents and control not in controls:
                    controls.append(control)
                    moves.append([i + left, j + left])
                    break
        if len(controls) == 2:
            return controls, dict(body=b, searches=searched, moves=moves, budgets=budgets)
    return [], dict(body=b, searches=searched, moves=[], budgets=budgets)


def prepare():
    start = time.monotonic()
    rngs = {l: random.Random(seed(l, 8)) for l in ALPHABETS}
    lists, labels = [], []
    for row in load(BULK / "evaluator.json"):
        language = row["language"]
        if not row["stats"]["matched"]:
            continue
        parents = [row["original"], row["alternatives"][0]["text"]]
        controls, details = decoys(parents)
        menu, order = reorder_menu(controls, rngs[language])
        lists.append(dict(case=row["case"], language=language, candidates=menu))
        labels.append(dict(case=row["case"], parents=parents, order=order, details=details))
    dump(BULK / "near_inputs.json", lists)
    dump(BULK / "near_labels.json", labels)
    print(len(lists), "prepared near-null opportunities in", time.monotonic() - start, "seconds")


def score_stage():
    start = time.monotonic()
    model = {l: Model(read_runes(l)[0][:20], a) for l, a in ALPHABETS.items()}
    cutoffs = {c["language"]: c["threshold"] for c in load(BULK / "calibration.json")["editions"]}
    selections = []
    for row in load(BULK / "near_inputs.json"):
        language = row["language"]
        scores = [record_scores(model[language], d) for d in row["candidates"]]
        choices = select(scores, cutoffs[language], DENOMINATOR)
        selections.append(dict(case=row["case"], scores=scores, choices=choices))
    path = BULK / "near_seal.json"
    dump(path, dict(utc=stamp(), seconds=time.monotonic() - start, selections=selections))
    print(pin(path)["sha256"])


def feasible(rows, arm, n):
    def origin(row):
        menu = row["menus"]["legal"]
        return menu["scores"][menu["origin"]][arm] / DENOMINATOR

    def controls(name):
        return [max(score[arm] for score in row["menus"][name]["scores"]) / DENOMINATOR
                for row in rows if row["menus"][name]["scores"]]

    positives = [origin(row) for row in rows]
    negatives = [controls("word"), controls("euler")]
    threshold = sorted(positives, reverse=True)[n - 1]
    acceptance = [sum(score >= threshold for score in values) for values in negatives]
    frontier = [candidate for candidate in set(positives).union(*negatives)
                if sum(score >= candidate for score in positives) >= n]
    assert max(frontier) == threshold
    assert acceptance == [min(sum(score >= candidate for score in values) for candidate in frontier)
                          for values in negatives]
    return dict(possible=max(acceptance) <= 2, required_retention=n, threshold=threshold, minimum_alarms=acceptance,
                available=list(map(len, negatives)), configurations=len(frontier))


def read_example(model, candidates, choices):
    winner = choices["mixed"]["winners"][0]
    closest = candidates[winner]
    assert model.record(closest)
    return closest


def reveal(expected):
    started = time.monotonic()
    seal = BULK / "near_seal.json"
    assert pin(seal)["sha256"] == expected
    cutoffs = {c["language"]: c["threshold"] for c in load(BULK / "calibration.json")["editions"]}
    models = {l: LiteralModel(read_runes(l)[0][:20], a) for l, a in ALPHABETS.items()}
    labels = load(BULK / "near_labels.json")
    records = load(seal)["selections"]
    results = {lang: [] for lang in ALPHABETS}
    excerpts = {}
    for row, label, reference in zip(load(BULK / "near_inputs.json"), labels, records):
        assert row["case"] == label["case"] == reference["case"]
        language = row["language"]
        model = models[language]
        candidates = row["candidates"]
        scores = [model.record(control) for control in candidates]
        assert scores == reference["scores"]
        choices = expected_selection(scores, cutoffs[language])
        assert choices == reference["choices"]
        parents = label["parents"]
        b = label["details"]["body"]
        for i, control in enumerate(candidates):
            p = label["order"][i]
            parent = parents[p]
            offsets = [(j, k) for j, (a, c) in enumerate(zip(parent, control))
                       for k, (x, y) in enumerate(zip(a, c)) if x != y]
            assert offsets == [(b, k) for k in label["details"]["moves"][p]]
            assert all(counts(parent[b], order) == counts(control[b], order) for order in (1, 2, 3))
            assert parent[b][:2] == control[b][:2] and parent[b][-2:] == control[b][-2:]
            assert scores[i]["scores"][0] == model.record(parent)["scores"][0]
        original = model.record(parents[0])["scores"]
        accepted = [any(index in choices[arm]["accepted"] for index in choices[arm]["winners"]) for arm in ARMS]
        retained = [value / DENOMINATOR >= threshold for value, threshold in zip(original, cutoffs[language])]
        results[language].append(dict(case=row["case"], details=label["details"], available=bool(candidates),
                                      original_retained=retained, accepted=accepted, scores=[c["scores"] for c in scores]))
        if candidates and language not in excerpts:
            excerpts[language] = dict(case=row["case"], synthetic_example=read_example(model, candidates, choices),
                                      original=parents[0])
    primary = load(RESULTS / "primary.json")
    summary = {}
    for language, rows in primary["rows"].items():
        matched = [r for r in rows if "local" in r]
        available = [r for r in results[language] if r["available"]]
        summary[language] = dict(
            full_oracle={name: feasible(rows, i, 18) for i, name in enumerate(ARMS)},
            matched_oracle={name: feasible(matched, i, math.ceil(len(matched) * 0.75)) for i, name in enumerate(ARMS)},
            close_controls=len(available),
            close_alarm=[sum(row["accepted"][i] for row in available) for i in range(2)],
            close_retention=[sum(row["original_retained"][i] for row in available) for i in range(2)],
        )
    dump(BULK / "near_examples.json", excerpts)
    dump(RESULTS / "near_controls.json", dict(utc=stamp(), seconds=time.monotonic() - started,
          seal=pin(seal), rows=results, summary=summary))
    print(summary)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("stage", choices=("prepare", "score_stage", "reveal"))
    cli.add_argument("digest", nargs="?")
    args = cli.parse_args()
    if args.stage == "reveal":
        reveal(args.digest)
    else:
        globals()[args.stage]()
