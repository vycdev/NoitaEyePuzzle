"""W444 follow-up F: resolve exact cuts at the off-opening count survivors."""

from collections import Counter, defaultdict
from itertools import combinations, product
import json
from math import prod
import random
from time import perf_counter

import replay
import screen
import word_runs


SCOPES = ("injective", "forward")


def extend(tokens, wire, anchors, scope):
    if scope == "injective":
        return screen.extend(tokens, wire, anchors)[0]
    result = dict(anchors)
    for token, glyph in zip(tokens, wire):
        if token in result and result[token] != glyph:
            return None
        result[token] = glyph
    return result


def exact_recipes(terms, counts, wire, scope, limit):
    matched = []
    branches = 0
    capped = False

    def descend(index, offset, previous, cuts, chart):
        nonlocal branches, capped
        if index == len(terms):
            matched.append(tuple(sorted(cuts.items())))
            return
        word = terms[index]
        width = counts[word]
        stored = word in cuts
        options = (cuts[word],) if stored else word_runs.cut_templates(word, width, False)
        for units in options:
            if branches == limit:
                capped = True
                return
            branches += 1
            new_chart = extend(word_runs.tokens_with_tags(units, previous), wire[offset:offset + width], chart, scope)
            if new_chart is None:
                continue
            cuts[word] = units
            descend(index + 1, offset + width, units[-1], cuts, new_chart)
            if not stored:
                del cuts[word]
            if capped:
                return

    descend(0, 0, None, {}, {})
    return matched, branches, capped


def unchecked_recipes(terms, counts, wire, scope, limit):
    words = sorted(counts)
    options = [word_runs.cut_templates(word, counts[word], True) for word in words]
    accepted = []
    branches = 0
    for combo in product(*options):
        if branches == limit:
            return accepted, branches, True
        branches += 1
        recipe = tuple(zip(words, combo))
        cut_map = dict(recipe)
        base_units = tuple(token for word in terms for token in cut_map[word])
        units = tuple((token, int(token == former)) for token, former in zip(base_units, (None, *base_units)))
        incidence, inverse = defaultdict(set), defaultdict(set)
        for token, glyph in zip(units, wire):
            incidence[token].add(glyph)
            inverse[glyph].add(token)
        if any(len(group) > 1 for group in incidence.values()):
            continue
        if scope == "injective" and any(len(group) > 1 for group in inverse.values()):
            continue
        accepted.append(recipe)
    return accepted, branches, False


def forecast(terms, n_before, recipe, wire):
    cuts = dict(recipe)
    units = word_runs.tokens_with_tags(tuple(unit for word in terms for unit in cuts[word]))
    at = sum(len(cuts[word]) for word in terms[:n_before])
    chart = dict(zip(units[:at], wire[:at]))
    predictions = tuple((i, chart[units[i]]) for i in range(at, len(units)) if units[i] in chart)
    expected = tuple((i, wire[units.index(units[i])]) for i in range(at, len(units)) if units.index(units[i]) < at)
    assert predictions == expected
    n_types = len({units[i] for i, _ in predictions})
    return units, at, chart, predictions, n_types


def transfer(quote, tape, start, scope):
    units, at, chart, predictions, _ = quote
    if not all(tape[start + i] == glyph for i, glyph in predictions):
        return False
    suffix = tape[start + at:start + len(units)]
    legal = extend(units[at:], suffix, chart, scope) is not None
    union = [(token, glyph) for token, glyph in chart.items()] + list(zip(units[at:], suffix))
    pairwise = all((a != b or x == y) and (scope == "forward" or x != y or a == b)
                   for (a, x), (b, y) in combinations(union, 2))
    assert pairwise == legal
    return legal


