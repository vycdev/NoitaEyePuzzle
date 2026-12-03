#!/usr/bin/env python3
"""Check the literal act words when the first or both participants may vary."""

import json
import random
import string
import time
from collections import Counter
from itertools import combinations, product

from crib_screen import BODY_NAMES, LENGTHS, LITERALS, ROOT, STARTS, make_plant, read_eyes
from word_seams import mask_routes, signature

RESULT = ROOT / "results/work/W101/name_slots.json"
PARTS = (("CARTA AUFERSIONIS QUE FECERUNT", "ET"), ("EGO", "CONFITEOR TIBI"))
GAPS = range(6, 37)


def block_routes(text):
    words = text.split()
    # 100 exceeds every block width with all possible separators inserted.
    paths = [(positions[-1] + 1, positions) for (start, _), positions in mask_routes(words, 100) if start == 0]
    return text.replace(" ", ""), paths


def reference_routes(text):
    words = text.split()
    for spacings in product((0, 1), repeat=len(words) - 1):
        cursor = 0
        positions = []
        for word, spacing in zip(words, spacings + (0,)):
            for _ in word:
                positions.append(cursor)
                cursor += 1
            cursor += spacing
        yield cursor, tuple(positions)


def exact(chars, cells, body):
    glyphs = tuple(body[i] for i in cells)
    return signature(chars) == signature(glyphs)


def screen(body, before, after, final):
    word_a, paths_a = block_routes(before)
    word_b, paths_b = block_routes(after)
    name, paths_name = block_routes(final)
    head = word_a + word_b
    counts = Counter()
    heads = set()
    accepted = {}
    for (width_a, arr_a), (width_b, arr_b), gap in product(paths_a, paths_b, GAPS):
        width = width_a + gap + width_b
        slots = arr_a + tuple(width_a + gap + i for i in arr_b)
        free_count = max(0, len(body) - width - 6 + 1)
        counts["free_total"] += free_count
        for skip, (name_width, _) in product((0, 1), paths_name):
            counts["literal_total"] += max(0, len(body) - width - name_width - skip + 1)
        for start in range(free_count):
            training = tuple(start + i for i in slots)
            if not exact(head, training, body):
                continue
            heads.add(training)
            counts["free_heads"] += 1
            counts["frozen_start_free_heads"] += start in STARTS
            for skip, (name_width, arr_name) in product((0, 1), paths_name):
                origin = start + width + skip
                if origin + name_width > len(body):
                    continue
                cells = training + tuple(origin + i for i in arr_name)
                counts["literal_heads"] += 1
                if exact(head + name, cells, body):
                    counts["literal_exact"] += 1
                    predicted = sum(letter in head for letter in name)
                    if predicted >= 3:
                        glyphs = tuple(body[i] for i in cells)
                        accepted[cells] = {"map": dict(zip(head + name, glyphs)), "prediction_count": predicted}
    return counts, heads, accepted


def independent(body, before, after, final, counts, heads, accepted):
    a = tuple(reference_routes(before))
    b = tuple(reference_routes(after))
    c = tuple(reference_routes(final))
    fixed_text = (before + after).replace(" ", "")
    final_text = final.replace(" ", "")
    needed = sum(letter in set(fixed_text) for letter in final_text)
    verified = Counter()
    candidates = set()
    all_heads = set()

    def equalities(text, positions):
        vals = [body[k] for k in positions]
        return len(set(zip(text, vals))) == len(set(text)) == len(set(vals))

    for width_a, path_a in a:
        for width_b, path_b in b:
            for start in range(len(body)):
                front = start + width_a
                largest = min(GAPS.stop - 1, len(body) - front - width_b - 6)
                verified["free_total"] += max(0, largest - GAPS.start + 1)
                for width_c, _ in c:
                    for sep in (0, 1):
                        limit = min(GAPS.stop - 1, len(body) - front - width_b - width_c - sep)
                        verified["literal_total"] += max(0, limit - GAPS.start + 1)
                for span in range(GAPS.start, largest + 1):
                    back = front + span
                    positions = tuple(start + i for i in path_a) + tuple(back + i for i in path_b)
                    if not equalities(fixed_text, positions):
                        continue
                    all_heads.add(positions)
                    verified["free_heads"] += 1
                    verified["frozen_start_free_heads"] += start in STARTS
                    for sep in (0, 1):
                        loc = back + width_b + sep
                        for width_c, path_c in c:
                            if loc + width_c > len(body):
                                continue
                            verified["literal_heads"] += 1
                            full = positions + tuple(loc + i for i in path_c)
                            if equalities(fixed_text + final_text, full):
                                verified["literal_exact"] += 1
                                if needed >= 3:
                                    candidates.add(full)
    assert dict(counts) == dict(verified)
    assert all_heads == heads and candidates == set(accepted)
    for positions in candidates:
        assert accepted[positions]["map"] == {letter: body[k] for letter, k in zip(fixed_text + final_text, positions)}
        assert accepted[positions]["prediction_count"] == needed


