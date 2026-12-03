"""Fit three adjacent cuts, give physical conflicts, and construct chart aliases."""

import argparse
from collections import Counter
from itertools import permutations, product
import random
import time

from replay import legal_map
from screen import (BULK, ENDINGS, LETTERS, RESULTS, VOWELS, anchor_pools, corpus_slots,
                    draw_recipes, read, source, utc, write)


CUTS = (-1, 0, 1)


def samples(recipes, maps):
    rows = []
    for half, grid, u, v, role, row, _, carrier in recipes:
        stem = row[0 if role == 1 else 1]
        ending = ENDINGS[row[2]][role]
        coords = (half, grid, u, v)
        glyphs = tuple(maps[0][char] for char in stem) + tuple(maps[1][char] for char in ending)
        rows.append((coords, stem, ending, glyphs, carrier.line))
    return rows


def charts(rng):
    return tuple(dict(zip(LETTERS, rng.sample(range(82), len(LETTERS)))) for _ in range(2))


def compatible_suffix(ordinary, rng):
    table = {vowel: ordinary[vowel] for vowel in "AÄ"}
    allowable = sorted(set(range(82)) - {ordinary[vowel] for vowel in VOWELS})
    table.update(zip("NST", rng.sample(allowable, 3)))
    left = [letter for letter in LETTERS if letter not in table]
    open_glyphs = sorted(set(range(82)) - set(table.values()))
    table.update(zip(left, rng.sample(open_glyphs, len(left))))
    return table


def bridges(recipes, pools):
    used = {token.line for recipe in recipes for token in recipe[-2:]}
    selected = []
    for vowel, side in (("A", "back"), ("Ä", "front")):
        anchors = ((token, row) for row, token in pools[0, side]
                   if row[0][-1] == vowel and vowel in row[0][:-1])
        first = min((entry for entry in anchors if entry[0].line not in used),
                    key=lambda entry: (entry[0].line, entry[0].start, entry[1]), default=None)
        if first is None:
            break
        token, row = first
        assert token.half == 0 and token.word == row[0] + vowel
        used.add(token.line)
        selected.append((token, row[0], vowel))
    return selected


def separated_bridges(recipes, slots):
    used = {token.line for recipe in recipes for token in recipe[-2:]}
    selected = []
    for vowel in "AÄ":
        matching = ((token, stem, "N") for token, stem, _, role in slots
                    if token.half == 0 and role == 0 and stem.endswith(vowel) and token.line not in used)
        first = next(matching, None)
        if first is None:
            break
        token, _, _ = first
        selected.append(first)
        used.add(token.line)
    return selected


def physical_bridge_examples(found, maps, verse):
    result = []
    for i, (token, stem, vowel) in enumerate(found):
        assert verse[token.line][token.start:token.stop] == stem + vowel == token.word
        encoded = tuple(maps[0][letter] for letter in stem) + (maps[1][vowel],)
        result.append((f"bridge-{i + 1}", stem, vowel, encoded, token.line))
    return result


def fit(records, shift):
    letters = [{}, {}]
    glyphs = [{}, {}]
    for label, stem, ending, data, line in records:
        boundary = len(stem) + shift
        for i, (char, glyph) in enumerate(zip(stem + ending, data)):
            part = int(i >= boundary)
            witness = (label, i, char, glyph, line)
            earlier = letters[part].get(char)
            if earlier is not None and earlier[3] != glyph:
                return None, (part, "letter", earlier, witness)
            earlier = glyphs[part].get(glyph)
            if earlier is not None and earlier[2] != char:
                return None, (part, "glyph", earlier, witness)
            letters[part].setdefault(char, witness)
            glyphs[part].setdefault(glyph, witness)
    return tuple({char: item[3] for char, item in table.items()} for table in letters), None


def independent_fit(records, shift):
    by_cut = [set(), set()]
    for _, stem, ending, glyphs, _ in records:
        chars = stem + ending
        for chart, span in enumerate((slice(None, len(stem) + shift), slice(len(stem) + shift, None))):
            by_cut[chart].update(zip(chars[span], glyphs[span]))
    return tuple(legal_map(relation) for relation in by_cut)


def extend_charts(maps):
    complete = []
    for part in maps:
        available = sorted(set(range(82)) - set(part.values()))
        unassigned = sorted(set(LETTERS) - part.keys())
        complete.append({**part, **dict(zip(unassigned, available))})
        assert len(complete[-1]) == len(set(complete[-1].values())) == len(LETTERS)
    return complete


