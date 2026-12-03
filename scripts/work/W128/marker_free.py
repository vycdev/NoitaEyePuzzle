"""Fit latent token placements in unmarked, phase-alternating carrier lines."""

from collections import Counter, defaultdict
from itertools import product
from math import prod
import random
import time

from alternating import new_charts
from hidden_roles import grade_sites
from replay import legal_map, physical_tokens
from screen import (ENDINGS, LETTERS, PAIRS, RESULTS, corpus_slots, draw_recipes, form,
                    only_letters, source, utc, write)
from seams import CUTS


WIDTHS = (1, 4, 8)


def chart_index(position, cut, start):
    return 2 * (position >= cut) + (start + position) % 2


def token_roles(stem, ending, start, shift):
    boundary = len(stem) + shift
    return tuple(chart_index(index, boundary, start) for index in range(len(stem + ending)))


def generate_token(stem, ending, start, key):
    roles = token_roles(stem, ending, start, 0)
    return tuple(key[role][letter] for role, letter in zip(roles, stem + ending))


def refs(slots, verse, recipes, rng, key, physical):
    reserved = {token.line for recipe in recipes for token in recipe[-2:]}
    withheld = {form(recipe[5], role) for recipe in recipes for role in range(4)}
    by_line = defaultdict(list)
    for token, stem, side, role in slots:
        if token.half == 0 and token.line not in reserved and token.word not in withheld:
            by_line[token.line].append((token, stem, ENDINGS[side][role]))
    selected = []
    for line in rng.sample(sorted(by_line), 64):
        token, stem, ending = rng.choice(by_line[line])
        assert (token.rune, line, token.start, token.stop, stem + ending) in physical
        start = len(only_letters(verse[line][:token.start]))
        selected.append((stem, ending, start, generate_token(stem, ending, start, key)))
    return selected


def relations(stem, ending, start, shift, data):
    by_role = [set(), set(), set(), set()]
    for role, pair in zip(token_roles(stem, ending, start, shift), zip(stem + ending, data)):
        by_role[role].add(pair)
    return by_role


def constraints(by_role, exterior, parity_images, audit):
    maps = [legal_map(state) for state in by_role]
    if any(table is None for table in maps):
        audit["letter_or_glyph_collision"] += 1
        return None
    required = [(set(maps[p].values()) | exterior[p]) for p in (0, 1)]
    if max(map(len, required)) > len(LETTERS):
        audit["exterior_chart_overflow"] += 1
        return None
    even = parity_images[0] | required[0] | set(maps[2].values())
    odd = parity_images[1] | required[1] | set(maps[3].values())
    if even & odd:
        audit["parity_image_collision"] += 1
        return None
    if max(len(even), len(odd)) > 41:
        audit["parity_palette_overflow"] += 1
        return None
    return maps, required, (even, odd)


def complete_maps(maps, required, images):
    seen = images[0] | images[1]
    remaining = sorted(set(range(82)) - seen)
    even = 41 - len(images[0])
    palettes = [images[0] | set(remaining[:even]), images[1] | set(remaining[even:])]
    witness = []
    for role, known in enumerate(maps):
        image = set(known.values())
        must = required[role] - image if role < 2 else set()
        left = sorted(set(LETTERS) - known.keys())
        free = sorted(palettes[role % 2] - image - must)
        addition = dict(zip(left, [*sorted(must), *free]))
        filled = {**known, **addition}
        assert len(filled) == len(set(filled.values())) == len(LETTERS)
        assert all(glyph in palettes[role % 2] for glyph in filled.values())
        witness.append(filled)
    return witness


def merge(parts):
    return [set().union(*(bundle[role] for bundle in parts)) for role in range(4)]


def images_in(lines):
    return [set().union(*(set(data[p::2]) for data, _ in lines)) for p in (0, 1)]


def independent_places(lines, widths, starts):
    on_outside = [set(), set()]
    for (data, _), n, start in zip(lines, widths, starts):
        for i, glyph in enumerate(data):
            if not start <= i < start + n:
                on_outside[i % 2].add(glyph)
    return on_outside


def placements_on_line(part, shift, envelope, width, reference, audit):
    stem, end = part
    data, lower = envelope
    count = len(stem + end)
    table_parts = []
    for start in range(lower, lower + width):
        if start + count > len(data):
            audit["placement_outside_line"] += 1
            continue
        block = data[start:start + count]
        extra = relations(stem, end, start, shift, block)
        if any(legal_map(a | b) is None for a, b in zip(extra, reference)):
            audit["single_line_relation_rejected"] += 1
            continue
        exterior = [set(data[p:start:2]) | set(data[start + count + ((p - start - count) % 2)::2])
                    for p in (0, 1)]
        table_parts.append((start, extra, exterior))
    return table_parts


