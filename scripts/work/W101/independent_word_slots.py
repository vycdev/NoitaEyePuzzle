#!/usr/bin/env python3
"""Combine the unknown name slots and word-wise chart relaxations."""

import json
import random
import string
import time
from collections import Counter, defaultdict
from itertools import product

from crib_screen import LITERALS, ROOT, read_eyes
from name_slots import GAPS, PARTS
from word_charts import no_double_shuffle, replay_routes, setup
from word_seams import signature

RESULT = ROOT / "results/work/W101/independent_word_slots.json"
NULL_DRAWS = 399
NULL_SEED = 10182266


def block(words, length, lookups):
    expected = [signature(word) for word in words]
    for spaces in product((0, 1), repeat=len(words) - 1):
        cursor = 0
        offsets = []
        for word, space in zip(words, spaces + (0,)):
            offsets.append(cursor)
            cursor += len(word) + space
        for start in range(length - cursor + 1):
            if all(lookups[len(word)][start + i] == shape for word, i, shape in zip(words, offsets, expected)):
                yield (start + cursor, tuple(start + i for i in offsets))


def matched(words, body, signature_tables, save_paths=False):
    before, after, final = words
    head_ends = defaultdict(list)
    for end, positions in block(before, len(body), signature_tables):
        head_ends[end].append(positions)
    final_starts = defaultdict(list)
    for _, positions in block(final, len(body), signature_tables):
        final_starts[positions[0]].append(positions)
    free = named = 0
    sites = []
    for end, clause in block(after, len(body), signature_tables):
        if end + 6 > len(body):
            continue
        tail_choices = final_starts.get(end, []) + final_starts.get(end + 1, [])
        for gap in GAPS:
            heads = head_ends.get(clause[0] - gap, ())
            free += len(heads)
            named += len(heads) * len(tail_choices)
            if save_paths:
                sites.extend((head, clause, tail_choices) for head in heads)
    return free, named, sites


def independent(words, body, save_paths=False):
    before, after, final = words
    after_starts = defaultdict(list)
    for clause in replay_routes(after, body):
        after_starts[clause[0]].append(clause)
    final_starts = defaultdict(list)
    for tail in replay_routes(final, body):
        final_starts[tail[0]].append(tail)
    free = named = 0
    sites = []
    for head in replay_routes(before, body):
        end = head[-1] + len(before[-1])
        for gap in GAPS:
            for clause in after_starts.get(end + gap, ()):
                last = clause[-1] + len(after[-1])
                if last + 6 > len(body):
                    continue
                tails = final_starts[last] + final_starts[last + 1]
                free += 1
                named += len(tails)
                if save_paths:
                    sites.append((head, clause, tails))
    return free, named, sites


def checked(words, body, signature_tables, save_paths):
    found = matched(words, body, signature_tables, save_paths)
    replay = independent(words, body, save_paths)
    assert found[:2] == replay[:2]
    assert sorted(found[2]) == sorted(replay[2])
    return found


def controls(formulas):
    records = []
    for case in range(4):
        seed = 1018300 + case
        rng = random.Random(seed)
        formula = formulas[case % 2]
        body = [rng.randrange(83) for _ in range(98)]
        cursor = 9 + case
        planted = []
        occurrences = []
        gap = 8 if case < 2 else 36
        for stage, segment in enumerate(formula):
            starts = []
            for word in segment:
                starts.append(cursor)
                chart = dict(zip(string.ascii_uppercase, rng.sample(range(83), 26)))
                body[cursor:cursor + len(word)] = [chart[ch] for ch in word]
                occurrences.append((word, cursor, chart))
                cursor += len(word) + 1
            planted.append(tuple(starts))
            if stage == 0:
                cursor += gap - 1
        widths = {len(word) for word, _, _ in occurrences}
        tables, _ = setup(body, widths)
        _, _, positive = checked(formula, body, tables, save_paths=True)
        assert any(a == planted[0] and b == planted[1] and planted[2] in finals for a, b, finals in positive)
        printed = "".join(word for word, _, _ in occurrences)
        aligned = tuple(body[start + i] for word, start, _ in occurrences for i in range(len(word)))
        assert signature(printed) != signature(aligned)
        word, start, chart = next(row for row in occurrences if len(row[0]) != len(set(row[0])))
        letter = next(ch for ch in word if word.count(ch) > 1)
        position = start + word.rindex(letter)
        body[position] = min(set(range(83)) - set(chart.values()))
        tables, _ = setup(body, widths)
        _, _, negative = checked(formula, body, tables, save_paths=True)
        assert not any(a == planted[0] and b == planted[1] for a, b, _ in negative)
        records.append({"seed": seed, "formula": case % 2, "planted_starts": planted, "gap": gap,
                        "corruption_at": position})
    return records


def menu_count(formula, body_length):
    widths = []
    for piece in formula:
        widths.append([sum(map(len, piece)) + sum(spaces) for spaces in product((0, 1), repeat=len(piece) - 1)])
    free = sum(max(0, body_length - a - b - gap - 6 + 1) for a, b, gap in product(*widths[:2], GAPS))
    named = sum(max(0, body_length - a - b - c - gap - sep + 1)
                for a, b, c, gap, sep in product(*widths, GAPS, (0, 1)))
    return free, named


def scan(formulas, packet, save_paths=False):
    results = []
    for words in formulas:
        rows = {}
        for label, (body, signatures) in packet.items():
            free, named, sites = checked(words, body, signatures, save_paths)
            rows[label] = {"free": free, "named": named}
            if sites:
                rows[label]["sites"] = sites
        results.append(rows)
    return results, sum(row["free"] for group in results for row in group.values())


def main():
    begin = time.perf_counter()
    formulas = [tuple(text.split() for text in parts + (literal[1].upper(),)) for parts, literal in zip(PARTS, LITERALS)]
    plants = controls(formulas)
    _, physical, hashes = read_eyes()
    widths = {len(word) for words in formulas for group in words for word in group}
    packet = {label: (body, setup(body, widths)[0]) for label, body in physical.items()}
    menu = [[sum(counts) for counts in zip(*(menu_count(formula, len(body)) for body in physical.values()))]
            for formula in formulas]
    observed, score = scan(formulas, packet, save_paths=True)
    rng = random.Random(NULL_SEED)
    nulls = []
    for _ in range(NULL_DRAWS):
        shuffled = [tuple(tuple(no_double_shuffle(word, rng) for word in group) for group in words) for words in formulas]
        rows, null_score = scan(shuffled, packet)
        nulls.append({"words": shuffled, "score": null_score,
                      "counts": [[sum(row[key] for row in arm.values()) for key in ("free", "named")] for arm in rows]})
    totals = [[sum(row[key] for row in arm.values()) for key in ("free", "named")] for arm in observed]
    report = {"inputs_sha256": hashes, "menu_free_named": menu, "controls": plants, "eye": observed, "totals": totals,
              "null_seed": NULL_SEED, "nulls": nulls, "inclusive_tail": [1 + sum(row["score"] >= score for row in nulls), 400],
              "seconds": time.perf_counter() - begin}
    RESULT.write_text(json.dumps(report, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"eye": totals, "score": score, "null_scores": Counter(draw["score"] for draw in nulls),
                      "inclusive_tail": report["inclusive_tail"], "seconds": report["seconds"]}))


if __name__ == "__main__":
    main()
