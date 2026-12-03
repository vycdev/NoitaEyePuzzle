"""Use phase-specific role charts to encode consecutive doubled letters."""

from collections import Counter
from itertools import combinations, permutations, product
import random
import time

from hidden_roles import infer as scalar_infer
from hidden_roles import references, word_layouts
from replay import legal_map, physical_tokens
from screen import (LETTERS, RESULTS, corpus_slots, draw_recipes, mask_table,
                    only_letters, possible_rows, source, utc, write)
from seams import CUTS, charts, fit, samples
from source_followups import enumerate_grids, grid_words


RUNGS = (0, 8, 24, 64)
ALPHABET = frozenset(range(82))


def charts_and_palettes(rng):
    ordered = rng.sample(range(82), 82)
    sets = ordered[:41], ordered[41:]
    maps = tuple(dict(zip(LETTERS, rng.sample(sets[i % 2], len(LETTERS)))) for i in range(4))
    return maps, sets


def new_charts(rng):
    maps, _ = charts_and_palettes(rng)
    return maps


def encode(text, cut, key):
    return tuple(key[2 * (position >= cut) + (position % 2)][char]
                 for position, char in enumerate(text))


def contains_double(data):
    return any(a == b for a, b in zip(data, data[1:]))


def contains_run(data):
    return len([i for i in range(1, len(data)) if data[i - 1:i] == data[i:i + 1]]) != 0


def direct_fit(parts, shift, old):
    maps = [dict(chart) for chart in old]
    inverses = [{glyph: char for char, glyph in chart.items()} for chart in maps]
    palettes = [set(inverses[0]) | set(inverses[2]), set(inverses[1]) | set(inverses[3])]
    for stem, ending, output in parts:
        split = len(stem) + shift
        for i, (letter, glyph) in enumerate(zip(stem + ending, output)):
            part = 2 * (i >= split) + i % 2
            parity = i % 2
            if (glyph in palettes[1 - parity] or maps[part].get(letter, glyph) != glyph
                    or inverses[part].get(glyph, letter) != letter):
                return None
            palettes[parity].add(glyph)
            if len(palettes[parity]) > 41:
                return None
            maps[part][letter] = glyph
            inverses[part][glyph] = letter
    return maps


def relation_fit(parts, shift, old):
    charts_by_relation = [set(chart.items()) for chart in old]
    for stem, ending, output in parts:
        text = stem + ending
        boundary = len(stem) + shift
        for parity in (0, 1):
            step = 2
            forward = tuple(zip(text[parity:boundary:step], output[parity:boundary:step]))
            offset = boundary + ((parity - boundary) % 2)
            back = tuple(zip(text[offset::step], output[offset::step]))
            charts_by_relation[parity].update(forward)
            charts_by_relation[2 + parity].update(back)
    maps = [legal_map(relation) for relation in charts_by_relation]
    if any(chart is None for chart in maps):
        return None
    even = set(maps[0].values()) | set(maps[2].values())
    odd = set(maps[1].values()) | set(maps[3].values())
    return maps if not even & odd and max(len(even), len(odd)) <= 41 else None


def partition(maps):
    seen = [set(maps[p].values()) | set(maps[2 + p].values()) for p in (0, 1)]
    free = sorted(ALPHABET - seen[0] - seen[1])
    even_extra = 41 - len(seen[0])
    return seen[0] | set(free[:even_extra]), seen[1] | set(free[even_extra:])


def completion(maps):
    palettes = partition(maps)
    assert len(palettes[0]) == len(palettes[1]) == 41 and not palettes[0] & palettes[1]
    full = []
    for i, partial in enumerate(maps):
        open_glyphs = sorted(palettes[i % 2] - set(partial.values()))
        unassigned = sorted(set(LETTERS) - partial.keys())
        full.append({**partial, **dict(zip(unassigned, open_glyphs))})
        assert len(full[-1]) == len(set(full[-1].values())) == len(LETTERS)
    return full, palettes


def checked_fit(parts, shift, old, audit):
    answer = direct_fit(parts, shift, old)
    assert answer == relation_fit(parts, shift, old)
    audit["partial_fit_replays"] += 1
    if answer is None:
        return None
    full, palettes = completion(answer)
    for stem, ending, output in parts:
        assert encode(stem + ending, len(stem) + shift, full) == output
    audit["constructive_completions"] += 1
    return answer, full, palettes