def independent_starts(part, shift, envelope, width, reference):
    stem, end = part
    data, lower = envelope
    text = stem + end
    matching = []
    for start in range(lower, min(lower + width, len(data) - len(text) + 1)):
        grouped = [items.copy() for items in reference]
        position = start
        switch = start + len(stem) + shift
        for letter in text:
            row = 2 * (position >= switch) + position % 2
            grouped[row].add((letter, data[position]))
            position += 1
        if all(len({letter for letter, _ in items}) == len({name for _, name in items}) == len(items)
               for items in grouped):
            matching.append(start)
    return matching


def check_physical(whole, proposals, starts, shift, key):
    for (data, _), (stem, end), start in zip(whole, proposals, starts):
        inverses = [{name: letter for letter, name in table.items()} for table in key[:2]]
        first = [inverses[i % 2][name] for i, name in enumerate(data[:start])]
        last_start = start + len(stem + end)
        last = [inverses[(last_start + i) % 2][name] for i, name in enumerate(data[last_start:])]
        text = first + list(stem + end) + last
        out_roles = [i % 2 for i in range(len(data))]
        out_roles[start:last_start] = token_roles(stem, end, start, shift)
        assert tuple(key[role][char] for role, char in zip(out_roles, text)) == data


def place(proposals, shift, lines, width, reference, images, audit):
    option_lists = [placements_on_line(part, shift, envelope, width, reference, audit)
                    for part, envelope in zip(proposals, lines)]
    independent = [independent_starts(part, shift, envelope, width, reference)
                   for part, envelope in zip(proposals, lines)]
    assert independent == [[item[0] for item in choices] for choices in option_lists]
    audit["line_option_lists_replayed"] += len(independent)
    if not all(option_lists):
        return
    lengths = [len(stem + end) for stem, end in proposals]
    enumerated = 0
    for combination in product(*option_lists):
        enumerated += 1
        audit["joint_placements"] += 1
        starts = tuple(option[0] for option in combination)
        exterior = [set().union(*(option[2][parity] for option in combination)) for parity in (0, 1)]
        assert exterior == independent_places(lines, lengths, starts)
        by_role = merge([reference, *(option[1] for option in combination)])
        audited = [reference]
        for (cipher, _), (stem, ending), start in zip(lines, proposals, starts):
            offsets = [(2 * (i >= start + len(stem) + shift) + i % 2, letter, cipher[i])
                       for i, letter in enumerate(stem + ending, start=start)]
            audited.append([{(letter, glyph) for role, letter, glyph in offsets if role == state}
                            for state in range(4)])
        assert by_role == merge(audited)
        state = constraints(by_role, exterior, images, audit)
        if state is None:
            continue
        maps, _, _ = state
        full = complete_maps(*state)
        check_physical(lines, proposals, starts, shift, full)
        audit["fully_replayed_placements"] += 1
        yield starts, maps, full
    assert enumerated == prod(map(len, independent))


def possible_words(bases, harmony):
    for (weak_one, _), (weak_two, _) in product(*(grade_sites(base) for base in bases)):
        rows = ((bases[0], weak_one), (bases[1], weak_two))
        for a, b in PAIRS:
            for left, right in ((a, b), (b, a)):
                yield tuple((rows[row][role != 1], ENDINGS[harmony][role])
                            for row, role in ((0, left), (0, right), (1, left), (1, right)))


def predict(bases, harmony, envelopes, width, calibrations, audit):
    observed_images = images_in(envelopes)
    viable = []
    for words in possible_words(bases, harmony):
        for shift, (reference, reference_images) in calibrations.items():
            images = tuple(observed_images[p] | reference_images[p] for p in (0, 1))
            for starts, tables, witness in place(words[:3], shift, envelopes, width, reference, images, audit):
                stem, ending = words[3]
                text = stem + ending
                arrays = []
                completions = []
                for phase in (0, 1):
                    roles = token_roles(stem, ending, phase, shift)
                    projected = tuple(tables[role].get(letter) for role, letter in zip(roles, text))
                    complete = tuple(witness[role][letter] for role, letter in zip(roles, text))
                    assert all(a is None or a == b for a, b in zip(projected, complete))
                    arrays.append(projected)
                    completions.append(complete)
                assert all(a != b for a, b in zip(*completions))
                viable.append((starts, shift, text, *arrays))
    if not viable:
        return "inconsistent", viable, None
    if any(None in phase0 or None in phase1 for _, _, _, phase0, phase1 in viable):
        return "uncovered", viable, None
    unanimous = {entry[2:] for entry in viable}
    if len(unanimous) != 1:
        return "ambiguous", viable, None
    return "predicted", viable, next(iter(unanimous))


