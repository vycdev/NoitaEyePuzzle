#!/usr/bin/env python3
"""Count both exact word sequences when each word has an independent chart."""

import json
import math
import random
import string
import time
from collections import Counter
from itertools import combinations

from crib_screen import LITERALS, ROOT, read_eyes
from word_seams import signature

RESULT = ROOT / "results/work/W101/word_charts.json"
NULL_DRAWS = 399
NULL_SEED = 10172266


def equality_mask(values):
    mask = 0
    for k, (a, b) in enumerate(combinations(values, 2)):
        if a == b:
            mask |= 1 << k
    return mask


def setup(body, widths):
    by_signature = {}
    by_mask = {}
    for width in widths:
        windows = [body[start:start + width] for start in range(len(body) - width + 1)]
        by_signature[width] = tuple(signature(window) for window in windows)
        grouped = {}
        for start, window in enumerate(windows):
            grouped.setdefault(equality_mask(window), []).append(start)
        by_mask[width] = grouped
    return by_signature, by_mask


def backwards(words, body_length, lookups):
    suffix = [0] * (body_length + 2)
    last = words[-1]
    for i, pattern in enumerate(lookups[len(last)]):
        suffix[i] = int(pattern == signature(last))
    for word in reversed(words[:-1]):
        width = len(word)
        expected = signature(word)
        current = [0] * (body_length + 2)
        for start, observed in enumerate(lookups[width]):
            if expected == observed:
                end = start + width
                current[start] = suffix[end] + suffix[end + 1]
        suffix = current
    return sum(suffix)


def forwards(words, body_length, lookups):
    frontier = Counter({start: 1 for start in range(body_length - sum(map(len, words)) + 1)})
    partial_widths = [sum(map(len, words[i:])) for i in range(len(words) + 1)]
    depth = 0
    for index, word in enumerate(words):
        matched = {start: frontier[start] for start in lookups[len(word)].get(equality_mask(word), ()) if start in frontier}
        if not matched:
            return 0, depth
        depth += 1
        if depth == len(words):
            return sum(matched.values()), depth
        frontier = Counter()
        for start, routes in matched.items():
            for gap in (0, 1):
                end = start + len(word) + gap
                if end + partial_widths[index + 1] <= body_length:
                    frontier[end] += routes
    raise AssertionError("Expected at least one word")


def replay_routes(words, body):
    def traverse(index, start, trail):
        word = words[index]
        end = start + len(word)
        if end > len(body) or equality_mask(word) != equality_mask(body[start:end]):
            return
        current = trail + (start,)
        if index + 1 == len(words):
            yield current
            return
        yield from traverse(index + 1, end, current)
        yield from traverse(index + 1, end + 1, current)

    for start in range(len(body) - sum(map(len, words)) + 1):
        yield from traverse(0, start, ())


def witnesses_for(words, body, positions):
    return [dict(zip(word, body[start:start + len(word)])) for word, start in zip(words, positions)]


def controls(formulas):
    receipts = []
    for case in range(4):
        seed = 1017300 + case
        rng = random.Random(seed)
        words = formulas[case % 2]
        chart = [dict(zip(string.ascii_uppercase, rng.sample(range(83), 26))) for _ in words]
        body = [rng.randrange(83) for _ in range(98)]
        starts = []
        cursor = 9 + case
        for i, (word, mapping) in enumerate(zip(words, chart)):
            starts.append(cursor)
            body[cursor:cursor + len(word)] = [mapping[letter] for letter in word]
            cursor += len(word) + (i % 2 == 0)
        widths = set(map(len, words))
        a, b = setup(body, widths)
        assert backwards(words, len(body), a) == forwards(words, len(body), b)[0]
        assert tuple(starts) in set(replay_routes(words, body))
        charts = witnesses_for(words, body, starts)
        assert all(witness == {letter: supplied[letter] for letter in set(word)}
                   for word, witness, supplied in zip(words, charts, chart))
        glyphs = tuple(body[start + i] for word, start in zip(words, starts) for i in range(len(word)))
        assert signature(glyphs) != signature("".join(words))

        word_idx = next(i for i, word in enumerate(words) if len(set(word)) != len(word))
        repeated = next(letter for letter in words[word_idx] if words[word_idx].count(letter) > 1)
        position = starts[word_idx] + words[word_idx].rindex(repeated)
        old = body[position]
        body[position] = min(set(range(83)) - set(chart[word_idx].values()))
        a, b = setup(body, widths)
        assert backwards(words, len(body), a) == forwards(words, len(body), b)[0]
        assert tuple(starts) not in set(replay_routes(words, body))
        receipts.append({"seed": seed, "formula": case % 2, "starts": starts, "replayed_charts": charts,
                         "corruption_at": position, "old_glyph": old, "new_glyph": body[position]})
    return receipts


