"""W444 follow-up C: exhaustive static charts for word-consistent mixed cuts."""

from collections import defaultdict
from itertools import product
import random
from time import perf_counter

import replay
import screen


STARTS = (1, 25)


def word_options(word):
    if not word:
        return [()]
    return [(word[:n], *tail) for n in (1, 2) if n <= len(word) for tail in word_options(word[n:])]


def mask_options(word):
    options = []
    for mask in range(1 << (len(word) - 1)):
        cuts = [0] + [i for i in range(1, len(word)) if mask & (1 << (i - 1))] + [len(word)]
        if all(b - a <= 2 for a, b in zip(cuts, cuts[1:])):
            options.append(tuple(word[a:b] for a, b in zip(cuts, cuts[1:])))
    return options


def tag(tokens):
    return tuple((unit, int(i > 0 and unit == tokens[i - 1])) for i, unit in enumerate(tokens))


def audit_tag(tokens):
    return tuple((unit, int(unit == prior)) for unit, prior in zip(tokens, (None, *tokens)))


def kernel(sequence):
    names = {}
    return tuple(names.setdefault(value, i) for i, value in enumerate(sequence))


def pair_key(sequence):
    return frozenset((i, j) for j in range(len(sequence)) for i in range(j) if sequence[i] == sequence[j])


def distinct(terms):
    return tuple(sorted(set(terms)))


def word_type_table(terms):
    left, right = terms
    options = {word: sorted(word_options(word)) for word in distinct(left + right)}
    assert all(choices == sorted(mask_options(word)) for word, choices in options.items())
    return options


def recipes(words, options):
    for cut in product(*(options[word] for word in words)):
        yield tuple(zip(words, cut))


def spell(terms, cuts):
    return tuple(unit for word in terms for unit in cuts[word])


def make_catalogue(terms, options, relation, tagger):
    catalogue = defaultdict(list)
    for recipe in recipes(distinct(terms[0]), options):
        tokens = tagger(spell(terms[0], dict(recipe)))
        catalogue[len(tokens), relation(tokens)].append((recipe, tokens))
    assert sum(map(len, catalogue.values())) == 8544
    return catalogue


def prefix_hits(tapes, starts, catalogue, relation):
    matches = defaultdict(list)
    widths = sorted({length for length, _ in catalogue})
    for panel, start_choices in starts.items():
        for mode, start in enumerate(start_choices):
            site = (panel, mode, start)
            for length in widths:
                wire = tapes[panel][start:start + length]
                if len(wire) != length:
                    continue
                for recipe, tokens in catalogue.get((length, relation(wire)), []):
                    matches[recipe, tokens].append(site)
    return matches


def decode_injective(tokens, wire, anchors=()):
    source_to_glyph, glyph_to_source = defaultdict(set), defaultdict(set)
    for token, glyph in (*anchors, *zip(tokens, wire)):
        source_to_glyph[token].add(glyph)
        glyph_to_source[glyph].add(token)
    return all(len(cells) == 1 for cells in source_to_glyph.values()) and all(
        len(units) == 1 for units in glyph_to_source.values())


def prep(terms, options, tapes, starts, catalogue, audit=False):
    relation = pair_key if audit else kernel
    tagger = audit_tag if audit else tag
    prefix_matches = prefix_hits(tapes, starts, catalogue, relation)
    new_words = tuple(word for word in distinct(terms[1]) if word not in terms[0])
    suffix_recipes = list(recipes(new_words, options))
    assert len(suffix_recipes) == 7920
    rows = []
    first_exact, forecastable, short = 0, 0, 0
    for (recipe, prefix), sites in prefix_matches.items():
        cut = len(prefix)
        prefix_types = set(prefix)
        choices = [(site, dict(zip(prefix, tapes[site[0]][site[2]:site[2] + cut]))) for site in sites]
        for end_recipe in suffix_recipes:
            whole_recipe = tuple(sorted(recipe + end_recipe))
            base_suffix = spell(terms[1], dict(whole_recipe))
            tokens = tagger((prefix[-1][0], *base_suffix))[1:]
            source_forecasts = tuple(i for i, token in enumerate(tokens) if token in prefix_types)
            covered = len(source_forecasts) >= 6 and len({tokens[i] for i in source_forecasts}) >= 3
            if not covered:
                short += len(sites)
            for site, chart in choices:
                panel, _, start = site
                wire = tapes[panel][start + cut:start + cut + len(tokens)]
                if len(wire) != len(tokens):
                    continue
                if audit:
                    accepted = decode_injective(tokens, wire, tuple(chart.items()))
                else:
                    accepted = screen.extend(tokens, wire, chart)[0] is not None
                if not accepted:
                    continue
                first_exact += 1
                if covered:
                    forecastable += 1
                    rows.append((site, whole_recipe, cut, tokens, chart,
                                 tuple((i, chart[tokens[i]]) for i in source_forecasts)))
    return {"prefix_matches": sum(map(len, prefix_matches.values())), "first_exact": first_exact,
            "insufficient_after_training": short, "forecastable": forecastable}, rows


