"""Certify a line-prior ranking across incomplete injective charts."""

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations
from math import prod

from common import GEN, RESULTS, STARTS, answer_path, digest, native, read, rng, utc, w150, write
from line_prior import choose, null_tail
from line_prior import path as prior_path
from replicate import path as replicate_path
from rune_null import holm
from verify import source_index

PAIRS = tuple(combinations(STARTS, 2))


def path(edition):
    return GEN / f"line_bounds_{edition}_sealed.json"


def extrema(factors, units):
    """Keep the best two products for each subset of assigned glyphs."""
    best = {0: (Fraction(1), (), Fraction(1), ())}
    for column, unit in enumerate(units):
        store = dict(best)
        for mask, (lo, low_path, hi, high_path) in best.items():
            for i, by_unit in enumerate(factors):
                bit = 1 << i
                if mask & bit:
                    continue
                narrowed = mask | bit
                weight = by_unit[column]
                candidate_lo, candidate_hi = lo * weight, hi * weight
                prior = store.get(narrowed)
                if prior is None:
                    store[narrowed] = (candidate_lo, low_path + ((i, unit),),
                                       candidate_hi, high_path + ((i, unit),))
                else:
                    end_lo, path_lo, end_hi, path_hi = prior
                    if candidate_lo < end_lo:
                        end_lo, path_lo = candidate_lo, low_path + ((i, unit),)
                    if candidate_hi > end_hi:
                        end_hi, path_hi = candidate_hi, high_path + ((i, unit),)
                    store[narrowed] = (end_lo, path_lo, end_hi, path_hi)
        best = store
    return best[(1 << len(factors)) - 1]


def certificates(view, forced, ratios, vocabulary):
    out = []
    spare = sorted(set(vocabulary) - set(forced.values()))
    for left, right in PAIRS:
        powers = {}
        for start, step in ((left, 1), (right, -1)):
            for i, glyph in enumerate(view[start:start + 4]):
                powers.setdefault(str(glyph), Counter())[i] += step
        powers = {g: {i: p for i, p in group.items() if p} for g, group in powers.items()}

        def factor(glyph, value):
            return prod((ratios[i][value] ** power for i, power in powers[glyph].items()), start=Fraction(1))

        fixed = prod((factor(glyph, forced[glyph]) for glyph in powers if glyph in forced), start=Fraction(1))
        unknown = sorted(glyph for glyph, weights in powers.items() if glyph not in forced and weights)
        if unknown:
            parts = [[factor(glyph, unit) for unit in spare] for glyph in unknown]
            lower, route_lo, upper, route_hi = extrema(parts, spare)
        else:
            lower, upper, route_lo, route_hi = Fraction(1), Fraction(1), [], []
        out.append(dict(pair=[left, right], lo=str(lower * fixed), hi=str(upper * fixed),
                        low={unknown[i]: unit for i, unit in route_lo},
                        high={unknown[i]: unit for i, unit in route_hi}))
    successes = Counter()
    for (left, right), record in zip(PAIRS, out):
        if Fraction(record["lo"]) > 1:
            successes[left] += 1
        if Fraction(record["hi"]) < 1:
            successes[right] += 1
    unique = [start for start in STARTS if successes[start] == 2]
    assert len(unique) <= 1
    return dict(pairs=out, start=unique[0] if unique else None)


def tiny():
    gen = rng("EN", 0, "tiny", cohort="line-bounds")
    units = list("ABCDE")
    for i in range(252):
        size = i % 5
        factors = [[Fraction(gen.randrange(1, 21), gen.randrange(1, 21)) for _ in units] for _ in range(size)]
        lower, lo, upper, hi = extrema(factors, units)
        finite = [prod(factors[g][value] for g, value in enumerate(chart))
                  for chart in permutations(range(len(units)), size)]
        assert lower == min(finite) and upper == max(finite)
        for cost, route in ((lower, lo), (upper, hi)):
            assert len({unit for _, unit in route}) == size
            assert cost == prod(factors[g][units.index(unit)] for g, unit in route)
    return 252


