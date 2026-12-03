"""Independently replay every context shuffle for whole-packet and two-sided scoring."""

from collections import Counter
from fractions import Fraction
import itertools
import math
from pathlib import Path
import random
import time

from exact_null import arrange, choose
from verify import LiteralModel
from experiment import ALPHABETS, BULK, EPSILON, RESULTS, dump, first_difference, load, pin, read_runes, seed, stamp
from fresh import FRESH, read_jsonl

OUT = BULK / "score_replay"


def relabel(strata, rng):
    chart = {}
    for items in strata.values():
        indices = list(range(len(items)))
        rng.shuffle(indices)
        chart.update((ctx, items[index]) for ctx, index in zip(items, indices))
    return chart


def names_for(text, start, end):
    return ((text[t - 2:t], text[t - 5:t] if t >= 5 else "", text[t])
            for t in range(max(start, 2), end))


def design(packet):
    candidates = packet["menus"]["legal"]
    evidence = [Counter(itertools.chain.from_iterable(names_for(body, 2, len(body)) for body in text)) for text in candidates]
    local = []
    for a, b in itertools.combinations(range(len(candidates)), 2):
        body, start, end = first_difference(candidates[a], candidates[b])
        original = Counter(names_for(candidates[a][body], start, end))
        other = Counter(names_for(candidates[b][body], start, end))
        original.subtract(other)
        local.append((a, b, tuple((event, n) for event, n in original.items() if n)))
    return dict(case=packet["case"], whole=evidence, local=local)


def full_profile_checks(start, deadline):
    batches = load(BULK / "profile_seal.json")["selection"]
    packets = load(BULK / "inputs.json")
    receipts = {}
    for lang, alpha in ALPHABETS.items():
        runes, _ = read_runes(lang)
        model = LiteralModel(runes[:20], alpha)
        strata = arrange(model)
        rng = random.Random(seed(lang, 7))
        cases = [design(item) for item in packets if item["language"] == lang and len(item["menus"]["legal"]) > 1]
        keys = set().union(*(dict.keys() for scene in cases for dict in scene["whole"]))
        short = {(ctx, c): (model.counts[3][ctx + c] + 1) / (model.counts[2][ctx] + len(alpha))
                 for ctx, _, c in keys}
        local_short = [tuple(math.fsum(n * math.log(short[(ctx, c)]) for (ctx, _, c), n in q)
                             for _, _, q in scene["local"]) for scene in cases]
        total = local = 0
        for index, display in batches[lang]:
            if time.monotonic() > deadline:
                raise TimeoutError("score replay aggregate budget")
            chart = None if index == -2 else {} if index == -1 else relabel(strata, rng)
            logs = {}
            for two, five, c in keys:
                p = short[two, c]
                if five:
                    profile = five if chart is None else chart.get(five, "")
                    q = (model.counts[6][profile + c] + 1) / (model.counts[5][profile] + len(alpha))
                    logs[two, five, c] = math.log(0.5 * (p + q))
                else:
                    logs[two, five, c] = math.log(p)
            for scene, observed, short_scores in zip(cases, display, local_short):
                assert scene["case"] == observed["case"]
                scores = [math.fsum(n * logs[window] for window, n in text.items()) for text in scene["whole"]]
                assert [i for i, score in enumerate(scores) if max(scores) - score <= EPSILON] == observed["winners"]
                assert all(abs(n - (score - scores[0])) <= EPSILON for n, score in zip(observed["differences"], scores))
                total += len(scores)
                for ((a, b, words), record, baseline) in zip(scene["local"], observed["comparisons"], short_scores):
                    got = math.fsum(n * logs[window] for window, n in words) - baseline
                    assert [a, b] == record[:2]
                    assert abs(record[2] - got) <= EPSILON
                    local += 1
        receipts[lang] = dict(models=len(batches[lang]), whole_scores=total, localized=local, since_start=time.monotonic() - start)
        print(lang, "verified every full-packet/language-profile choice", flush=True)
    return receipts


def two_sided_checks(deadline):
    raw = load(BULK / "two_sided/seal.json")["data"]
    results = {}
    for design_name, (directory, filename) in (("runes", (FRESH, "packets.jsonl")), ("prose", (BULK / "prose", "cases.jsonl"))):
        results[design_name] = {}
        for lang, alpha in ALPHABETS.items():
            runes, _ = read_runes(lang)
            models = [LiteralModel(runes[:20], alpha), LiteralModel([r[::-1] for r in runes[:20]], alpha)]
            strata = [arrange(m) for m in models]
            rngs = [random.Random(seed(lang, 190 + i)) for i in range(2)]
            expected = raw[design_name][lang]
            targets = {}
            for row in read_jsonl(directory / filename):
                if row["language"] != lang or row["case"] not in expected["available"]:
                    continue
                left, right = row["menus"]["sharp"]
                k, t, _ = first_difference(*row["menus"]["sharp"])
                a = left[k][t - 5:t]
                b = left[k][t + 1:t + 6]
                assert len(a) == len(b) == 5
                assert right[k][t - 5:t] == a and right[k][t + 1:t + 6] == b
                chars = left[k][t], right[k][t]
                anchors = a, b[::-1]
                short = [sum(Fraction(model.counts[3][ctx[-2:] + c] + 1, model.counts[2][ctx[-2:]] + len(alpha))
                             for model, ctx in zip(models, anchors)) for c in chars]
                targets[row["case"]] = anchors, chars, short
            assert set(targets) == set(expected["available"])
            for memberships in expected["null"]:
                if time.monotonic() > deadline:
                    raise TimeoutError("score replay aggregate budget")
                mappings = [relabel(group, rng) for group, rng in zip(strata, rngs)]
                assert set(memberships) == set(targets)
                for case, (anchors, symbols, short) in targets.items():
                    profiles = [assigned.get(ctx, "") for ctx, assigned in zip(anchors, mappings)]
                    long = [sum(Fraction(model.counts[6][ctx + c] + 1, model.counts[5][ctx] + len(alpha))
                                for ctx, model in zip(profiles, models)) for c in symbols]
                    summed = [a + b for a, b in zip(short, long)]
                    assert choose(*summed) == memberships[case]
            results[design_name][lang] = dict(packets=len(targets), audited_shuffles=len(expected["null"]))
            print(lang, design_name, "verified every bidirectional context-profile choice", flush=True)
    return results


def run():
    start = time.monotonic()
    OUT.mkdir(exist_ok=False)
    dump(OUT / "freeze.json", dict(utc=stamp(), pins=[pin(p) for p in
         (Path(__file__), BULK / "profile_seal.json", BULK / "two_sided/seal.json")]))
    data = {}
    try:
        data["whole"] = full_profile_checks(start, start + 600)
        data["two_sided"] = two_sided_checks(start + 600)
    except TimeoutError as err:
        data["cap"] = str(err)
    dump(RESULTS / "score_replay.json", dict(utc=stamp(), seconds=time.monotonic() - start, data=data))
    print(data)


if __name__ == "__main__":
    run()
