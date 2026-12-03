#!/usr/bin/env python3
"""Allow physical separators between the words of W155's reduced template."""

import itertools
import json
import random
import string
import time
from collections import Counter

from replay import physical_packet, relation_degree
from scan import CSV, JSON, NAMES, RESULT, load_csv
from titles import WIDTHS, euler_packet, merge, scan as scan_packed
from variants import bind

TITLE = "EPISCOPO"
WORDS = ("URBIS", "EPISCOPUS", "IN", "DOMINO", "SEMPITERNAM", "SALUTEM")
MASKS = tuple(itertools.product(range(3), repeat=5))
PACKED = MASKS[0]


def offsets(words, mask):
    cursor = 0
    fields = []
    for word, skip in zip(words, mask + (0,)):
        fields.append((cursor, cursor + len(word)))
        cursor += len(word) + skip
    return fields


def scan(packet, title=TITLE, words=WORDS):
    letters = "".join(words)
    second_title = "".join(words[:2])
    greeting = "".join(words[2:])
    suffixes = []
    full = []
    widths_by_body = {name: Counter() for name in packet}
    n_suffix = 0
    for mask in MASKS:
        fields = offsets(words, mask)
        for name, cells in packet.items():
            n = len(cells) - fields[-1][-1] + 1
            n_suffix += max(0, n)
            for width in WIDTHS:
                widths_by_body[name][width] += max(0, n - width - len(title))
            for start in range(n):
                observed = tuple(itertools.chain.from_iterable(cells[start + a:start + b] for a, b in fields))
                chart = bind({}, letters, observed)
                if chart is None:
                    continue
                suffixes.append((name, start, mask))
                prefix = observed[:len(second_title)]
                end_cells = observed[len(second_title):]
                for width in WIDTHS:
                    first_at = start - width - len(title)
                    if first_at < 0:
                        break
                    first_cells = cells[first_at:first_at + len(title)]
                    all_fields = bind(chart, title, first_cells)
                    if all_fields is not None:
                        training = dict(zip(first_cells + prefix, title + second_title))
                        full.append(((name, start, mask, width), training, end_cells))

    pairs = []
    for (x, a, g), (y, b, h) in itertools.combinations(full, 2):
        if x[0] == y[0] or x[-1] == y[-1]:
            continue
        training = merge(a, b)
        if training is None or min(sum(i in training for i in row) for row in (g, h)) < 8:
            continue
        chart = bind(training, greeting * 2, g + h)
        if chart is not None:
            pairs.append(tuple(sorted((x, y))))
    pair_count = sum(sum(a.values()) * sum(b.values()) - sum(n * b[width] for width, n in a.items())
                     for a, b in itertools.combinations(widths_by_body.values(), 2))
    return dict(suffix_menu=n_suffix, title_menu=sum(sum(row.values()) for row in widths_by_body.values()),
                pair_menu=pair_count, suffixes=sorted(suffixes), fits=sorted(x for x, _, _ in full),
                pairs=sorted(pairs))


def replay(packet, result, title=TITLE, words=WORDS):
    suffixes = []
    local_fits = {}
    counts = {name: [0] * len(WIDTHS) for name in packet}
    n_suffix = 0
    for name, cells in packet.items():
        word_relations = []
        for word in words:
            candidates = {}
            for i in range(len(cells) - len(word) + 1):
                rel = tuple(zip(word, cells[i:i + len(word)]))
                if relation_degree(set(rel)) is not None:
                    candidates[i] = rel
            word_relations.append(candidates)

        def extend(i, start, next_at, mask, head, end):
            if i == len(words):
                suffixes.append((name, start, mask))
                for width in WIDTHS:
                    before = start - width
                    if before < len(title):
                        break
                    train = head.union(zip(title, cells[before - len(title):before]))
                    if relation_degree(train.union(end)) is not None:
                        local_fits[name, start, mask, width] = train, end
                return
            skips = range(3) if i else (0,)
            for skip in skips:
                j = next_at + skip
                row = word_relations[i].get(j)
                if row is not None and relation_degree(head.union(end, row)) is not None:
                    if i < 2:
                        extend(i + 1, start, j + len(words[i]), mask + ((skip,) if i else ()), head.union(row), end)
                    else:
                        extend(i + 1, start, j + len(words[i]), mask + (skip,), head, end + row)

        for start in word_relations[0]:
            extend(0, start, start, (), set(), ())
        for gaps in itertools.product((0, 1, 2), repeat=5):
            n = len(cells) + 1 - sum(map(len, words)) - sum(gaps)
            n_suffix += max(0, n)
            for i, width in enumerate(WIDTHS):
                counts[name][i] += max(0, n - len(title) - width)

    hits = []
    for (x, (head1, g)), (y, (head2, h)) in itertools.combinations(local_fits.items(), 2):
        if x[0] == y[0] or x[-1] == y[-1]:
            continue
        opening = head1 | head2
        seen = {value for _, value in opening}
        if all(sum(value in seen for _, value in tail) >= 8 for tail in (g, h)):
            if relation_degree(opening.union(g, h)) is not None:
                hits.append(tuple(sorted((x, y))))
    n_pair = sum(p * q for a, b in itertools.combinations(counts.values(), 2)
                 for i, p in enumerate(a) for j, q in enumerate(b) if i != j)
    assert (result["suffix_menu"], result["title_menu"], result["pair_menu"]) == (
        n_suffix, sum(sum(row) for row in counts.values()), n_pair)
    assert result["suffixes"] == sorted(suffixes)
    assert result["fits"] == sorted(local_fits)
    assert result["pairs"] == sorted(hits)