def finish(tapes, starts, prepared, audit=False):
    max_score, second_checks = 0, 0
    transfers = []
    for site, recipe, cut, suffix, chart, forecasts in prepared:
        left_panel, left_mode, _ = site
        for right_panel, start_choices in starts.items():
            if left_panel == right_panel:
                continue
            for right_mode, start in enumerate(start_choices):
                wire = tapes[right_panel][start + cut:start + cut + len(suffix)]
                if len(wire) != len(suffix):
                    continue
                second_checks += 1
                score = sum(wire[i] == glyph for i, glyph in forecasts)
                max_score = max(max_score, score)
                if score != len(forecasts):
                    continue
                if audit:
                    accepted = decode_injective(suffix, wire, tuple(chart.items()))
                else:
                    accepted = screen.extend(suffix, wire, chart)[0] is not None
                if accepted:
                    transfers.append((recipe, left_panel, left_mode, right_panel, right_mode, score))
    return {"second_checks": second_checks, "max_score": max_score, "hits": sorted(transfers)}


def scan(tapes, starts, terms, options, catalogue, audit=False):
    early, prepared = prep(terms, options, tapes, starts, catalogue, audit)
    return {**early, **finish(tapes, starts, prepared, audit)}


def chart_wire(rng, tokens):
    types = sorted(set(tokens))
    chart = dict(zip(types, rng.sample([glyph for glyph in range(83) if glyph != 66], len(types))))
    return [chart[token] for token in tokens]


def create_twin(rng, index, terms, options):
    words = distinct(terms[0] + terms[1])
    for _ in range(100_000):
        recipe = tuple((word, rng.choice(options[word])) for word in words)
        choices = dict(recipe)
        prefix, rest = (spell(half, choices) for half in terms)
        tokens = tag(prefix + rest)
        cut = len(prefix)
        forecasts = [i for i in range(cut, len(tokens)) if tokens[i] in tokens[:cut]]
        if (len(forecasts) >= 6 and len({tokens[i] for i in forecasts}) >= 3 and
                {len(unit) for unit, _ in tokens} == {1, 2}):
            break
    else:
        raise RuntimeError("could not generate qualification recipe")
    true_wire = chart_wire(rng, tokens)
    mode_a, mode_b = list(product(range(2), repeat=2))[index % 4]
    panel_a, panel_b = rng.sample(screen.NAMES, 2)
    planted_roles = (panel_a, mode_a, panel_b, mode_b)
    starts = {panel_a: STARTS[mode_a], panel_b: STARTS[mode_b]}
    positive = {panel: screen.make_tape(rng, true_wire, starts[panel]) if panel in starts else screen.make_tape(rng)
                for panel in screen.NAMES}
    if index % 2 == 0:
        wrong_kind = "independent_chart"
        alt = chart_wire(rng, tokens)
        while all(alt[i] == true_wire[i] for i in forecasts):
            alt = chart_wire(rng, tokens)
    else:
        wrong_kind = "changed_forecast"
        alt = true_wire.copy()
        offset = rng.choice(forecasts)
        i = starts[panel_b] + offset
        nearby = positive[panel_b][i - 1:i + 2]
        alt[offset] = rng.choice([glyph for glyph in range(83) if glyph not in true_wire and glyph not in nearby])
    wrong = positive.copy()
    modified = positive[panel_b].copy()
    start = starts[panel_b]
    modified[start:start + len(alt)] = alt
    for edge in (start - 1, start + len(alt)):
        neighbors = modified[max(0, edge - 1):edge] + modified[edge + 1:edge + 2]
        if modified[edge] in neighbors:
            assert edge > 0
            modified[edge] = rng.choice([glyph for glyph in range(83) if glyph not in neighbors])
    assert all(a != b for a, b in zip(modified, modified[1:]))
    wrong[panel_b] = modified
    return recipe, planted_roles, wrong_kind, positive, wrong


def control_check(terms, options, catalogue, independent):
    rng = random.Random(44440)
    controls = []
    starts = {panel: STARTS for panel in screen.NAMES}
    for trial in range(24):
        recipe, roles, kind, true, wrong = create_twin(rng, trial, terms, options)
        outcomes = []
        for tapes in (true, wrong):
            result = scan(tapes, starts, terms, options, catalogue)
            audit = scan(tapes, starts, terms, options, independent, audit=True)
            assert result == audit
            outcomes.append(result)
        passed = any(hit[0] == recipe and hit[1:5] == roles for hit in outcomes[0]["hits"])
        controls.append({"trial": trial, "recipe": recipe, "roles": roles, "wrong_kind": kind,
                         "positive": outcomes[0], "wrong": outcomes[1], "planted_transfer": passed})
    return controls


