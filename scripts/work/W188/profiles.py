"""Ablate, relabel and check the longer training contexts on sealed legal menus."""

import argparse
from collections import Counter, defaultdict
import itertools
import math
import random
import statistics
import time

from verify import LiteralModel
from experiment import ALPHABETS, BULK, EPSILON, Model, RESULTS, dump, first_difference, load, pin, read_runes, seed, stamp

DRAWS = 199
AUDIT_MODELS = (-2, -1, 0, DRAWS - 1)


def groups(prefix):
    groups_by_stratum = defaultdict(list)
    for context, frequency in sorted(prefix.items()):
        groups_by_stratum[context[-2:], frequency.bit_length() - 1].append(context)
    return list(groups_by_stratum.values())


def permutations(source_groups, rng):
    yield -2, None  # The observed model uses the profile named by the actual prefix.
    yield -1, {}  # The uniform long channel is used for every 5-character prefix.
    for i in range(DRAWS):
        mapping = {}
        for contexts in source_groups:
            shuffled = contexts.copy()
            rng.shuffle(shuffled)
            mapping.update(zip(contexts, shuffled))
        yield i, mapping


def design(model, packet):
    def symbol_at(body, t):
        two_and_char = body[t - 2:t + 1]
        short = model.probability(two_and_char)
        return short, body[t - 5:t] if t >= 5 else None, body[t]

    menus = packet["menus"]["legal"]
    windows = [[tuple(symbol_at(body, t) for t in range(2, len(body))) for body in c] for c in menus]
    local = []
    for i, j in itertools.combinations(range(len(menus)), 2):
        ib, t0, t1 = first_difference(menus[i], menus[j])
        coords = slice(max(t0 - 2, 0), max(t1 - 2, 0))
        local.append((i, j, windows[i][ib][coords], windows[j][ib][coords]))
    comparisons = [list(zip(itertools.chain.from_iterable(windows[0]), itertools.chain.from_iterable(candidate)))
                   for candidate in windows]
    affected = [[(a, b) for a, b in positions if a != b] for positions in comparisons]
    return dict(case=packet["case"], affected=affected, local=local)


def evaluate(model, designs, mapping):
    cache = {}

    def adjusted(item):
        if item not in cache:
            p3, ctx, char = item
            p6 = p3
            if ctx is not None:
                profile = ctx if mapping is None else mapping.get(ctx)
                p6 = model.probability(profile + char) if profile is not None else 1 / model.size
            cache[item] = math.log((p3 + p6) / 2)
        return cache[item]

    results = []
    for case in designs:
        scores = [math.fsum(adjusted(b) - adjusted(a) for a, b in coords) for coords in case["affected"]]
        peak = max(scores)
        comparisons = []
        for i, j, left, right in case["local"]:
            change = math.fsum((adjusted(a) - adjusted(b)) - (math.log(a[0]) - math.log(b[0]))
                               for a, b in zip(left, right))
            comparisons.append([i, j, change])
        results.append(dict(case=case["case"], winners=[i for i, value in enumerate(scores) if peak - value <= EPSILON],
                            comparisons=comparisons, differences=scores))
    return results


def score_stage():
    start = time.monotonic()
    selection = {}
    inputs = load(BULK / "inputs.json")
    for language, alpha in ALPHABETS.items():
        model = Model(read_runes(language)[0][:20], alpha)
        packets = [row for row in inputs if row["language"] == language and len(row["menus"]["legal"]) > 1]
        draws = permutations(groups(model.prefix[6]), random.Random(seed(language, 7)))
        designs = [design(model, row) for row in packets]
        selection[language] = [[i, evaluate(model, designs, mapping)] for i, mapping in draws]
    path = BULK / "profile_seal.json"
    dump(path, dict(utc=stamp(), seconds=time.monotonic() - start, selection=selection))
    print(pin(path)["sha256"])


def literal_check(model, packet, receipt, mapping):
    def score(body):
        rows = [(0.0, 0.0)] * 2
        for i in range(2, len(body)):
            p3 = (model.counts[3][body[i - 2:i + 1]] + 1) / (model.counts[2][body[i - 2:i]] + len(model.alphabet))
            if i < 5:
                p6 = p3
            else:
                ctx = body[i - 5:i]
                profile = ctx if mapping is None else mapping.get(ctx, "")
                p6 = (model.counts[6][profile + body[i]] + 1) / (model.counts[5][profile] + len(model.alphabet))
            rows.append((math.log(p3), math.log(p3 / 2 + p6 / 2)))
        return rows

    candidates = packet["menus"]["legal"]
    matrices = [[score(body) for body in candidate] for candidate in candidates]
    totals = [math.fsum(pair[1] for vec in result for pair in vec) for result in matrices]
    assert receipt["winners"] == [i for i, value in enumerate(totals) if max(totals) - value <= EPSILON]
    for estimate, actual in zip(receipt["differences"], totals):
        assert abs(estimate - (actual - totals[0])) < 1e-10
    for a, b, delta in receipt["comparisons"]:
        body, start, end = first_difference(candidates[a], candidates[b])
        loss = [math.fsum(matrices[a][body][t][i] - matrices[b][body][t][i] for t in range(start, end))
                for i in range(2)]
        assert abs(delta - (loss[1] - loss[0])) < 1e-10
    return sum(len(rows) for candidate in matrices for rows in candidate)


