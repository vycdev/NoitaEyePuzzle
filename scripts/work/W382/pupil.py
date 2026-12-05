"""Certify whether one text-pupil substitution could give eight forecasts."""

import argparse
import json
import random
from collections import Counter, defaultdict
from dataclasses import replace
from string import ascii_uppercase
from time import perf_counter

from markers import Fragment, exact_candidate, fragments, literal_support, physical_mask
from run import NAMES, ORDER, RESULTS, insert, load_inputs, write_receipt
from screen import FIRST, MIN_FORECASTS, SECOND, register
from wordbreak import FIRST_LAYOUT, SECOND_LAYOUT, word_fragments

PLANT_SEED = 382221493
TINY_SEED = 382221494


def digits(glyph):
    return glyph // 25, glyph // 5 % 5, glyph % 5


def one_digit(a, b):
    return sum(x != y for x, y in zip(digits(a), digits(b))) == 1


NEIGHBORS = tuple(tuple(other for other in range(83) if one_digit(glyph, other)) for glyph in range(83))


def change(a, position, replacement):
    return replace(a, glyphs=a.glyphs[:position] + (replacement,) + a.glyphs[position + 1:])


def right_to_left(first, second, left, right, floor):
    training = [Counter(zip(first, a.glyphs)) for a in left]
    outgoing = defaultdict(list)
    for i, a in enumerate(left):
        for j, (letter, original) in enumerate(zip(first, a.glyphs)):
            outgoing[letter, original].append((i, j))

    repairs = {}
    for k, b in enumerate(right):
        held = Counter(zip(second, b.glyphs))
        for (letter, replacement), gain in held.items():
            if gain < 2:
                continue
            for original in NEIGHBORS[replacement]:
                for i, j in outgoing[letter, original]:
                    if left[i].stop > b.start or training[i][letter, replacement]:
                        continue
                    prior = sum(count for pair, count in held.items() if pair in training[i])
                    loss = held[letter, original] if training[i][letter, original] == 1 else 0
                    score = prior + gain - loss
                    if score >= floor:
                        repairs[i, k, j, replacement] = score
    return repairs


def left_to_right(first, second, left, right, floor):
    incoming = defaultdict(list)
    for k, b in enumerate(right):
        names = tuple(zip(second, b.glyphs))
        for pair in set(names):
            if names.count(pair) >= 2:
                incoming[pair].append((k, names))

    repairs = {}
    for i, a in enumerate(left):
        names = tuple(zip(first, a.glyphs))
        old_names = set(names)
        for j, (letter, original) in enumerate(names):
            retained = set(names[:j] + names[j + 1:])
            old_digits = digits(original)
            for digit, multiplier in enumerate((25, 5, 1)):
                for new_digit in range(5):
                    replacement = original + (new_digit - old_digits[digit]) * multiplier
                    pair = (letter, replacement)
                    if replacement == original or pair in old_names or pair not in incoming:
                        continue
                    for k, held in incoming[pair]:
                        if a.stop > right[k].start:
                            continue
                        score = sum(candidate == pair or candidate in retained for candidate in held)
                        if score >= floor:
                            repairs[i, k, j, replacement] = score
    return repairs


def literal_repairs(first, second, left, right, floor):
    repairs = {}
    for i, a in enumerate(left):
        for k, b in enumerate(right):
            if not a.stop <= b.start:
                continue
            for j, old in enumerate(a.glyphs):
                for new in NEIGHBORS[old]:
                    score = len(literal_support(first, second, change(a, j, new), b))
                    if score >= floor:
                        repairs[i, k, j, new] = score
    return repairs


def tinies():
    rng = random.Random(TINY_SEED)
    count = 0
    for i in range(64):
        if i < 12:
            target = rng.randrange(83)
            old = rng.choice(NEIGHBORS[target])
            first, second = "AB", "AAAA"
            body = (old, rng.randrange(83), target, target, target, target)
        else:
            first = "".join(rng.choices("ABC", k=rng.randrange(2, 5)))
            second = "".join(rng.choices("ABC", k=rng.randrange(2, 6)))
            body = tuple(rng.choices(range(8), k=rng.randrange(6, 12)))
        left, right = tuple(fragments(body, len(first))), tuple(fragments(body, len(second)))
        base = max((len(literal_support(first, second, a, b)) for a in left for b in right
                    if a.stop <= b.start), default=0)
        floor = base + 2
        comparison = literal_repairs(first, second, left, right, floor)
        assert comparison == right_to_left(first, second, left, right, floor)
        assert comparison == left_to_right(first, second, left, right, floor)
        count += len(comparison)
    assert count >= 12
    return count


def plant_fragment(body, start, glyphs, skipped, opaque):
    symbols = iter(glyphs)
    physical = tuple(opaque if i in skipped else next(symbols) for i in range(len(glyphs) + len(skipped)))
    made = insert({"p": body}, "p", start, physical)["p"]
    return made, Fragment(start, start + len(physical), skipped, tuple(glyphs))