def no_double_shuffle(word, rng):
    cells = list(word)
    while True:
        rng.shuffle(cells)
        if all(a != b for a, b in zip(cells, cells[1:])):
            return "".join(cells)


def scan(formulas, packet, audit=False):
    records = []
    witnesses = []
    for words in formulas:
        rows = {}
        for label, (body, signatures, masks) in packet.items():
            count = backwards(words, len(body), signatures)
            checked, depth = forwards(words, len(body), masks)
            assert count == checked
            rows[label] = {"full": count, "leading_words": depth}
            if audit and count:
                for positions in replay_routes(words, body):
                    witnesses.append({"words": words, "body": label, "starts": positions,
                                      "charts": witnesses_for(words, body, positions)})
        records.append(rows)
    score = sum(row["full"] for record in records for row in record.values())
    if audit:
        assert score == len(witnesses)
    shared = []
    for a, b in combinations(witnesses, 2):
        if a["body"] == b["body"]:
            continue
        charts = [set(x.items()) | set(y.items()) for x, y in zip(a["charts"], b["charts"])]
        if all(len(groups) == len({x for x, _ in groups}) == len({y for _, y in groups}) for groups in charts):
            shared.append(((a["body"], a["starts"]), (b["body"], b["starts"])))
    return score, records, witnesses, shared


def main():
    begin = time.perf_counter()
    formulas = [tuple(" ".join(parts).upper().split()) for parts in LITERALS]
    plants = controls(formulas)
    _, physical, hashes = read_eyes()
    widths = {len(word) for words in formulas for word in words}
    packet = {label: (body, *setup(body, widths)) for label, body in physical.items()}
    menu = [sum(math.comb(len(words) - 1, gaps) * max(0, len(body) - sum(map(len, words)) - gaps + 1)
                for body in physical.values() for gaps in range(len(words))) for words in formulas]
    eye_score, eye, witnesses, shared = scan(formulas, packet, audit=True)
    rng = random.Random(NULL_SEED)
    nulls = []
    for _ in range(NULL_DRAWS):
        words = [tuple(no_double_shuffle(word, rng) for word in formula) for formula in formulas]
        score, rows, _, _ = scan(words, packet)
        nulls.append({"words": words, "score": score,
                      "full_by_formula": [sum(row["full"] for row in arm.values()) for arm in rows]})
    out = {"inputs_sha256": hashes, "menu": menu, "controls": plants, "eye": eye, "eye_score": eye_score,
           "witnesses": witnesses, "word_ordinal_shared": shared, "nulls": nulls, "null_seed": NULL_SEED,
           "inclusive_tail": [1 + sum(row["score"] >= eye_score for row in nulls), 1 + NULL_DRAWS],
           "seconds": time.perf_counter() - begin}
    RESULT.write_text(json.dumps(out, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"menu": menu, "eye": eye_score, "null_counts": Counter(row["score"] for row in nulls),
                      "inclusive_tail": out["inclusive_tail"], "seconds": out["seconds"]}))


if __name__ == "__main__":
    main()
