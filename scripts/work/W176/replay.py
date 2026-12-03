"""Rebuild W176 from physical rows and compare against a letter-first oracle."""

import csv
import itertools
import json
import time
import unicodedata
from collections import Counter, defaultdict

from scripts import corpus
from scripts.work.W176 import screen


LINE_NUMBERS = ((20530, 20531), tuple(range(20540, 20548)), (20548, 20549))


def physical_bodies():
    messages = corpus.load()
    values = {}
    with screen.CSV.open(encoding="utf-8", newline="") as stream:
        rows = {(row["message"], int(row["index"])): row for row in csv.DictReader(stream)}
    for panel in corpus.NAMES:
        message = messages[panel]
        rebuilt = corpus.triangles(message["rows"])
        assert rebuilt == message["trigrams"]
        values[panel] = []
        for index, trigram in enumerate(rebuilt):
            row = rows.pop((panel, index))
            digits = row["digits_base5"]
            value = int(digits, 5)
            assert trigram["value"] == value == int(row["value"]) == message["values"][index]
            assert list(map(int, digits)) == trigram["digits"]
            assert row["type"] == trigram["type"] and int(row["row_pair"]) == trigram["row_pair"]
            values[panel].append(value)
    assert not rows
    return tuple(tuple(values[panel]) for panel in corpus.NAMES)


def source_lines():
    wanted = {number for section in LINE_NUMBERS for number in section}
    selected = {}
    with screen.SOURCE.open(encoding="utf-8-sig") as source:
        for number, line in enumerate(source, 1):
            if number in wanted:
                plain = unicodedata.normalize("NFC", line.upper())
                selected[number] = "".join(c for c in plain if "A" <= c <= "Z" or c in "ÅÄÖ")
    return tuple(tuple(selected[number] for number in section) for section in LINE_NUMBERS)


def compare_geometry(raw, expected):
    observed = tuple(len(row) for row in raw)
    assert observed == expected
    distance = {}
    for a, b in itertools.combinations(range(9), 2):
        length = 0
        while raw[a][length] == raw[b][length]:
            length += 1
        distance[a, b] = length
    return distance


def groups(text, glyphs):
    assert len(text) == len(glyphs)
    inverse = defaultdict(set)
    for letter, glyph in zip(text, glyphs):
        inverse[letter].add(glyph)
    return dict(inverse)


def combine(groups_to_combine, cap):
    combined = defaultdict(set)
    for inverse in groups_to_combine:
        for letter, glyphs in inverse.items():
            combined[letter].update(glyphs)
    seen = set()
    for glyphs in combined.values():
        if len(glyphs) > cap or seen.intersection(glyphs):
            return None
        seen.update(glyphs)
    return dict(combined)


def forced_count(head_inverse, tail_inverse):
    return sum(len(glyphs & tail_inverse.get(letter, set()))
               for letter, glyphs in head_inverse.items())


def physical_clip_pairs(bodies, lines, layout):
    train, start, named, unnamed, number, distance = layout
    texts = ("".join(lines[0]), lines[1][number], "".join(lines[2]))
    body_ids = (train, named, unnamed)
    pairs = []
    for role, (body_id, text) in enumerate(zip(body_ids, texts)):
        last = len(bodies[body_id]) - distance
        glyphs = (bodies[body_id][start:start + len(text)] if role == 0
                  else bodies[body_id][last - len(text):last])
        pairs.append((text, glyphs))
    return pairs


def closure(pairs, cap):
    inverse = combine([groups(text, glyphs) for text, glyphs in pairs], cap)
    if inverse is None:
        return False
    forward = {glyph: letter for letter, glyphs in inverse.items() for glyph in glyphs}
    for text, glyphs in pairs:
        assert "".join(forward[glyph] for glyph in glyphs) == text
        assert all(glyph in inverse[letter] for letter, glyph in zip(text, glyphs))
    return True


def oracle(bodies, lines):
    head, named_lines, unnamed = "".join(lines[0]), lines[1], "".join(lines[2])
    layouts = tuple(itertools.product(range(6), (0, 2, 5, 9, 20, 24),
                                      itertools.permutations((6, 7, 8), 2),
                                      range(8), range(5)))
    output = {}
    for cap in (1, 3):
        local = [dict(), dict(), dict()]
        for panel in range(6):
            for position in (0, 2, 5, 9, 20, 24):
                inverted = combine([groups(head, bodies[panel][position:position + len(head)])], cap)
                if inverted is not None:
                    local[0][panel, position] = inverted
        for panel in (6, 7, 8):
            for last in range(len(bodies[panel]), len(bodies[panel]) - 5, -1):
                distance = len(bodies[panel]) - last
                inverted = combine([groups(unnamed, bodies[panel][last - len(unnamed):last])], cap)
                if inverted is not None:
                    local[2][panel, distance] = inverted
                for number, text in enumerate(named_lines):
                    inverted = combine([groups(text, bodies[panel][last - len(text):last])], cap)
                    if inverted is not None:
                        local[1][panel, number, distance] = inverted
        anchored = [dict(), dict()]
        for head_coords, chart in local[0].items():
            for role in (1, 2):
                for tail_coords, tail in local[role].items():
                    if combine([chart, tail], cap) is not None:
                        anchored[role - 1][head_coords, tail_coords] = forced_count(chart, tail)
        exact = {}
        for i, start, (j, k), name, distance in layouts:
            left = (i, start), (j, name, distance)
            right = (i, start), (k, distance)
            if left in anchored[0] and right in anchored[1]:
                layout = (i, start, j, k, name, distance)
                if closure(physical_clip_pairs(bodies, lines, layout), cap):
                    exact[layout] = (anchored[0][left], anchored[1][right])
        output[cap] = {
            "local_counts": list(map(len, local)),
            "anchored_counts": list(map(len, anchored)),
            "role_maxima": [max(role.values(), default=0) for role in anchored],
            "exact": exact,
        }
    return output


