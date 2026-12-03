"""Predict a fourth token with its cuts, ending roles, and grade sites withheld."""

from collections import Counter, defaultdict
from itertools import product
import random
import time

from replay import legal_map, physical_tokens
from screen import (ENDINGS, PAIRS, RESULTS, corpus_slots, draw_recipes, form,
                    grade_changes, source, utc, write)
from seams import CUTS, charts, extend_charts, fit, forecast, samples, verify


RUNGS = (0, 8, 24, 64)


def grade_sites(strong):
    return [(left + light + right, (left, heavy, light, right))
            for left, heavy, light, right in grade_changes(strong)]


def word_layouts(bases, side, observations):
    sizes = tuple(map(len, observations))
    for (weak_one, site_one), (weak_two, site_two) in product(*(grade_sites(base) for base in bases)):
        rows = ((bases[0], weak_one), (bases[1], weak_two))
        for pair in PAIRS:
            for first, second in (pair, pair[::-1]):
                proposals = tuple((rows[row][role != 1], ENDINGS[side][role])
                                  for row, role in ((0, first), (0, second), (1, first), (1, second)))
                if tuple(len(stem) + len(ending) for stem, ending in proposals[:3]) == sizes:
                    yield (first, second, site_one, site_two), proposals


def constrain(parts, encodings, shift, calibration):
    relation = [dict(chart) for chart in calibration]
    inverse = [{glyph: char for char, glyph in chart.items()} for chart in calibration]
    consistent = True
    for (stem, ending), observed in zip(parts, encodings):
        bound = len(stem) + shift
        for pos, (char, glyph) in enumerate(zip(stem + ending, observed)):
            part = int(pos >= bound)
            consistent &= (relation[part].get(char, glyph) == glyph
                           and inverse[part].get(glyph, char) == char)
            relation[part][char] = glyph
            inverse[part][glyph] = char
    return relation if consistent else None


def alternative_fit(parts, encodings, shift, calibration):
    left = set(calibration[0].items())
    right = set(calibration[1].items())
    for (stem, ending), glyphs in zip(parts, encodings):
        text = stem + ending
        cut = len(stem) + shift
        left.update(zip(text[:cut], glyphs[:cut]))
        right.update(zip(text[cut:], glyphs[cut:]))
    charts_by_side = [legal_map(left), legal_map(right)]
    return charts_by_side if all(chart is not None for chart in charts_by_side) else None


def check_completion(partial, parts, encodings, shift, target, stats):
    witness = extend_charts(partial)
    for (stem, end), output in zip(parts, encodings):
        assert forecast(witness, stem, end, shift) == output
    stem, end = target
    sealed = forecast(partial, stem, end, shift)
    if None in sealed:
        ix = sealed.index(None)
        role = int(ix >= len(stem) + shift)
        char = (stem + end)[ix]
        witness_glyphs = set(witness[role].values())
        other = dict(witness[role])
        other[char] = min(set(range(82)) - witness_glyphs)
        alternative = witness.copy()
        alternative[role] = other
        assert all(forecast(alternative, old_stem, old_end, shift) == output
                   for (old_stem, old_end), output in zip(parts, encodings))
        assert forecast(witness, stem, end, shift) != forecast(alternative, stem, end, shift)
        stats["distinct_full_completions"] += 1
    stats["legal_completion_replays"] += 1
    return sealed


def infer(bases, side, observed, calibrations, stats):
    states = []
    for semantic, proposals in word_layouts(bases, side, observed):
        for shift, tables in calibrations.items():
            if tables is None:
                continue
            partial = constrain(proposals[:3], observed, shift, tables)
            assert partial == alternative_fit(proposals[:3], observed, shift, tables)
            stats["candidate_checks"] += 1
            if partial is not None:
                target = proposals[3]
                codes = check_completion(partial, proposals[:3], observed, shift, target, stats)
                states.append((semantic, shift, "".join(target), codes))
    if not states:
        return "inconsistent", states, None
    if any(None in codes for _, _, _, codes in states):
        return "uncovered", states, None
    keys = {(word, codes) for _, _, word, codes in states}
    if len(keys) != 1:
        return "ambiguous", states, None
    return "forecast", states, next(iter(keys))


def references(slots, recipes, rng, key, physical):
    reserved = {token.line for recipe in recipes for token in recipe[-2:]}
    withheld = {form(recipe[5], role) for recipe in recipes for role in range(4)}
    by_line = defaultdict(list)
    for token, stem, side, role in slots:
        if token.half == 0 and token.line not in reserved and token.word not in withheld:
            by_line[token.line].append((token, stem, ENDINGS[side][role]))
    result = []
    for line in rng.sample(sorted(by_line), RUNGS[-1]):
        token, stem, ending = rng.choice(by_line[line])
        assert (token.rune, line, token.start, token.stop, stem + ending) in physical
        glyphs = forecast(key, stem, ending, 0)
        result.append((f"ref-{line}", stem, ending, glyphs, line))
    return result