def blind_alternating(bases, side, observations, references_by_cut, audit):
    cases = []
    for semantic, proposals in word_layouts(bases, side, observations):
        records = [(*word, actual) for word, actual in zip(proposals[:3], observations)]
        for shift, tables in references_by_cut.items():
            if tables is None:
                continue
            fitted = checked_fit(records, shift, tables, audit)
            if fitted is None:
                continue
            charts_for_cut, full, palettes = fitted
            stem, last = proposals[3]
            text = stem + last
            bound = len(stem) + shift
            codes = tuple(charts_for_cut[2 * (pos >= bound) + pos % 2].get(char)
                          for pos, char in enumerate(text))
            if None in codes:
                i = codes.index(None)
                state = 2 * (i >= bound) + i % 2
                available = sorted(palettes[state % 2] - set(full[state].values()))
                changes = full.copy()
                changes[state] = {**full[state], text[i]: available[0]}
                assert encode(text, bound, full) != encode(text, bound, changes)
                assert all(encode(a + b, len(a) + shift, changes) == target for a, b, target in records)
                audit["two_completions_for_uncovered_row"] += 1
            cases.append((semantic, shift, text, codes))
    if not cases:
        return "inconsistent", cases, None
    if any(None in codes for _, _, _, codes in cases):
        return "uncovered", cases, None
    possible = {(text, output) for _, _, text, output in cases}
    if len(possible) != 1:
        return "ambiguous", cases, None
    return "forecast", cases, next(iter(possible))


def toy():
    realizable = set()
    labels = frozenset(range(4))
    for a in combinations(labels, 2):
        b = labels - set(a)
        roles = [tuple(permutations(a)), tuple(permutations(b))]
        for full in product(*[roles[i % 2] for i in range(4)]):
            vector = sum(full, ())
            for presence in range(1 << 8):
                realizable.add(tuple(glyph if presence & (1 << pos) else None
                                     for pos, glyph in enumerate(vector)))
    accepted = 0
    cases = 0
    for placements in product([None, 0, 1, 2, 3], repeat=8):
        chunks = [set(placements[i:i + 2]) - {None} for i in range(0, 8, 2)]
        even = chunks[0] | chunks[2]
        odd = chunks[1] | chunks[3]
        injective = all(len(chunk) == sum(v is not None for v in placements[2 * i:2 * i + 2])
                        for i, chunk in enumerate(chunks))
        viable = injective and not even & odd and len(even) <= 2 and len(odd) <= 2
        assert viable == (placements in realizable)
        accepted += viable
        cases += 1
    return {"cases": cases, "legal": accepted}


def mandatory_doubling(verse_slots, grid_rows):
    stats = Counter()
    for row in grid_rows:
        heavy, light = row[-3:-1]
        assert len(set(heavy)) == 1 or len(set(light)) == 1
        assert contains_double(row[0]) or contains_double(row[1])
        assert contains_run(row[0]) or contains_run(row[1])
        stats["potential_grade_rows"] += 1
    for grid in enumerate_grids(mask_table(verse_slots), grid_rows):
        crossed_grade = 1 in grid[-2:]
        words = grid_words(grid)
        widths = tuple(1 if role < 2 else 3 for role in grid[2:]) * 2
        elements = [(word[:-width], word[-width:]) for word, width in zip(words, widths)]
        has_double = any(contains_double(stem) or contains_double(end) for stem, end in elements)
        assert has_double == any(contains_run(stem) or contains_run(end) for stem, end in elements)
        if crossed_grade:
            assert any(contains_double(stem) for stem, _ in elements)
        stats["pooled grids"] += 1
        stats["pooled grids within-role double"] += has_double
        stats["pooled grids crossing grades"] += crossed_grade
    return stats


def add_result(counts, arm, prediction, actual, has_model):
    if prediction is None:
        counts[f"{arm} abstained"] += 1
    else:
        counts[f"{arm} exact" if prediction == actual else f"{arm} wrong"] += 1
    counts[f"{arm} has-model"] += has_model