def verify(reference, independent, include_placements):
    for cap in (1, 3):
        observed = reference[str(cap)]
        replayed = independent[cap]
        for metric in ("local_counts", "anchored_counts", "role_maxima"):
            assert observed[metric] == replayed[metric], (cap, metric, observed, replayed)
        if include_placements:
            assert {tuple(layout): tuple(scores) for layout, scores in observed["exact"]} == replayed["exact"]
        else:
            assert observed["exact"] == len(replayed["exact"])


def why_bad(text, seq, body, start, cap):
    for later, (glyph, letter) in enumerate(zip(seq, text)):
        for earlier in range(later):
            if seq[earlier] == glyph and text[earlier] != letter:
                return {"type": "two_letters_one_glyph", "body": screen.SHORT[body],
                        "cells": [start + earlier, start + later], "glyph": glyph,
                        "letters": text[earlier] + letter}
    inverse = groups(text, seq)
    for letter, glyphs in inverse.items():
        if len(glyphs) > cap:
            positions = [seq.index(glyph) for glyph in sorted(glyphs)[:cap + 1]]
            return {"type": "over_capacity", "body": screen.SHORT[body], "letter": letter,
                    "cells": [start + i for i in positions], "glyphs": [seq[i] for i in positions]}
    return {"type": "compatible", "body": screen.SHORT[body]}


def contradictions(bodies, lines):
    cases = {}
    head, unnamed = "".join(lines[0]), "".join(lines[2])
    for cap in (1, 3, 83):
        heads = [
            {"start": start, **why_bad(head, bodies[i][start:start + len(head)], i, start, cap)}
            for i, start in itertools.product(range(6), (0, 2, 5, 9, 20, 24))
        ]
        tails = [
            {"distance": distance, **why_bad(unnamed, bodies[i][start:start + len(unnamed)], i, start, cap)}
            for i, distance in itertools.product(range(6, 9), range(5))
            for start in [len(bodies[i]) - len(unnamed) - distance]
        ]
        cases[cap] = {"head": heads, "unnamed": tails}
    return cases


def changed_witness(case, local_lines, independent):
    pairs = physical_clip_pairs(case["bodies"], local_lines, case["layout"])
    cap = case["cap"]
    assert closure(pairs, cap)
    head = dict(zip(pairs[0][1], pairs[0][0]))
    text, glyphs = pairs[1]
    changed = None
    for i, letter in enumerate(text):
        adjacent = set(glyphs[max(0, i - 1):i] + glyphs[i + 1:i + 2])
        choices = sorted(glyph for glyph, meaning in head.items()
                         if meaning != letter and glyph not in adjacent)
        if choices:
            changed = i, glyphs[i], choices[0]
            glyphs = glyphs[:i] + [choices[0]] + glyphs[i + 1:]
            break
    assert changed is not None
    altered = [pairs[0], (text, glyphs), pairs[2]]
    assert not closure(altered, cap)
    chart = screen.bind(*reversed(pairs[0]))
    broken = screen.bind(glyphs, text)
    assert broken is None or screen.join(chart, broken, cap) is None
    assert tuple(case["layout"]) in independent[cap]["exact"]
    return {"cap": cap, "named_local_offset_old_new": changed}