def fresh_controls(terms, boundary, raw_audit=None):
    rng = random.Random(44470)
    controls = []
    for i in range(24):
        scope = SCOPES[i % 2]
        counts = dict.fromkeys(terms)
        for _ in range(100_000):
            recipe = tuple((word, rng.choice(word_runs.cut_templates(word, rng.randint(1, len(word)), False)))
                           for word in sorted(counts))
            cuts = dict(recipe)
            tokens = word_runs.tokens_with_tags(tuple(unit for word in terms for unit in cuts[word]))
            if max(len(token[0]) for token in tokens) < 3:
                continue
            types = sorted(set(tokens))
            chart = dict(zip(types, rng.sample([g for g in range(83) if g != 66], len(types))))
            if scope == "forward":
                adjacent = {frozenset(pair) for pair in zip(tokens, tokens[1:])}
                options = [(a, b) for a, b in combinations(types, 2) if frozenset((a, b)) not in adjacent]
                a, b = rng.choice(options)
                chart[b] = chart[a]
            wire = [chart[token] for token in tokens]
            quoted = forecast(terms, boundary, recipe, wire)
            predictions, n_types = quoted[-2:]
            if len(predictions) >= 6 and n_types >= 3:
                break
        else:
            raise RuntimeError("could not generate a strong registered arbitrary-cut control")
        assert (extend(tokens, wire, {}, "injective") is not None) == (scope == "injective")
        start_a, start_b = (rng.randint(1, 112 - len(wire)) for _ in range(2))
        first = screen.make_tape(rng, wire, start_a)
        second = screen.make_tape(rng, wire, start_b)
        assert first[start_a:start_a + len(wire)] == wire
        if raw_audit is not None:
            at = quoted[1]
            rawable = raw_audit(first[start_a:start_a + at], first[start_a + at:start_a + len(wire)])
            assert all(i - at in rawable for i, _ in predictions)
        assert transfer(quoted, second, start_b, scope)
        changed, _ = rng.choice(predictions)
        k = start_b + changed
        second[k] = rng.choice([glyph for glyph in range(83) if glyph not in wire and glyph not in second[k - 1:k + 2]])
        assert all(a != b for a, b in zip(second, second[1:]))
        assert not transfer(quoted, second, start_b, scope)
        controls.append({"trial": i, "scope": scope, "length": len(wire), "forecast_cells": len(predictions),
                         "forecast_types": n_types})
    return controls


def main():
    begun = perf_counter()
    halves = replay.source_terms()
    terms = tuple(word.upper() for half in halves for word in half)
    boundary = len(halves[0])
    controls = fresh_controls(terms, boundary)
    tapes, _, _ = replay.physical()
    prior = json.loads((screen.RESULTS / "word_runs.json").read_text())
    profiles = word_runs.corpus_profiles(terms)
    tallies = []
    ready = []
    for panel, tape in tapes.items():
        indexed = word_runs.vector_masks(tape, profiles)
        assert {str(start): len(vector) for start, vector in indexed.items()} == prior["panels"][panel]["all_offsets"]
        for start, indexes in sorted(indexed.items()):
            for scope in SCOPES:
                live, independent = 0, 0
                states = Counter()
                details = []
                for index in indexes:
                    counts, span, *_ = profiles[index]
                    assert word_runs.literal_guard(tape, start, terms, counts)
                    wire = tape[start:start + span]
                    direct, used, cap1 = exact_recipes(terms, counts, wire, scope, word_runs.CAP - live)
                    replayed, tested, cap2 = unchecked_recipes(terms, counts, wire, scope, word_runs.CAP - independent)
                    live += used
                    independent += tested
                    if cap1 or cap2:
                        details.append({"profile": index, "unknown": True})
                        continue
                    splits = prod(len(word_runs.cut_templates(word, count, True)) for word, count in counts.items())
                    assert tested == splits
                    assert set(direct) == set(replayed)
                    for recipe in direct:
                        quote = forecast(terms, boundary, recipe, wire)
                        possibilities = len(quote[-2]), quote[-1]
                        states[possibilities] += 1
                        if possibilities[0] >= 6 and possibilities[1] >= 3:
                            ready.append((panel, start, scope, recipe, quote))
                    details.append({"profile": index, "matched": len(direct), "cuts_checked": splits})
                tallies.append({"panel": panel, "start": start, "scope": scope, "profile_results": details,
                                "branches": [live, independent], "forecast_counts": sorted(states.items()),
                                "first_exact": sum(states.values())})
    serial = [{"panel": panel, "start": start, "scope": scope, "recipe": recipe, "cut": quote[1],
               "forecasts": quote[-2]} for panel, start, scope, recipe, quote in ready]
    screen.dump(screen.BULK / "off_opening_forecasts.json", serial)
    transfers = []
    tested = 0
    for panel, start_a, scope, recipe, quote in ready:
        for second, tape in tapes.items():
            if second == panel:
                continue
            for start_b in range(len(tape) - len(quote[0]) + 1):
                tested += 1
                if transfer(quote, tape, start_b, scope):
                    transfers.append({"first_panel": panel, "first_start": start_a, "scope": scope, "recipe": recipe,
                                      "second_panel": second, "second_start": start_b, "forecasts": quote[-2]})
    result = {"first": tallies, "second_checks": tested, "forecastable_first": len(ready),
              "transfers": transfers, "controls": controls, "seconds": perf_counter() - begun}
    if len(json.dumps(result)) >= 600_000:
        screen.dump(screen.BULK / "off_opening_transfers.json", result["transfers"])
        result["transfer_count"] = len(transfers)
        result["transfers"] = transfers[:24]
    screen.dump(screen.RESULTS / "off_opening.json", result)
    print([(row["panel"], row["start"], row["scope"], row["first_exact"], len(row["forecast_counts"])) for row in tallies])
    print(f"{len(ready)} qualifying first spans, {tested} second checks, {len(transfers)} exact transfers")
    print(f"{result['seconds']:.3f}s")


if __name__ == "__main__":
    main()