def run(edition):
    before = native.cpu()
    vocabulary, _, _ = source_index(edition)
    source = prior_path(edition, "inputs")
    book = read(source)
    model = book["model"]
    ratios = [{unit: Fraction(2 * model["true"][i].get(unit, 0) + 1,
                              2 * model["near"][i].get(unit, 0) + 1) for unit in vocabulary}
              for i in range(4)]
    shots = []
    for row in book["rows"]:
        tests = [certificates(target["view"], row["forced"], ratios, vocabulary) for target in row["target"]]
        shots.append(dict(id=row["id"], group=row["group"], targets=tests))
    write(path(edition), dict(time=utc(), source_sha=digest(source), rows=shots,
                              run_cpu=native.cpu() - before, tiny=tiny()))


def seal():
    paths = [path(edition) for edition in w150.ALPHABET]
    write(RESULTS / "line_bounds_seal.json", dict(time=utc(), sha256={p.name: digest(p) for p in paths}))


def replay(view, forced, completion, model, vocabulary):
    chart = {**forced, **completion}
    assert len(chart) == len(forced) + len(completion)
    assert len(set(chart.values())) == len(chart) and set(chart.values()) <= set(vocabulary)
    unused = sorted(set(vocabulary) - set(chart.values()))
    unseen = [str(g) for g in range(83) if str(g) not in chart]
    chart.update(zip(unseen, unused))
    assert len(chart) == len(set(chart.values())) == 83
    reverse = {value: glyph for glyph, value in chart.items()}
    assert [int(reverse[chart[str(g)]]) for g in view] == view
    return list(map(Fraction, choose(view, chart, model)["scores"]))


def grade():
    began = native.cpu()
    seals = read(RESULTS / "line_bounds_seal.json")["sha256"]
    rates = {}
    runtime = {}
    for edition in w150.ALPHABET:
        vocabulary, _, _ = source_index(edition)
        p = path(edition)
        assert digest(p) == seals[p.name]
        outputs = read(p)
        source = prior_path(edition, "inputs")
        inputs = read(source)
        assert outputs["source_sha"] == digest(source)
        model = inputs["model"]
        truths = {"synthetic": {r["id"]: r for r in read(answer_path(edition))},
                  "natural": {r["id"]: r for r in read(replicate_path(edition, "answers"))["rows"]}}
        oracle = read(prior_path(edition, "charts"))
        groups = {}
        for fit, original in zip(outputs["rows"], inputs["rows"]):
            tag, group = fit["id"], fit["group"]
            assert (tag, group) == (original["id"], original["group"])
            counter = groups.setdefault(group, Counter())
            held = truths[group][tag]["windows"][4:]
            for record, target, private in zip(fit["targets"], original["target"], held):
                view = target["view"]
                truth = list(map(Fraction, choose(view, oracle[tag], model)["scores"]))
                wins = Counter()
                for interval in record["pairs"]:
                    left, right = interval["pair"]
                    lo = replay(view, original["forced"], interval["low"], model, vocabulary)
                    hi = replay(view, original["forced"], interval["high"], model, vocabulary)
                    lower, upper = Fraction(interval["lo"]), Fraction(interval["hi"])
                    assert lo[left] / lo[right] == lower <= truth[left] / truth[right] <= upper == hi[left] / hi[right]
                    counter["replayed_extrema"] += 2
                    if lower > 1:
                        wins[left] += 1
                    if upper < 1:
                        wins[right] += 1
                starts = [i for i in STARTS if wins[i] == 2]
                result = record["start"]
                assert result == (starts[0] if starts else None)
                correct = 2 - private["crop"]
                counter["selected"] += result is not None
                counter["correct"] += result == correct
                counter["targets"] += 1
        for group, counter in groups.items():
            p_value = null_tail(counter["selected"], counter["correct"])
            rates[f"{edition}:{group}"] = dict(**counter, p=float(p_value), p_exact=str(p_value))
        runtime[edition] = outputs["run_cpu"]
    adjusted = holm({name: Fraction(row["p_exact"]) for name, row in rates.items()})
    for name in rates:
        rates[name].update(adjusted[name])
    write(RESULTS / "line_bounds.json", dict(time=utc(), menu=rates, fit_cpu=runtime, audit_cpu=native.cpu() - began))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("run", "seal", "grade"))
    parser.add_argument("edition", nargs="?", choices=w150.ALPHABET)
    args = parser.parse_args()
    if args.stage in ("seal", "grade"):
        {"seal": seal, "grade": grade}[args.stage]()
    else:
        run(args.edition)