def check_plants(plants, oracles, local_lines, eye_forks):
    transfer = []
    witnesses = []
    roundtrips = 0
    for case in plants + oracles:
        bodies = case["bodies"]
        cap = case["cap"]
        compare = compare_geometry(bodies, screen.LENGTHS)
        assert compare == eye_forks
        inverse = defaultdict(set)
        key = {int(glyph): letter for glyph, letter in case["key"].items()}
        for glyph, letter in key.items():
            inverse[letter].add(glyph)
        assert max(map(len, inverse.values())) == cap
        assert set(itertools.chain.from_iterable(bodies)) == key.keys()
        expected_doubles = set()
        if cap == 1:
            named, unnamed = case["layout"][2:4]
            for body, (plain, _) in zip((named, unnamed),
                                        physical_clip_pairs(bodies, local_lines, case["layout"])[1:]):
                start = len(bodies[body]) - case["layout"][-1] - len(plain)
                expected_doubles.update((body, start + j) for j in range(1, len(plain))
                                        if plain[j] == plain[j - 1])
        observed_doubles = set()
        for i, body in enumerate(bodies):
            decoded = [key[glyph] for glyph in body]
            assert all(glyph in inverse[letter] for letter, glyph in zip(decoded, body))
            roundtrips += len(body)
            observed_doubles.update((i, j) for j, (a, b) in enumerate(zip(body, body[1:]), 1) if a == b)
        assert observed_doubles == expected_doubles
        independently = oracle(bodies, local_lines)
        verify(case["summary"], independently, include_placements=True)
        scores = independently[cap]["exact"][tuple(case["layout"])]
        assert scores == tuple(case["truth_scores"])
        transfer.append({"case": case["case"], "cap": cap, "layout": case["layout"],
                         "truth_scores": scores, "exact_and_transfer": [
                             len(independently[cap]["exact"]),
                             sum(min(scores) >= 3 for scores in independently[cap]["exact"].values())],
                         "literal_induced_doubles": len(expected_doubles)})
        if case["case"] == 0:
            witnesses.append(changed_witness(case, local_lines, independently))
    return transfer, witnesses, roundtrips


def main():
    start = screen.utc()
    began = time.perf_counter()
    receipt = json.loads((screen.RESULTS / "PRIMARY.json").read_text())
    bulk = json.loads((screen.GENERATED / "PRIMARY_INPUTS.json").read_text())
    local_lines = source_lines()
    assert [list(lines) for lines in local_lines] == [
        receipt["source_normalized"][role] for role in ("head", "named", "unnamed")
    ]
    raw = physical_bodies()
    bodies = tuple(values[1:] for values in raw)
    forks = compare_geometry(bodies, screen.LENGTHS)
    widths = receipt["fixed_prefix_widths"]
    assert widths == [1 + max(width for pair, width in forks.items() if i in pair) for i in range(9)]
    independent = oracle(bodies, local_lines)
    verify(receipt["eye"], independent, include_placements=True)
    transfer, witnesses, roundtrips = check_plants(
        bulk["plants"], bulk["injective_oracles"], local_lines, forks
    )
    rates = {"line_shuffles": [], "suffix_shuffles": []}
    for kind, bank in receipt["controls"].items():
        assert len(bank) == 399
        for i, row in enumerate(bank):
            if kind == "line_shuffles":
                packet = bulk[kind][i]
                use_lines = tuple(tuple(packet[role]) for role in ("head", "named", "unnamed"))
                for fixed, changed in zip(local_lines, use_lines):
                    assert list(map(Counter, fixed)) == list(map(Counter, changed))
                packet = bodies
            else:
                use_lines = local_lines
                packet = bulk[kind][i]
                assert compare_geometry(packet, screen.LENGTHS) == forks
                for real, shuffled, width in zip(bodies, packet, widths):
                    assert tuple(shuffled[:width]) == real[:width]
                    assert Counter(real) == Counter(shuffled)
                    assert all(a != b for a, b in zip(shuffled, shuffled[1:]))
            out = oracle(packet, use_lines)
            verify(row["caps"], out, include_placements=False)
            maxima = [max(arm["role_maxima"][role] for arm in out.values()) for role in (0, 1)]
            assert maxima == row["role_maxima"]
            rates[kind].append(maxima)
    for selected in receipt["eye_transfer_survivors"]:
        cap, layout, scores = selected["cap"], tuple(selected["layout"]), selected["scores"]
        assert independent[cap]["exact"][layout] == tuple(scores)
        expect = {kind: [1 + sum(maxima[i] >= scores[i] for maxima in bank) for i in range(2)]
                  for kind, bank in rates.items()}
        assert expect == selected["inclusive_numerators_over_400"]
        assert selected["lead"] == all(rank <= 20 for row in expect.values() for rank in row)

    proof = contradictions(bodies, local_lines)
    screen.firm_write(screen.RESULTS / "REPLAY.json", {
        "start": start, "end": screen.utc(), "wall_seconds": time.perf_counter() - began,
        "json_sha256": screen.sha(screen.JSON), "physical_trigrams": sum(map(len, raw)),
        "forks_replayed": len(forks), "replayed_nulls": 798, "plant_cells": roundtrips,
        "plant_placements": transfer, "mismatching_witnesses": witnesses, "local_proofs": proof,
        "role_score_histograms": {kind: [Counter(row[i] for row in bank) for i in (0, 1)]
                                  for kind, bank in rates.items()},
    })
    print("Physical trigram, whole-menu, reverse-chart, plant and null replays passed.", flush=True)


if __name__ == "__main__":
    main()