def evaluate_draw(rows, labels):
    exact, positive, cases, ties = 0, 0, 0, 0
    for row in rows:
        case = labels[row["case"]]
        order = case["orders"]["legal"]
        origin, rival = order.index(0), order.index(1)
        exact += row["winners"] == [origin]
        ties += len(row["winners"]) > 1
        cases += 1
        target = sorted([origin, rival])
        delta, = [score for a, b, score in row["comparisons"] if [a, b] == target]
        positive += (delta if origin < rival else -delta) > EPSILON
    return dict(exact=exact, first_gain_positive=positive, tied=ties, cases=cases)


def ordering(model, selected):
    counts = Counter()
    for case in selected:
        generation, alternative = case["original"], case["alternatives"][0]["text"]
        b, first, _ = first_difference(generation, alternative)
        if first < 5:
            counts["not_enough_prefix"] += 1
            continue
        assert generation[b][first - 5:first] == alternative[b][first - 5:first]
        a, c = generation[b][first - 5:first + 1], alternative[b][first - 5:first + 1]
        long_counts = [model.counts[6][g] for g in (a, c)]
        short, mixed = [x - y for x, y in zip(model.logits(a[:-1], a[-1]), model.logits(c[:-1], c[-1]))]
        short_sign = int(short > EPSILON) - int(short < -EPSILON)
        mixed_sign = int(mixed > EPSILON) - int(mixed < -EPSILON)
        counts["equal_six_count"] += long_counts[0] == long_counts[1]
        counts["both_unseen_six"] += long_counts == [0, 0]
        if long_counts[0] == long_counts[1]:
            assert short_sign * mixed_sign >= 0
            assert short_sign != 0 or mixed_sign == 0
        counts["short_picks_truth"] += short_sign == 1
        counts["mixed_picks_truth"] += mixed_sign == 1
        counts["flip_to_truth"] += short_sign == -1 and mixed_sign == 1
        counts["flip_to_rival"] += short_sign == 1 and mixed_sign == -1
    return dict(counts)


def reveal(expected):
    start = time.monotonic()
    seal = BULK / "profile_seal.json"
    assert pin(seal)["sha256"] == expected
    receipt = load(seal)
    labels = {row["case"]: row for row in load(BULK / "evaluator.json") if row["stats"]["matched"]}
    inputs = {row["case"]: row for row in load(BULK / "inputs.json") if len(row["menus"]["legal"]) > 1}
    summary = {}
    for language, rows in receipt["selection"].items():
        model = LiteralModel(read_runes(language)[0][:20], ALPHABETS[language])
        profile_groups = groups(model.counts[5])
        mappings = {i: mapping for i, mapping in permutations(profile_groups, random.Random(seed(language, 7)))
                    if i in AUDIT_MODELS}
        graded = []
        positions = 0
        for i, scores in rows:
            if i in mappings:
                for result in scores:
                    positions += literal_check(model, inputs[result["case"]], result, mappings[i])
            graded.append(evaluate_draw(scores, labels))
        real, uniform, *shuffled = graded
        metrics = ("exact", "first_gain_positive")
        beat = {k: sum(real[k] > row[k] for row in shuffled) for k in metrics}
        verdict = all(real[k] > uniform[k] and beat[k] >= 190 for k in metrics)
        selection = [value for value in labels.values() if value["language"] == language]
        summary[language] = dict(real=real, uniform=uniform, beats=beat, profiles=len(model.counts[5]),
                                 strata=len(profile_groups), singleton_strata=sum(len(g) == 1 for g in profile_groups),
                                 attributed=verdict, first_char=ordering(model, selection), audited_positions=positions,
                                 shuffled_histogram=dict(Counter((s["exact"], s["first_gain_positive"]) for s in shuffled)))
        summary[language]["shuffled_histogram"] = [list(pair) + [n] for pair, n in summary[language]["shuffled_histogram"].items()]
        summary[language]["shuffled_median"] = {key: statistics.median(row[key] for row in shuffled) for key in metrics}
    dump(RESULTS / "profiles.json", dict(utc=stamp(), seconds=time.monotonic() - start, score_seconds=receipt["seconds"],
                                        seal=pin(seal), summary=summary))
    for l, row in summary.items():
        print(l, {key: val for key, val in row.items() if key != "shuffled_histogram"})


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("stage", choices=("score", "reveal"))
    cli.add_argument("digest", nargs="?")
    args = cli.parse_args()
    if args.stage == "score":
        score_stage()
    else:
        reveal(args.digest)
