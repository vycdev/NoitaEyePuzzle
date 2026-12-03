"""Use common following text as a second, reversed predictive context."""

import argparse
from collections import Counter
import math
from pathlib import Path
import random
import time

from verify import LiteralModel
from experiment import ALPHABETS, BULK, EPSILON, Model, RESULTS, dump, first_difference, load, pin, read_runes, seed, stamp
from fresh import FRESH, prefer, read_jsonl
from profiles import DRAWS, groups, permutations

OUT = BULK / "two_sided"
DESIGNS = {"runes": (FRESH, "packets.jsonl"), "prose": (BULK / "prose", "cases.jsonl")}


def cases(directory, filename, lang):
    for row in read_jsonl(directory / filename):
        if row["language"] != lang:
            continue
        pair = row["menus"]["sharp"]
        if not pair:
            continue
        b, t, _ = first_difference(*pair)
        suffix = pair[0][b][t + 1:t + 6]
        if len(suffix) != 5 or suffix != pair[1][b][t + 1:t + 6]:
            yield row["case"], None
            continue
        history = pair[0][b][t - 5:t]
        letters = [text[b][t] for text in pair]
        yield row["case"], (history, suffix[::-1], letters)


def probability(model, key):
    if isinstance(model, LiteralModel):
        order = len(key)
        return (model.counts[order][key] + 1) / (len(model.alphabet) + model.counts[order - 1][key[:-1]])
    return model.probability(key)


def estimate(models, draws, query):
    left, right, letters = query
    short = [[probability(model, context[-2:] + c) for c in letters]
             for model, context in zip(models, (left, right))]
    long = []
    for model, context, chart in zip(models, (left, right), draws):
        prefix = context if chart is None else chart.get(context, "")
        probs = [probability(model, prefix + c) for c in letters] if prefix else [1 / len(model.alphabet)] * 2
        long.append(probs)
    forward_mixed = [a + b for a, b in zip(short[0], long[0])]
    symmetric_short = [a + b for a, b in zip(*short)]
    symmetric_mixed = [a + b + c + d for a, b, c, d in zip(*short, *long)]
    values = (short[0], forward_mixed, symmetric_short, symmetric_mixed)
    return [prefer([math.log(v) for v in column]) for column in values], math.log(symmetric_short[0]) - math.log(symmetric_short[1])


def charts(table, lang, stage):
    return permutations(groups(table), random.Random(seed(lang, stage)))


def score_stage():
    started = time.monotonic()
    OUT.mkdir(exist_ok=False)
    with (OUT / "protocol.md").open("xb") as handle:
        handle.write((BULK.parent.parent / "notes/work/WORK_W188.md").read_bytes())
    dump(OUT / "freeze.json", dict(utc=stamp(), pins=[pin(p) for p in (Path(__file__), OUT / "protocol.md",
                                                                      FRESH / "seal.json", BULK / "prose/seal.json")]))
    collected = {}
    for source, (directory, filename) in DESIGNS.items():
        collected[source] = {}
        for lang, alpha in ALPHABETS.items():
            runes, _ = read_runes(lang)
            models = [Model(runes[:20], alpha), Model([r[::-1] for r in runes[:20]], alpha)]
            menu = dict(cases(directory, filename, lang))
            available = {name: q for name, q in menu.items() if q is not None}
            policies = {name: estimate(models, [None, None], q) for name, q in available.items()}
            null = []
            for left, right in zip(charts(models[0].prefix[6], lang, 190), charts(models[1].prefix[6], lang, 191)):
                assert left[0] == right[0]
                if left[0] < 0:
                    continue
                null.append({name: estimate(models, [left[1], right[1]], q)[0][3] for name, q in available.items()})
            collected[source][lang] = dict(full=len(menu), available=policies, null=null)
    path = OUT / "seal.json"
    dump(path, dict(utc=stamp(), seconds=time.monotonic() - started, data=collected))
    print(pin(path)["sha256"])


def reveal(expected):
    started = time.monotonic()
    seal = OUT / "seal.json"
    assert pin(seal)["sha256"] == expected
    receipt = load(seal)
    grades = {}
    for source, (directory, filename) in DESIGNS.items():
        grades[source] = {}
        labels = {row["case"]: row["orders"]["sharp"].index(0) for row in read_jsonl(directory / "labels.jsonl")
                  if row["orders"]["sharp"]}
        for lang, alpha in ALPHABETS.items():
            runes, _ = read_runes(lang)
            models = [LiteralModel(runes[:20], alpha), LiteralModel([r[::-1] for r in runes[:20]], alpha)]
            menu = {name: q for name, q in cases(directory, filename, lang) if q is not None}
            recorded = receipt["data"][source][lang]
            assert set(recorded["available"]) == set(menu)
            for name, q in menu.items():
                choices, odds = estimate(models, [None, None], q)
                actual, gap = recorded["available"][name]
                assert choices == actual and abs(odds - gap) <= EPSILON
            for left, right in zip(charts(models[0].counts[5], lang, 190), charts(models[1].counts[5], lang, 191)):
                if left[0] not in (0, DRAWS - 1):
                    continue
                direct = {name: estimate(models, [left[1], right[1]], q)[0][3] for name, q in menu.items()}
                assert direct == recorded["null"][left[0]]
            choices = recorded["available"]
            more_matched = {name: p for name, p in choices.items() if abs(p[1]) <= 0.5 + EPSILON}
            counts = [sum(row[0][i] == labels[name] for name, row in choices.items()) for i in range(4)]
            narrower = [sum(row[0][i] == labels[name] for name, row in more_matched.items()) for i in range(4)]
            distribution = Counter(sum(pick == labels[name] for name, pick in draw.items()) for draw in recorded["null"])
            beaten = sum(n for total, n in distribution.items() if total < counts[3])
            passes = len(choices) >= 12 and counts[3] - max(counts[1:3]) >= 4 and beaten >= 190
            grades[source][lang] = dict(full=recorded["full"], eligible=len(choices), exact=counts,
                                      also_symmetric_match=len(more_matched), narrower_exact=narrower,
                                      beaten=beaten, null=sorted(distribution.items()), passes=passes)
    dump(RESULTS / "two_sided.json", dict(utc=stamp(), seconds=time.monotonic() - started, seal=pin(seal),
              score_seconds=receipt["seconds"], grades=grades))
    print(grades)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("stage", choices=("score_stage", "reveal"))
    cli.add_argument("digest", nargs="?")
    args = cli.parse_args()
    if args.stage == "score_stage":
        score_stage()
    else:
        reveal(args.digest)