def forecast(maps, stem, ending, shift):
    joined = stem + ending
    boundary = len(stem) + shift
    return tuple(maps[0].get(letter) for letter in joined[:boundary]) + tuple(
        maps[1].get(letter) for letter in joined[boundary:])


def verify(records, shift, learned, contradiction):
    oracle = independent_fit(records, shift)
    if learned is None:
        part, reason, earlier, later = contradiction
        by_label = {record[0]: record for record in records}
        for label, pos, char, glyph, line in (earlier, later):
            _, stem, ending, data, physical = by_label[label]
            assert (stem + ending)[pos] == char and data[pos] == glyph and line == physical
            assert int(pos >= len(stem) + shift) == part
        assert oracle[part] is None
        assert (earlier[2] == later[2] and earlier[3] != later[3] if reason == "letter"
                else earlier[2] != later[2] and earlier[3] == later[3])
        return
    assert learned == oracle
    witness = extend_charts(learned)
    for _, stem, ending, glyphs, _ in records:
        assert forecast(witness, stem, ending, shift) == glyphs


def classify(maps, shift, target):
    if maps is None:
        return "conflict"
    _, stem, ending, observed, _ = target
    proposal = forecast(maps, stem, ending, shift)
    cut = len(stem) + shift
    row_replay = tuple(map(maps[0].get, (stem + ending)[:cut])) + tuple(
        map(maps[1].get, (stem + ending)[cut:]))
    assert proposal == row_replay
    if None in proposal:
        return "uncovered"
    return "exact" if proposal == observed else "wrong"


def original_alias():
    packet = read(BULK / "answers.json")
    all_cells = []
    for answer in packet["cells"]:
        row, role = answer["row"], answer["role"]
        end = ENDINGS[row[2]][role]
        full = answer["spelling"]
        record = (answer["id"], full[:-len(end)], end, tuple(answer["glyphs"]), answer["carrier"]["line"])
        all_cells.append(record)
    train = [row for row in all_cells if row[0].startswith("1:") and not row[0].endswith("11")]
    visible = {}
    for shift in CUTS:
        learned, contradiction = fit(train, shift)
        verify(train, shift, learned, contradiction)
        answers, all_conflict = fit(all_cells, shift)
        verify(all_cells, shift, answers, all_conflict)
        receipt = {"training_conflict": contradiction, "all_cell_conflict": all_conflict,
                   "known": [len(chart) for chart in learned] if learned else None}
        if answers:
            receipt["full_compatible_charts"] = extend_charts(answers)
        visible[shift] = receipt
    return visible


def toy_oracle():
    symbols = "ABC"
    full_charts = tuple(dict(zip(symbols, perm)) for perm in permutations(range(4), 3))
    words = [(first + second, first) for first, second in product(symbols, repeat=2)]
    checked = Counter()
    full_mask = (1 << len(full_charts)) - 1
    for true_left, true_right in product(full_charts, repeat=2):
        data = [(stem, ending, forecast((true_left, true_right), stem, ending, 0))
                for stem, ending in words]
        for shift in (-1, 1):
            relations = []
            allowed = []
            for stem, ending, output in data:
                offset = len(stem) + shift
                pairs = tuple(tuple(zip(chars, enc)) for chars, enc in [
                    ((stem + ending)[:offset], output[:offset]),
                    ((stem + ending)[offset:], output[offset:]),
                ])
                relations.append(pairs)
                allowed.append(tuple(sum(1 << i for i, chart in enumerate(full_charts)
                                         if all(chart[letter] == glyph for letter, glyph in part))
                                     for part in pairs))
            seen = [(set(), set(), full_mask, full_mask)]
            for case in range(1 << len(data)):
                if case:
                    low_bit = case & -case
                    i = low_bit.bit_length() - 1
                    first, second, masks_left, masks_right = seen[case ^ low_bit]
                    seen.append((first | set(relations[i][0]), second | set(relations[i][1]),
                                 masks_left & allowed[i][0], masks_right & allowed[i][1]))
                first, second, masks_left, masks_right = seen[case]
                projected = (len({x for x, _ in first}) == len({x for _, x in first}) == len(first)
                             and len({x for x, _ in second}) == len({x for _, x in second}) == len(second))
                assert projected == bool(masks_left and masks_right)
                checked["compatible" if projected else "incompatible"] += 1
    return checked