def planted_carriers(verse, recipes, key):
    result = []
    for _, _, _, _, role, row, _, carrier in recipes:
        line = verse[carrier.line]
        prefix, after = only_letters(line[:carrier.start]), only_letters(line[carrier.stop:])
        stem = row[0 if role == 1 else 1]
        ending = ENDINGS[row[2]][role]
        plain = prefix + stem + ending + after
        start = len(prefix)
        token = generate_token(stem, ending, start, key)
        width = len(stem + ending)
        postfix_start = start + width
        front = tuple(key[pos % 2][char] for pos, char in enumerate(prefix))
        tail = tuple(key[(pos + postfix_start) % 2][char] for pos, char in enumerate(after))
        printed = front + token + tail
        assert all(a != b for a, b in zip(printed, printed[1:]))
        plain_key = []
        reversed_charts = [{glyph: char for char, glyph in part.items()} for part in key]
        for position, glyph in enumerate(printed):
            chart = position % 2 + 2 * (start + len(stem) <= position < postfix_start)
            plain_key.append(reversed_charts[chart][glyph])
        assert "".join(plain_key) == plain
        result.append((printed, start, stem + ending, token))
    return result


def run():
    verse, tokens = source()
    _, checked = physical_tokens()
    checked = set(checked)
    slots = corpus_slots(tokens)
    totals = {width: Counter() for width in WIDTHS}
    audit = Counter()
    witness = {}
    for seed in range(1287001, 1287065):
        rng = random.Random(seed)
        recipes = draw_recipes(tokens, slots, rng)
        key = new_charts(rng)
        calibration = refs(slots, verse, recipes, rng, key, checked)
        calibration_images = tuple({glyph for _, _, start, data in calibration for at, glyph in
                                    enumerate(data, start=start) if at % 2 == parity}
                                   for parity in (0, 1))
        legal_cuts = {}
        for shift in CUTS:
            merged = merge([relations(stem, ending, start, shift, data)
                            for stem, ending, start, data in calibration])
            if constraints(merged, [set(), set()], calibration_images, audit):
                legal_cuts[shift] = merged, calibration_images
        assert 0 in legal_cuts
        arrays = planted_carriers(verse, recipes, key)
        audit["carrier_glyphs"] += sum(len(printed) for printed, *_ in arrays)
        for width in WIDTHS:
            tally = Counter()
            for i in range(64, 128, 4):
                first, second = recipes[i][5], recipes[i + 2][5]
                target = arrays[i + 3]
                base = first[0], second[0]
                four = arrays[i:i + 4]
                clues = [(data, start // width * width) for data, start, _, _ in four]
                status, alternatives, forecast = predict(base, first[2], clues[:3], width, legal_cuts, audit)
                planted_starts = tuple(cell[1] for cell in four[:3])
                parity = target[1] % 2
                assert any(starts == planted_starts and shift == 0 and text == target[2]
                           and all(x is None or x == y for x, y in zip(names[parity], target[3]))
                           for starts, shift, text, *names in alternatives)
                if forecast:
                    word, even, odd = forecast
                    assert all(a != b for a, b in zip(even, odd))
                    outcome = "exact" if (word, forecast[1 + parity]) == target[2:] else "wrong"
                    tally[f"true {outcome}"] += 1
                    tally["parity-conditional ambiguity"] += 1
                else:
                    tally[f"true {status}"] += 1
                    witness.setdefault(width, {"seed": seed, "grid": i // 4 - 15, "reason": status,
                                               "distinct_starts": len({a[0] for a in alternatives}),
                                               "lawful_interpretations": len(alternatives)})
                alt_status, _, alt_forecast = predict(base, first[2], [*clues[:2], clues[3]],
                                                      width, legal_cuts, audit)
                tally[f"crossed {'forecast' if alt_forecast else alt_status}"] += 1
            tally["true qualifiers"] = int(tally["true exact"] >= 12 and tally["true wrong"] == 0)
            tally["crossed qualifiers"] = int(tally["crossed forecast"] >= 12)
            totals[width].update(tally)
    return {"by_width": totals, "audits": audit, "first_problems": witness,
            "qualified_widths": [width for width in WIDTHS if totals[width]["true qualifiers"] >= 48
                                 and totals[width]["crossed qualifiers"] <= 8]}


if __name__ == "__main__":
    began = utc()
    start = time.monotonic()
    report = run()
    report.update(followup="J", started_utc=began, finished_utc=utc(), seconds=time.monotonic() - start)
    write(RESULTS / "marker_free.json", report)
    print(report["qualified_widths"], report["audits"])
    for width, counts in report["by_width"].items():
        print(width, counts)