def plant(case, words=WORDS, seed=20261203162000):
    rng = random.Random(seed + case)
    sample = rng.sample(range(83), 52)
    chart = {letter: tuple(sample[2 * i:2 * i + 2]) for i, letter in enumerate(string.ascii_uppercase)}
    shifted = dict(zip(string.ascii_uppercase, list(chart.values())[1:] + list(chart.values())[:1]))
    filler = sorted(set(range(83)) - set(itertools.chain.from_iterable(chart.values())))
    shared, split = {}, {}
    planted = []
    for i, name in enumerate(NAMES):
        mask = MASKS[9 * case + i]
        width = 6 + (case + i) % 11
        first_at = (5 * case + 3 * i) % 40
        suffix = first_at + len(TITLE) + width
        planted.append((name, suffix, mask, width))
        background = []
        for _ in range(150):
            background.append(rng.choice([x for x in filler if not background or x != background[-1]]))
        prefix = background[:]
        end = background[:]
        counts = Counter()
        second_title = suffix + len(words[0]) + mask[0]
        for w, index in zip((TITLE,) + words, [first_at, *(suffix + a for a, _ in offsets(words, mask))]):
            for j, letter in enumerate(w):
                rank = counts[letter] & 1
                counts[letter] += 1
                prefix[index + j] = chart[letter][rank]
                end[index + j] = (chart if index <= second_title else shifted)[letter][rank]
        shared[name] = tuple(prefix)
        split[name] = tuple(end)
    for packet in (shared, split):
        assert all(x != y for cells in packet.values() for x, y in zip(cells, cells[1:]))
    return shared, split, list(sorted(planted))


def abbreviated(result):
    return {key: len(value) if isinstance(value, list) else value for key, value in result.items()}


def same_as_packed(packet, expanded, title=TITLE, words=WORDS):
    packed = scan_packed(packet, (title, "".join(words[:2]), "".join(words[2:])))
    t = len(words[0]) + len(words[1])
    assert sorted((name, i + t) for name, i, mask in expanded["suffixes"] if mask == PACKED) == sorted(
        packed["second_title_and_greeting"])
    assert sorted((name, i + t, width) for name, i, mask, width in expanded["fits"] if mask == PACKED) == sorted(
        packed["full_local"])
    assert sorted(tuple(sorted(((a, i + t, u), (b, j + t, v))))
                  for (a, i, m1, u), (b, j, m2, v) in expanded["pairs"] if m1 == m2 == PACKED) == sorted(
        tuple(sorted((x, y))) for x, y in packed["transfers"] if x[-1] != y[-1])


def main():
    before = time.monotonic()
    report = {"controls": []}
    for case in range(27):
        shared, split, planted = plant(case)
        expected = set(itertools.combinations(planted, 2))
        for mode, packet in (("shared", shared), ("split", split)):
            result = scan(packet)
            replay(packet, result)
            same_as_packed(packet, result)
            recovered = len(expected.intersection(result["pairs"]))
            assert recovered == (len(expected) if mode == "shared" else 0), (case, mode, recovered)
            report["controls"].append(dict(case=case, mode=mode, injected=len(expected), recovered=recovered,
                                           **abbreviated(result)))
    report["control_seconds"] = time.monotonic() - before
    packet, frame = physical_packet(JSON, CSV)
    assert packet == load_csv()
    result = scan(packet)
    replay(packet, result)
    same_as_packed(packet, result)
    report["eye"] = result
    if result["pairs"]:
        nulls = {"source": [], "euler": []}
        for draw in range(199):
            rng = random.Random(20261203163000 + draw)
            scrambled = []
            for word in (TITLE,) + WORDS:
                letters = list(word)
                rng.shuffle(letters)
                scrambled.append("".join(letters))
            for label, inputs, title, words in (("source", packet, scrambled[0], tuple(scrambled[1:])),
                                                 ("euler", euler_packet(packet, draw), TITLE, WORDS)):
                null = scan(inputs, title, words)
                replay(inputs, null, title, words)
                nulls[label].append(abbreviated(null))
        report["nulls"] = nulls
        report["tails"] = {name: (1 + sum(row["pairs"] >= len(result["pairs"]) for row in records), 200)
                           for name, records in nulls.items()}
    report["frame"] = frame
    report["seconds"] = time.monotonic() - before
    RESULT.with_name("spacers.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"eye": abbreviated(result), "seconds": report["seconds"]}, indent=2))


if __name__ == "__main__":
    main()