def check_planted_token(enc, key, stats):
    _, stem, ending, glyphs, _ = enc
    inverse = [{name: letter for letter, name in chart.items()} for chart in key]
    assert "".join(inverse[0][name] for name in glyphs[:len(stem)]) == stem
    assert "".join(inverse[1][name] for name in glyphs[len(stem):]) == ending
    stats["fully_inverted_plant_tokens"] += 1


def record(counters, arm, states, status, forecasted, truth):
    if forecasted is not None:
        status = "exact" if forecasted == truth else "wrong"
        counters[f"{arm} cut-unique"] += len({shift for _, shift, _, _ in states}) == 1
        counters[f"{arm} interpretation-unique"] += len(states) == 1
    counters[f"{arm} {status}"] += 1
    return status


def run():
    _, tokens = source()
    _, physical = physical_tokens()
    slots = corpus_slots(tokens)
    physical = set(physical)
    counts = {rung: Counter() for rung in RUNGS}
    stats = Counter()
    witness = {}
    for seed in range(1284001, 1284065):
        rng = random.Random(seed)
        recipes = draw_recipes(tokens, slots, rng)
        key = charts(rng)
        refs = references(slots, recipes, rng, key, physical)
        encrypted = samples(recipes, key)
        for token in [*refs, *encrypted]:
            check_planted_token(token, key, stats)
        for rung in RUNGS:
            stats_for_packet = [Counter(), Counter()]
            tables = {}
            for shift in CUTS:
                learned, conflict = fit(refs[:rung], shift)
                verify(refs[:rung], shift, learned, conflict)
                tables[shift] = learned
                counts[rung][f"cut {shift} calibration refuted"] += conflict is not None
            for i in range(0, len(recipes), 4):
                group = recipes[i:i + 4]
                left, right = group[0][5], group[2][5]
                bases = left[0], right[0]
                side = left[2]
                true_semantics = group[0][4], group[1][4], left[3:], right[3:]
                half = group[0][0]
                packet = encrypted[i:i + 4]
                clear = ["".join((cell[1], cell[2])) for cell in packet]
                code = [cell[3] for cell in packet]
                estimator_input = tuple(code[:3])
                crossed = tuple(code[:2] + code[3:])
                # The hidden-only arm has exactly the same predictor input.
                hidden_only_input = tuple(code[:2] + code[2:3])
                assert estimator_input == hidden_only_input and code[2] != code[3]
                status, allowed, predicted = infer(bases, side, estimator_input, tables, stats)
                assert any(semantic == true_semantics and shift == 0 and word == clear[3]
                           and all(x is None or x == y for x, y in zip(names, code[3]))
                           for semantic, shift, word, names in allowed)
                arm = stats_for_packet[half]
                record(arm, "true", allowed, status, predicted, (clear[3], code[3]))
                record(arm, "hidden-only", allowed, status, predicted, (clear[2], code[2]))
                alt_status, alt_allowed, alt_predicted = infer(bases, side, crossed, tables, stats)
                record(arm, "crossed", alt_allowed, alt_status, alt_predicted, (clear[2], code[2]))
                if predicted is not None and alt_predicted is None:
                    witness.setdefault(rung, {"seed": seed, "family": half + 1, "raw_three": estimator_input,
                                              "predicted": predicted, "crossed_three": crossed,
                                              "crossed_status": alt_status, "bases": bases})
            for half, data in enumerate(stats_for_packet, 1):
                counts[rung].update({f"family {half} {key}": value for key, value in data.items()})
            counts[rung]["true qualifiers"] += all(s["true exact"] >= 12 and not s["true wrong"]
                                                   for s in stats_for_packet)
            counts[rung]["crossed qualifiers"] += all(s["crossed exact"] + s["crossed wrong"] >= 12
                                                      for s in stats_for_packet)
    rung = next((rung for rung, score in counts.items()
                 if score["true qualifiers"] >= 48 and score["crossed qualifiers"] <= 8), None)
    return {"rungs": RUNGS, "counts": counts, "audit": stats, "first_qualified_rung": rung,
            "examples": witness}


if __name__ == "__main__":
    started = utc()
    begin = time.monotonic()
    result = run()
    result.update(followup="F", started_utc=started, finished_utc=utc(), seconds=time.monotonic() - begin)
    write(RESULTS / "hidden_roles.json", result)
    print(result["first_qualified_rung"], result["audit"])
    for rung, scores in result["counts"].items():
        print(rung, scores["true qualifiers"], scores["crossed qualifiers"],
              scores["family 1 true exact"], scores["family 2 true exact"],
              scores["family 1 crossed inconsistent"], scores["family 2 crossed inconsistent"])