def supplied():
    rng = random.Random(PLANT_SEED)
    positions = [i for i, c in enumerate(SECOND) if c in FIRST and c != "N"][:6]
    controls = []
    for i in range(24):
        n = rng.randrange(83)
        close = rng.choice(NEIGHBORS[n])
        far = rng.choice([glyph for glyph in range(83) if glyph != n and glyph not in NEIGHBORS[n]])
        spare = [glyph for glyph in range(83) if glyph not in (n, close, far)]
        chart = dict(zip(ascii_uppercase.replace("N", ""), rng.sample(spare, 25)))
        chart["N"] = n
        unused = sorted(set(spare) - set(chart.values()))
        aliases = iter(rng.sample(unused, len(SECOND)))
        a = tuple(chart[c] for c in FIRST)
        b = tuple(chart[c] if c == "N" or j in positions else next(aliases) for j, c in enumerate(SECOND))
        marker = unused[-1]
        a_skip, b_skip = ((2,) if i % 4 else (), (11,) if i % 3 else ()) if i < 12 else (
            (7, 13, 14), (4, 12, 16, 25) if i % 2 else ())
        carrier = tuple(rng.choices(unused, k=100))
        carrier, b_after = plant_fragment(carrier, 40, b, b_skip, marker)
        start = i % 3
        true_copy, copy = plant_fragment(carrier, start, a, a_skip, marker)
        physical_mask(true_copy, copy, len(FIRST))
        j = FIRST.index("N")
        for error, expected in ((close, {(0, 0, j, n): 10}), (far, {})):
            corrupted = a[:j] + (error,) + a[j + 1:]
            body, a_before = plant_fragment(carrier, start, corrupted, a_skip, marker)
            assert len(literal_support(FIRST, SECOND, a_before, b_after)) == 6
            assert right_to_left(FIRST, SECOND, (a_before,), (b_after,), MIN_FORECASTS) == expected
            assert left_to_right(FIRST, SECOND, (a_before,), (b_after,), MIN_FORECASTS) == expected
            if expected:
                positions_a, _ = physical_mask(body, a_before, len(FIRST))
                restored = insert({"p": body}, "p", positions_a[j], (n,))["p"]
                truth = exact_candidate(FIRST, SECOND, copy, b_after, restored, [("copy", copy)])
                assert truth["correct"] == 10 and not truth["clash"] and truth["witnesses"]
        controls.append({"geometry": "inner markers" if i < 12 else "word breaks",
                         "mask_first": a_skip, "mask_second": b_skip, "old": close,
                         "new": n, "negative_old": far, "correct_after_repair": 10})
    return controls


def eye_fragments(name, body):
    if name == "markers":
        return tuple(fragments(body, len(FIRST))), tuple(fragments(body, len(SECOND)))
    return tuple(word_fragments(body, FIRST_LAYOUT)), tuple(word_fragments(body, SECOND_LAYOUT))


def eye_run(name, physical, csv_bodies, payload, class_at):
    data = {panel: eye_fragments(name, body) for panel, body in physical.items()}
    independently_carried = {panel: eye_fragments(name, body) for panel, body in csv_bodies.items()}
    assert data == independently_carried
    details = []
    for panel in ORDER:
        body = csv_bodies[panel]
        left, right = data[panel]
        forward = right_to_left(FIRST, SECOND, left, right, MIN_FORECASTS)
        backward = left_to_right(FIRST, SECOND, *independently_carried[panel], MIN_FORECASTS)
        assert forward == backward
        for (ai, bi, i, replacement), score in sorted(forward.items()):
            a, b = left[ai], right[bi]
            positions, _ = physical_mask(body, a, len(FIRST))
            coordinate = positions[i]
            old = body[coordinate]
            raw_triangle = payload[NAMES[panel]]["trigrams"][coordinate + 1]
            assert tuple(raw_triangle["digits"]) == digits(old) and one_digit(old, replacement)
            unique_diff, = (digit_index for digit_index, (x, y) in enumerate(
                zip(digits(old), digits(replacement))) if x != y)
            pupil = raw_triangle["coordinates"][unique_diff]
            before = len(literal_support(FIRST, SECOND, a, b))
            corrected = insert({"p": body}, "p", coordinate, (replacement,))["p"]
            primary_class = class_at.get((panel, a.start), "unregistered")
            references = ((other, option) for other in ORDER if other != panel for option in data[other][0]
                          if class_at.get((other, option.start), "unregistered") == primary_class)
            report = exact_candidate(FIRST, SECOND, change(a, i, replacement), b, corrected, references)
            assert report["support"] == score
            details.append({"panel": panel, "body": coordinate, "raw": coordinate + 1, "pupil": pupil,
                            "old": old, "replacement": replacement, "original_support": before,
                            "altered_support": score, "case": report})
    return details


def main(started_utc):
    start = perf_counter()
    tiny_repairs = tinies()
    controls = supplied()
    hashes = {}
    atlas, physical, csv_bodies, payload = load_inputs(hashes)
    registered = register(ORDER, atlas)
    class_at = {(site.panel, site.start): site.start_class for site in registered}
    out = {}
    for name in ("markers", "wordbreak"):
        previous = json.loads((RESULTS / f"{name}.json").read_text())
        assert previous["eye"][1] + 1 < MIN_FORECASTS and previous["sha256"] == hashes
        cases = eye_run(name, physical, csv_bodies, payload, class_at)
        out[name] = {"unchanged_ceiling": previous["eye"][1], "cases": cases,
                     "at_floor": len(cases), "exact": sum(not row["case"]["clash"] for row in cases)}
    receipt = {"started_utc": started_utc, "sha256": hashes, "tiny_repairs": tiny_repairs,
               "tiny_seed": TINY_SEED, "controls": controls, "plant_seed": PLANT_SEED,
               "eye": out, "seconds": perf_counter() - start}
    write_receipt("pupil.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "controls"}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True, help="Record of date -u at launch")
    main(parser.parse_args().started_utc)