def run():
    verse, tokens = source()
    _, physical = physical_tokens()
    physical = set(physical)
    all_slots = corpus_slots(tokens)
    corpus = mandatory_doubling(all_slots, possible_rows(mask_table(all_slots)))
    counts = {rung: Counter() for rung in RUNGS}
    audit = Counter()
    samples_of_deficit = {}
    for seed in range(1285001, 1285065):
        rng = random.Random(seed)
        recipes = draw_recipes(tokens, all_slots, rng)
        flat_key = charts(rng)
        phase = new_charts(rng)
        known = references(all_slots, recipes, rng, flat_key, physical)
        flat = samples(recipes, flat_key)
        raw = []
        for (_, stem, ending, flat_glyphs, line), recipe in zip(flat, recipes):
            phased_glyphs = encode(stem + ending, len(stem), phase)
            raw.append(phased_glyphs)
            second = contains_run(phased_glyphs)
            assert not contains_double(phased_glyphs) and not second
            if contains_double(stem) or contains_double(ending):
                assert contains_double(flat_glyphs)
            prefix = only_letters(verse[line][:recipe[-1].start])
            postfix = only_letters(verse[line][recipe[-1].stop:])
            printed = (*encode(prefix, len(prefix), phase), 82, *phased_glyphs, 82,
                       *encode(postfix, len(postfix), phase))
            assert not contains_double(printed) and not contains_run(printed)
            audit["physical_cells"] += len(printed)
            audit["flat_scalars_with_double"] += contains_run(flat_glyphs)
            audit["phased_tokens"] += 1
        for rung in RUNGS:
            scalar = {shift: fit(known[:rung], shift)[0] for shift in CUTS}
            calibrations = {}
            records = [(stem, end, encode(stem + end, len(stem), phase))
                       for _, stem, end, _, _ in known[:rung]]
            for shift in CUTS:
                state = checked_fit(records, shift, ({}, {}, {}, {}), audit)
                calibrations[shift] = state[0] if state is not None else None
            outcomes = [Counter(), Counter()]
            for i in range(0, len(recipes), 4):
                r1, r2 = recipes[i][5], recipes[i + 2][5]
                bases = r1[0], r2[0]
                side = r1[2]
                half = recipes[i][0]
                g = raw[i:i + 4]
                truth = (flat[i + 3][1] + flat[i + 3][2], g[3])
                reversed_truth = (flat[i + 2][1] + flat[i + 2][2], g[2])
                _, alignments, phased = blind_alternating(bases, side, g[:3], calibrations, audit)
                assert any(shift == 0 and text == truth[0]
                           and all(x is None or x == y for x, y in zip(names, truth[1]))
                           for _, shift, text, names in alignments)
                _, cross_alignments, crossed = blind_alternating(bases, side, [*g[:2], g[3]], calibrations, audit)
                _, flat_alignments, flat_guess = scalar_infer(bases, side, [cell[3] for cell in flat[i:i + 3]],
                                                              scalar, audit)
                add_result(outcomes[half], "phase", phased, truth, bool(alignments))
                add_result(outcomes[half], "crossed", crossed, reversed_truth, bool(cross_alignments))
                add_result(outcomes[half], "flat", flat_guess, (truth[0], flat[i + 3][3]), bool(flat_alignments))
                if phased is None and flat_guess is not None and rung not in samples_of_deficit:
                    samples_of_deficit[rung] = {"seed": seed, "family": half + 1, "stems": bases,
                                                "phase": g[:3], "phased_interpretations": alignments}
            for half, data in enumerate(outcomes, 1):
                counts[rung].update({f"family {half} {key}": value for key, value in data.items()})
            for arm in ("phase", "crossed", "flat"):
                qualifiers = all(o[f"{arm} exact"] >= 12 and o[f"{arm} wrong"] == 0 for o in outcomes)
                if arm == "crossed":
                    qualifiers = all(o["crossed exact"] + o["crossed wrong"] >= 12 for o in outcomes)
                counts[rung][f"{arm} qualifiers"] += qualifiers
    qualified = next((r for r in RUNGS if counts[r]["phase qualifiers"] >= 48
                      and counts[r]["crossed qualifiers"] <= 8), None)
    return {"corpus_doubling": corpus, "counts": counts, "audit": audit, "first_qualified_rung": qualified,
            "toy": toy(), "examples": samples_of_deficit}


if __name__ == "__main__":
    started = utc()
    begin = time.monotonic()
    result = run()
    result.update(followup="G", started_utc=started, finished_utc=utc(), seconds=time.monotonic() - begin)
    write(RESULTS / "alternating.json", result)
    print(result["first_qualified_rung"], result["corpus_doubling"], result["audit"], result["toy"])
    for rung, counts in result["counts"].items():
        print(rung, counts["phase qualifiers"], counts["crossed qualifiers"], counts["flat qualifiers"])
