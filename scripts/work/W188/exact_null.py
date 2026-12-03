"""Count the full context-label permutation reference by strata."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import itertools
import math
from pathlib import Path
import random
import time

from verify import LiteralModel
from experiment import ALPHABETS, BULK, EPSILON, RESULTS, dump, first_difference, load, pin, read_runes, seed, stamp
from fresh import FRESH, read_jsonl

OUT = BULK / "exact_null"
DESIGNS = {"runes": (FRESH, "packets.jsonl", 110), "prose": (BULK / "prose", "cases.jsonl", 170)}


def choose(a, b):
    if a == b:
        return None
    assert abs(math.log(a) - math.log(b)) > EPSILON
    return int(b > a)


def targets(packets, labels, model):
    requests = defaultdict(list)
    for row, label in zip(packets, labels):
        assert row["case"] == label["case"]
        menu = row["menus"]["sharp"]
        if not menu:
            continue
        body, at, _ = first_difference(*menu)
        context = menu[0][body][at - 5:at]
        assert len(context) == 5 and context == menu[1][body][at - 5:at]
        symbols = tuple(text[body][at] for text in menu)
        shorts = [Fraction(model.counts[3][context[-2:] + c] + 1, model.counts[2][context[-2:]] + len(model.alphabet)) for c in symbols]
        origin = label["orders"]["sharp"].index(0)
        requests[context].append(dict(case=row["case"], symbols=symbols, origin=origin, shorts=shorts))
    return requests


def selected(model, profile, task):
    denominator = len(model.alphabet) + model.counts[5][profile]
    probabilities = [p + Fraction(1 + model.counts[6][profile + c], denominator)
                     for p, c in zip(task["shorts"], task["symbols"])]
    return choose(*probabilities)


def assignments(matrix, deadline):
    if not matrix:
        return Counter({0: 1})
    n = len(matrix[0])
    if n > 15:
        raise TimeoutError("more than 15 active contexts")
    states = [Counter() for _ in range(1 << n)]
    states[0][0] = 1
    full = len(states) - 1
    for row in matrix:
        if time.monotonic() > deadline:
            raise TimeoutError("exact-null wall budget")
        for used in range(full - 1, -1, -1):
            if not states[used]:
                continue
            for role, contribution in enumerate(row):
                flag = 1 << role
                if used & flag:
                    continue
                sink = states[used | flag]
                for hits, weight in states[used].items():
                    sink[hits + contribution] += weight
    exact = states[full]
    assert sum(exact.values()) == math.perm(len(matrix), n)
    if math.perm(len(matrix), n) <= 100000:
        direct = Counter(sum(matrix[donor][role] for role, donor in enumerate(order))
                         for order in itertools.permutations(range(len(matrix)), n))
        assert direct == exact
    return exact


def convolution(a, b):
    output = Counter()
    for left, multiplicity in a.items():
        for right, frequency in b.items():
            output[left + right] += multiplicity * frequency
    return output


def arrange(model):
    groups = defaultdict(list)
    for context in sorted(model.counts[5]):
        n = model.counts[5][context]
        groups[context[-2:], n.bit_length() - 1].append(context)
    return groups


def sampled_rows(design, lang, bulk):
    artifact = load(bulk / "seal.json")
    if design == "runes":
        return artifact["shuffles"][lang]
    shuffles = artifact["selection"][lang]["shuffles"]
    assert [i for i, _ in shuffles] == list(range(199))
    return [mapping for _, mapping in shuffles]


def audit_sampled(model, requests, groups, shuffles, lang, stage, deadline):
    rng = random.Random(seed(lang, stage))
    distribution = Counter()
    for sample in shuffles:
        if time.monotonic() > deadline:
            raise TimeoutError("sampling replay wall budget")
        assignments = {}
        for contexts in groups.values():
            index = list(range(len(contexts)))
            rng.shuffle(index)
            assignments.update({ctx: contexts[i] for ctx, i in zip(contexts, index) if ctx in requests})
        predictions = {q["case"]: selected(model, assignments.get(context, ""), q)
                       for context, queries in requests.items() for q in queries}
        assert predictions == sample
        distribution[sum(predictions[q["case"]] == q["origin"] for queries in requests.values() for q in queries)] += 1
    return distribution


def cell(design, lang, bulk, filename, stage):
    started = time.monotonic()
    deadline = started + 180
    runes, _ = read_runes(lang)
    model = LiteralModel(runes[:20], ALPHABETS[lang])
    groups = arrange(model)
    packets = (row for row in read_jsonl(bulk / filename) if row["language"] == lang)
    labels = (row for row in read_jsonl(bulk / "labels.jsonl") if row["language"] == lang)
    requests = targets(packets, labels, model)
    point = sum(selected(model, ctx, task) == task["origin"] for ctx, case in requests.items() for task in case)
    unseen = sum(selected(model, "", task) == task["origin"] for ctx, case in requests.items()
                 if not model.counts[5][ctx] for task in case)
    aggregate = Counter({unseen: 1})
    records = []
    try:
        sampled = audit_sampled(model, requests, groups, sampled_rows(design, lang, bulk), lang, stage, deadline)
        for key, donors in groups.items():
            tested = [ctx for ctx in donors if ctx in requests]
            if not tested:
                continue
            matrix = [[sum(selected(model, donor, task) == task["origin"] for task in requests[ctx])
                       for ctx in tested] for donor in donors]
            ways = assignments(matrix, deadline)
            records.append(dict(stratum=key, profiles=len(donors), tested=len(tested), ways=sorted(ways.items())))
            aggregate = convolution(aggregate, ways)
    except TimeoutError as error:
        return dict(error=str(error), strata=len(records), seconds=time.monotonic() - started)
    out_of = sum(aggregate.values())
    tail = Fraction(sum(n for k, n in aggregate.items() if k >= point), out_of)
    cases = sum(map(len, requests.values()))
    return dict(observed=point, cases=cases, unseen_correct=unseen, queries=len(requests), groups=records,
                count=out_of, tail_num=tail.numerator, tail_den=tail.denominator, tail=float(tail),
                matches_fixed_reference=tail <= Fraction(9, 199), exact_distribution=sorted(aggregate.items()),
                sampled_distribution=sorted(sampled.items()), sampled_tail=sum(w for n, w in sampled.items() if n >= point),
                audited_shuffles=sum(sampled.values()), seconds=time.monotonic() - started)


def run(design):
    start = time.monotonic()
    OUT.mkdir(exist_ok=True)
    bulk, filename, stage = DESIGNS[design]
    with (OUT / f"{design}_protocol.md").open("xb") as handle:
        handle.write((BULK.parent.parent / "notes/work/WORK_W188.md").read_bytes())
    dump(OUT / f"{design}_freeze.json", dict(utc=stamp(), pins=[pin(p) for p in
         (Path(__file__), OUT / f"{design}_protocol.md", bulk / "seal.json")]))
    results = {}
    for lang in ALPHABETS:
        row = cell(design, lang, bulk, filename, stage)
        print(lang, {k: v for k, v in row.items() if k not in {"groups", "exact_distribution", "sampled_distribution"}}, flush=True)
        results[lang] = row
    dump(RESULTS / f"exact_null_{design}.json", dict(utc=stamp(), seconds=time.monotonic() - start, editions=results))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("design", choices=tuple(DESIGNS))
    run(cli.parse_args().design)