def screen(separated):
    verse, tokens = source()
    slots = corpus_slots(tokens)
    pools = {} if separated else anchor_pools(slots)
    counts = {}
    audits = Counter()
    selections = {}
    examples = {}
    for scenario in ("independent", "seam-compatible"):
        counts[scenario] = {rung: Counter() for rung in range(3)}
    first_seed = 1282001 if separated else 1281001
    for seed in range(first_seed, first_seed + 128):
        rng = random.Random(seed)
        recipes = draw_recipes(tokens, slots, rng)
        added = separated_bridges(recipes, slots) if separated else bridges(recipes, pools)
        selections[seed] = [[token.line, token.word] for token, _, _ in added]
        audits[f"available_bridges_{len(added)}"] += 1
        ordinary, suffix = charts(rng)
        paired = (("independent", suffix), ("seam-compatible", compatible_suffix(ordinary, rng)))
        for scenario, term in paired:
            maps = ordinary, term
            batch = samples(recipes, maps)
            assert all(forecast(maps, stem, ending, 0) == glyphs for _, stem, ending, glyphs, _ in batch)
            audits["replayed_plant_tokens"] += len(batch)
            known = [rec for rec in batch if rec[0][0] == 0 and rec[0][2:] != (1, 1)]
            targets = [rec for rec in batch if rec[0][2:] == (1, 1)]
            support = physical_bridge_examples(added, maps, verse)
            if scenario == "seam-compatible":
                # The ordinary map is unchanged. The alternate suffix map extends on the full word menu.
                moved = {ordinary[vowel] for vowel in VOWELS}
                assert not moved & {term[char] for char in "NST"}
                assert all(ordinary[vowel] == term[vowel] for vowel in "AÄ")
                earlier = {**{char: term[char] for char in "ANSTÄ"},
                           **{char: ordinary[char] for char in VOWELS}}
                assert len(earlier) == len(set(earlier.values()))
                alternative = ordinary, extend_charts([earlier])[0]
                assert all(forecast(alternative, stem, ending, -1) == glyphs
                           for _, stem, ending, glyphs, _ in [*batch, *support])
                audits["full_earlier_aliases"] += 1
            for rung in range(3):
                stats = counts[scenario][rung]
                if rung > len(support):
                    stats["unavailable"] += 1
                    continue
                training = [*known, *support[:rung]]
                conflicts = {}
                coverage = {}
                for shift in CUTS:
                    partial, contradiction = fit(training, shift)
                    verify(training, shift, partial, contradiction)
                    conflicts[shift] = contradiction
                    exact = [0, 0]
                    for target in targets:
                        half = target[0][0]
                        outcome = classify(partial, shift, target)
                        exact[half] += outcome == "exact"
                        stats[f"cut {shift} family {half + 1} {outcome}"] += 1
                        audits["verified_target_predictions"] += 1
                    coverage[shift] = exact
                    audits["verified_fits"] += 1
                assert not conflicts[0]
                for shift in (-1, 1):
                    if conflicts[shift]:
                        stats[f"cut {shift} refuted"] += 1
                        examples.setdefault(f"{scenario} rung {rung} cut {shift}", (seed, conflicts[shift]))
                predicts = min(coverage[0]) >= 12
                qualified = predicts and conflicts[-1] is not None and conflicts[1] is not None
                stats["true coverage"] += predicts
                stats["qualified"] += qualified
    return counts, audits, selections, examples


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--separated", action="store_true")
    args = parser.parse_args()
    started = utc()
    begin = time.monotonic()
    primary = {} if args.separated else original_alias()
    toy = {} if args.separated else toy_oracle()
    counts, audits, selections, examples = screen(args.separated)
    result = {"followup": "D" if args.separated else "A", "started_utc": started,
              "finished_utc": utc(), "seconds": time.monotonic() - begin, "toy_cases": toy,
              "primary_replay": primary, "counts": counts, "audits": audits,
              "selections": selections, "physical_conflict_examples": examples}
    result["first_qualified_rung"] = next((rung for rung, stats in counts["independent"].items()
                                           if stats["qualified"] >= 112
                                           and counts["seam-compatible"][rung]["qualified"] == 0), None)
    write(RESULTS / ("separate_bridges.json" if args.separated else "seams.json"), result)
    print({name: [(rung, value["qualified"], value["true coverage"], value["cut -1 refuted"],
                   value["cut 1 refuted"], value["unavailable"]) for rung, value in rungs.items()]
           for name, rungs in counts.items()})
    print("first qualifying rung", result["first_qualified_rung"])
    print("primary", {shift: (bool(report["training_conflict"]), bool(report["all_cell_conflict"]))
                      for shift, report in primary.items()})
    print(audits, toy)