def repeated_across(halves, options):
    ordered = halves[0] + halves[1]
    for before, after in zip(ordered, ordered[1:]):
        if before == after:
            if any(units[-1] == units[0] for units in options[before]):
                return True
        elif {units[-1] for units in options[before]} & {units[0] for units in options[after]}:
            return True
    return False


def placebo_scores(terms, options, tapes, starts):
    rng = random.Random(44441)
    samples = []
    attempts = 0
    assert not repeated_across(terms, options)
    while len(samples) < 399 and attempts < 100_000:
        attempts += 1
        shuffled = tuple(tuple(rng.sample(half, len(half))) for half in terms)
        if repeated_across(shuffled, options):
            continue
        catalogue = make_catalogue(shuffled, options, kernel, tag)
        score = scan(tapes, starts, shuffled, options, catalogue)["max_score"]
        independent = make_catalogue(shuffled, options, pair_key, audit_tag)
        assert score == scan(tapes, starts, shuffled, options, independent, audit=True)["max_score"]
        samples.append({"terms": shuffled, "max_score": score})
    if len(samples) != 399:
        raise RuntimeError("mixed placebo cap; calibration UNKNOWN")
    return {"draw_attempts": attempts, "samples": samples}


def copy_ceiling(tapes, starts):
    lengths = []
    for a, b in product(starts, repeat=2):
        if a == b:
            continue
        for x, y in product(starts[a], starts[b]):
            first, second = tapes[a][x:], tapes[b][y:]
            limit = sum(1 for _ in takewhile(lambda pair: pair[0] == pair[1], zip(first, second)))
            independent = next((i for i, (p, q) in enumerate(zip(first, second)) if p != q), min(len(first), len(second)))
            assert limit == independent
            lengths.append((a, x, b, y, limit))
    return {"maximum": max(row[-1] for row in lengths), "rows": lengths}


def main():
    started = perf_counter()
    terms = tuple(tuple(word.upper() for word in half) for half in replay.source_terms())
    options = word_type_table(terms)
    catalogue = make_catalogue(terms, options, kernel, tag)
    independent = make_catalogue(terms, {word: sorted(mask_options(word)) for word in options}, pair_key, audit_tag)
    controls = control_check(terms, options, catalogue, independent)
    qualified_true = sum(row["planted_transfer"] for row in controls)
    qualified_wrong = sum(bool(row["wrong"]["hits"]) for row in controls)
    tapes, starts, _ = replay.physical()
    assert all(len(tapes[name]) >= max(modes) + 50 for name, modes in starts.items())
    early, prepared = prep(terms, options, tapes, starts, catalogue)
    forecasts = [{"site": site, "recipe": recipe, "cut": cut, "suffix": suffix,
                  "chart": [(*token, glyph) for token, glyph in sorted(chart.items())], "known": known}
                 for site, recipe, cut, suffix, chart, known in prepared]
    screen.dump(screen.BULK / "mixed_forecasts.json", forecasts)
    report = {**early, **finish(tapes, starts, prepared)}
    assert report == scan(tapes, starts, terms, options, independent, audit=True)
    placebo = placebo_scores(terms, options, tapes, starts) if report["hits"] else None
    if placebo:
        placebo["row_tails"] = [(1 + sum(row["max_score"] >= hit[-1] for row in placebo["samples"])) / 400
                                for hit in report["hits"]]
    ceiling = copy_ceiling(tapes, starts)
    minimum_tokens = sum(min(map(len, options[word])) for word in terms[0] + terms[1])
    result = {"prefix_recipes": sum(map(len, catalogue.values())), "suffix_recipes_per_prefix": 7920,
              "primary_placements": 18, "minimum_tokens": minimum_tokens, "copy_ceiling": ceiling,
              "control_true": qualified_true, "control_wrong": qualified_wrong, "controls": controls,
              "eye": report, "placebo": placebo, "seconds": perf_counter() - started}
    screen.dump(screen.RESULTS / "mixed_units.json", result)
    print(f"True roles: {qualified_true}/24, wrong twins: {qualified_wrong}/24")
    print(f"Eye {report}; mixed minimum {minimum_tokens} tokens, full-copy ceiling {ceiling['maximum']}")
    print(f"{result['seconds']:.3f}s")


if __name__ == "__main__":
    main()
