#!/usr/bin/env python3
"""Check every complete placement with optional cells at literal word seams."""

import json
import random
import string
import time
from collections import Counter, defaultdict

from crib_screen import LITERALS, ROOT, STARTS, read_eyes

RESULT = ROOT / "results/work/W101/word_seams.json"


def mask_routes(words, length):
    for mask in range(1 << (len(words) - 1)):
        cursor = 0
        offsets = []
        for i, word in enumerate(words):
            end = cursor + len(word)
            offsets.extend(range(cursor, end))
            cursor = end + ((mask >> i) & 1)
        for start in range(length - cursor + 1):
            yield (start, mask), tuple(offset + start for offset in offsets)


def signature(values):
    seen = {}
    return tuple(seen.setdefault(value, i) for i, value in enumerate(values))


def enumerate_mask(words, head_length, body):
    literal = "".join(words)
    expected_head = signature(literal[:head_length])
    for key, positions in mask_routes(words, len(body)):
        aligned = tuple(body[pos] for pos in positions)
        head_ok = signature(aligned[:head_length]) == expected_head
        most_by_letter, most_by_glyph = {}, {}
        for (letter, glyph), count in Counter(zip(literal, aligned)).items():
            most_by_letter[letter] = max(most_by_letter.get(letter, 0), count)
            most_by_glyph[glyph] = max(most_by_glyph.get(glyph, 0), count)
        yield key, (head_ok, len(literal) - sum(most_by_letter.values()), len(literal) - sum(most_by_glyph.values()))


def independent_stats(cells, head_length):
    head = cells[:head_length]
    head_ok = len(set(head)) == len({letter for letter, _ in head}) == len({glyph for _, glyph in head})
    by_letter = defaultdict(list)
    by_glyph = defaultdict(list)
    for letter, glyph in cells:
        by_letter[letter].append(glyph)
        by_glyph[glyph].append(letter)
    forward = sum(len(common) - Counter(common).most_common(1)[0][1] for common in by_letter.values())
    inverse = sum(len(common) - Counter(common).most_common(1)[0][1] for common in by_glyph.values())
    return head_ok, forward, inverse


def recursive_routes(words, body, head_length):
    def place(index, cursor, gaps, prefix):
        word = words[index]
        end = cursor + len(word)
        if end > len(body):
            return
        cells = prefix + tuple(zip(word, body[cursor:end]))
        if index + 1 == len(words):
            yield gaps, independent_stats(cells, head_length)
            return
        yield from place(index + 1, end, gaps, cells)
        yield from place(index + 1, end + 1, gaps + (1 << index), cells)

    for start in range(len(body) - sum(map(len, words)) + 1):
        for gaps, row in place(0, start, 0, ()):
            yield (start, gaps), row


def summarize(words, head_length, body):
    rows = dict(enumerate_mask(words, head_length, body))
    stats = defaultdict(Counter)
    examples = {}
    near_glyph_routes = []
    for (start, mask), row in recursive_routes(words, body, head_length):
        assert row == rows.pop((start, mask))
        head_ok, forward, inverse = row
        strict = max(forward, inverse)
        if inverse <= 2:
            near_glyph_routes.append((start, mask, inverse))
        gap = "separators" if mask else "contiguous"
        groups = [f"all_{gap}"]
        if start in STARTS:
            groups.append(f"frozen_{gap}")
        for group in groups:
            stats[group]["total"] += 1
            stats[group]["head_exact"] += head_ok
            stats[group]["full_exact"] += strict == 0
            stats[group][f"strict_erasures_at_least_{strict}"] += 1
            stats[group][f"glyph_erasures_exactly_{inverse}"] += 1
            for kind, bound in (("strict", strict), ("glyph", inverse)):
                key = f"{group}_{kind}"
                if key not in examples or bound < examples[key]["bound"]:
                    examples[key] = {"bound": bound, "start": start, "gaps_mask": mask,
                                     "forward_bound": forward, "inverse_bound": inverse}
    assert not rows
    return stats, examples, near_glyph_routes


def planted_cases():
    controls = []
    for case in range(6):
        source = LITERALS[case % 2]
        words = " ".join(source).upper().split()
        literal = "".join(words)
        head_length = len(source[0].replace(" ", ""))
        seed = 1013200 + case
        rng = random.Random(seed)
        chart = dict(zip(string.ascii_uppercase, rng.sample(range(83), 26)))
        remaining = sorted(set(range(83)) - set(chart.values()))
        reserved = remaining.pop(0)
        body = [rng.choice(remaining) for _ in range(98)]
        start = (2, 15, 28)[case % 3]
        mask = sum(1 << i for i in range(len(words) - 1) if (i + case) % 3 == 0)
        route = next(positions for key, positions in mask_routes(words, len(body)) if key == (start, mask))
        for pos, letter in zip(route, literal):
            body[pos] = chart[letter]

        repeated = [letter for letter, count in Counter(literal).items() if count > 1]
        target_offset = literal.rindex(repeated[0])
        wrong_letter = repeated[1]
        outcomes = []
        for target in (chart[repeated[0]], reserved, chart[wrong_letter]):
            corrupted = body.copy()
            corrupted[route[target_offset]] = target
            primary = next(row for key, row in enumerate_mask(words, head_length, corrupted) if key == (start, mask))
            replay = next(row for key, row in recursive_routes(words, corrupted, head_length) if key == (start, mask))
            assert primary == replay
            outcomes.append(primary)
        assert [max(forward, inverse) for _, forward, inverse in outcomes] == [0, 1, 1]
        assert [inverse for _, _, inverse in outcomes] == [0, 0, 1]
        controls.append({"seed": seed, "formula": case % 2, "start": start, "mask": mask,
                         "change_at": route[target_offset], "letter": repeated[0],
                         "replacement_letter": wrong_letter, "outcomes": outcomes})
    return controls


def main():
    begin = time.perf_counter()
    controls = planted_cases()
    bodies, physical, hashes = read_eyes()
    assert bodies == physical
    eye = []
    for formula, (head, name) in enumerate(LITERALS):
        words = f"{head} {name}".upper().split()
        head_length = len(head.replace(" ", ""))
        totals = defaultdict(Counter)
        body_stats = {}
        for label, body in physical.items():
            stats, examples, near = summarize(words, head_length, body)
            for group, values in stats.items():
                totals[group].update(values)
            body_stats[label] = {"stats": stats, "minimum_examples": examples, "near_glyph_routes": near}
        eye.append({"formula": formula, "words": words, "totals": totals, "body_stats": body_stats})
    result = {"inputs_sha256": hashes, "controls": controls, "eye": eye,
              "bound_order": ["head_match", "letter_side", "glyph_side"],
              "seconds": time.perf_counter() - begin}
    RESULT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    keys = ("total", "head_exact", "full_exact")
    compact = [{group: {key: counts[key] for key in keys} for group, counts in row["totals"].items()} for row in eye]
    print(json.dumps({"eye": compact, "seconds": result["seconds"]}))


if __name__ == "__main__":
    main()