def controls():
    receipts = []
    for case in range(4):
        seed = 1016400 + case
        rng = random.Random(seed)
        chart = dict(zip(string.ascii_uppercase, rng.sample(range(83), 26)))
        remaining = sorted(set(range(83)) - set(chart.values()))
        separator = remaining.pop(0)
        packet = {body: [rng.choice(remaining) for _ in range(length)] for body, length in zip(BODY_NAMES, LENGTHS)}
        first_names = (("RAINALDUS", "FACIOLUS DE MARI"), None, None,
                       ("RAINALDUS", "FRANCISCHINUS BERNENZONUS DE NAULO"))[case]
        if first_names is None:
            width = (6, 34)[case - 1]
            first_names = tuple("".join(rng.choices(string.ascii_uppercase, k=width)) for _ in range(2))

        def render(text):
            fragments = [tuple(chart[letter] for letter in word) for word in text.split()]
            result = fragments[0]
            for fragment in fragments[1:]:
                result += (separator,) + fragment
            return result

        records = []
        for formula, ((a, b), first, body) in enumerate(zip(PARTS, first_names, ("E1", "W1"))):
            original_final = LITERALS[formula][1].upper()
            final = "LEONI DE FINALI" if case == 3 and formula == 1 else original_final
            start = (3, 13)[formula] + case
            before, after, last = map(render, (a, b, final))
            first_glyphs = tuple(chart[letter] for letter in first.replace(" ", ""))
            before_last = before + (separator,) + first_glyphs + (separator,) + after + (separator,)
            planted = before_last + last
            cells = packet[body]
            cells[start:start + len(planted)] = planted
            counts, heads, candidates = screen(cells, a, b, original_final)
            independent(cells, a, b, original_final, counts, heads, candidates)
            _, offsets_a = list(reference_routes(a))[-1]
            _, offsets_b = list(reference_routes(b))[-1]
            _, offsets_final = list(reference_routes(original_final))[-1]
            known = tuple(start + i for i in offsets_a) + tuple(start + len(before) + len(first_glyphs) + 2 + i for i in offsets_b)
            assert known in heads
            heldout = known + tuple(start + len(before_last) + i for i in offsets_final)
            assert (heldout in candidates) == (final == original_final)
            if heldout in candidates:
                assert candidates[heldout]["map"] == {letter: chart[letter] for letter in set((a + b + final).replace(" ", ""))}
            records.append({"formula": formula, "body": body, "first_name": first, "final_name": final, "start": start,
                            "gap": len(first_glyphs) + 2, "fixed_segments": known, "original_final_positions": heldout,
                            "original_final_witness": candidates.get(heldout), "counts": counts})
        receipts.append({"seed": seed, "placements": records})
    return receipts


def evaluate_eye(bodies):
    rows = []
    witnesses = []
    found = []
    for formula, (before, after) in enumerate(PARTS):
        totals = Counter()
        locations = {}
        for label, body in bodies.items():
            final = LITERALS[formula][1].upper()
            counts, heads, accepted = screen(body, before, after, final)
            independent(body, before, after, final, counts, heads, accepted)
            totals.update(counts)
            locations[label] = {"counts": counts, "compatible_fixed_segments": sorted(heads)}
            for positions, record in accepted.items():
                found.append(((formula, label, positions), record))
        rows.append({"formula": formula, "counts": totals, "body_stats": locations})
    for (site_a, record_a), (site_b, record_b) in combinations(found, 2):
        if site_a[1] == site_b[1]:
            continue
        assignments = set(record_a["map"].items()) | set(record_b["map"].items())
        if len(assignments) == len({letter for letter, _ in assignments}) == len({glyph for _, glyph in assignments}):
            witnesses.append({"sites": (site_a, site_b), "map": dict(assignments)})
    return {"counts": rows, "candidates": found, "pairs": witnesses}


def main():
    begin = time.perf_counter()
    calibration = controls()
    _, physical, hashes = read_eyes()
    outcome = evaluate_eye(physical)
    receipt = {"inputs_sha256": hashes, "controls": calibration, "eye": outcome, "seconds": time.perf_counter() - begin}
    RESULT.write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"eye": [row["counts"] for row in outcome["counts"]], "seconds": receipt["seconds"]}))


if __name__ == "__main__":
    main()
