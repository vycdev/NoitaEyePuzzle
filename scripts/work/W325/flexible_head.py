"""Exhaust independent double collapse and a short gap in the literal formula."""

import json
import random
import re
import unicodedata
from itertools import groupby, product
from time import perf_counter

from scripts.work.W325 import additive_clock, fixed_clocks, replay, screen


SEED = 3258000
GAPS = range(4)


def renderings(line):
    words = screen.words(line)
    segments = []
    for word in words:
        for letter, group in groupby(word):
            cluster = "".join(group)
            segments.append((cluster,) if len(cluster) == 1 else (letter, cluster))
    result = {"".join(parts) for parts in product(*segments)}
    original = "".join(words)
    runs = []
    start = 0
    for token in re.findall("[A-ZÄÖÅ]+", unicodedata.normalize("NFC", line.upper())):
        for match in re.finditer(r"([A-ZÄÖÅ])\1+", token):
            runs.append(tuple(range(start + match.start() + 1, start + match.end())))
        start += len(token)
    independently = set()
    for mask in product((False, True), repeat=len(runs)):
        deleted = {i for omit, run in zip(mask, runs) if omit for i in run}
        independently.add("".join(c for i, c in enumerate(original) if i not in deleted))
    assert result == independently
    return tuple(sorted(result))


def phase_rows(first, second, start, split, left, right):
    return tuple((i, c, glyph) for begin, term, span in
                 ((start, first, left), (split, second, right))
                 for i, (c, glyph) in enumerate(zip(term, span), begin))


def joined(first, second, start, split, a, b):
    assert len(first) == len(a) and len(second) == len(b)
    points = phase_rows(first, second, start, split, a, b)
    histories = ({}, {})
    accepted = True
    for i, letter, glyph in points:
        forward, backward = histories
        x, y = (i % 2, letter), (i % 2, glyph)
        if (x in forward and forward[x] != glyph) or (y in backward and backward[y] != letter):
            accepted = False
            break
        forward[x] = glyph
        backward[y] = letter
    oracle = True
    for phase in (0, 1):
        source = tuple(letter for i, letter, _ in points if i % 2 == phase)
        glyphs = tuple(g for i, _, g in points if i % 2 == phase)
        exact = not replay.discrepancies(source, glyphs, 1)
        if exact:
            replay.read_exact("".join(source), glyphs, 1, 0)
        oracle = oracle and exact
    assert accepted == oracle
    return accepted


def candidates(first, span, start, links, kernels, independent=False):
    possible = ({(span[b] - span[a]) * inv % 83 for a, b, inv in links}
                if links else set(range(83)))
    if links and len(possible) != 1:
        possible.clear()
    fits = []
    for r in sorted(possible):
        corrected = additive_clock.shift(span, start, r)
        if screen.bind(first, corrected, start, 2)[0] is not None:
            fits.append(r)
    if independent:
        assert fits == additive_clock.exhaustive_rates(span, start, 2, kernels)
    return fits


def line_rules(text):
    kernels = [fixed_clocks.head_kernel(text[p::2]) for p in (0, 1)]
    previous = {}
    links = []
    for i, letter in enumerate(text):
        key = (i % 2, letter)
        if key in previous:
            j = previous[key]
            links.append((j, i, pow(i - j, -1, 83)))
        else:
            previous[key] = i
    return links, kernels


def controls(firsts, seconds):
    rng = random.Random(SEED)
    rows = []
    for case in range(24):
        a = rng.choice(firsts)
        b = rng.choice(seconds)
        start = rng.randrange(0, 75)
        gap = case % 4
        split = start + len(a) + gap
        r = 0 if case < 12 else rng.randrange(1, 83)
        alphabet = sorted(set(a + b))
        tables = [dict(zip(alphabet, rng.sample(screen.LABELS, len(alphabet)))) for _ in range(2)]
        left, right = screen.encode(a, tables, start, 2), screen.encode(b, tables, split, 2)
        raw_a = [(g + r * i) % 83 for i, g in enumerate(left, start)]
        raw_b = [(g + r * i) % 83 for i, g in enumerate(right, split)]
        carrier = [rng.randrange(83) for _ in range(start)] + raw_a
        carrier += [rng.randrange(83) for _ in range(gap)] + raw_b
        found = candidates(a, carrier[start:start + len(a)], start, *line_rules(a), independent=True)
        assert found == [r]
        first = additive_clock.shift(carrier[start:start + len(a)], start, r)
        second = additive_clock.shift(carrier[split:split + len(b)], split, r)
        assert first == left and second == right and joined(a, b, start, split, first, second)
        repeated, _ = line_rules(b)
        assert repeated
        _, position, _ = repeated[0]
        damaged = list(second)
        damaged[position] = next(g for g in range(83) if g not in tables[(split + position) % 2].values())
        assert not joined(a, b, start, split, first, damaged)
        rows.append((a, b, start, gap, r, split + position))
    return rows


def main():
    begun = perf_counter()
    base = json.loads((screen.OUT / "SCREEN.json").read_text(encoding="utf-8"))
    formula = base["source"][0]["literal"][:2]
    firsts, seconds = map(renderings, formula)
    control = controls(firsts, seconds)
    bodies, frames = replay.physical_data()
    first_line, complete, variants = [], [], []
    counts = dict(first_line_geometries=0, head_geometries=0, independently_tested_rates=0,
                  extensions_tested=0)
    for a in firsts:
        links, kernels = line_rules(a)
        variants.append((a, len(links)))
        for panel, body in bodies.items():
            counts["first_line_geometries"] += len(body) - len(a) + 1
            for b, gap in product(seconds, GAPS):
                counts["head_geometries"] += len(body) - len(a) - len(b) - gap + 1
            for start in range(len(body) - len(a) + 1):
                length = len(a)
                raw_a = body[start:start + length]
                rates = candidates(a, raw_a, start, links, kernels, independent=True)
                counts["independently_tested_rates"] += 83
                for r in rates:
                    first_line.append((panel, start, a, r))
                    x = additive_clock.shift(raw_a, start, r)
                    for b, gap in product(seconds, GAPS):
                        split = start + length + gap
                        raw_b = body[split:split + len(b)]
                        if len(raw_b) != len(b):
                            continue
                        counts["extensions_tested"] += 1
                        y = additive_clock.shift(raw_b, split, r)
                        if joined(a, b, start, split, x, y):
                            assert tuple(tri["value"] for tri in frames[panel][start + 1:start + 1 + length]) == raw_a
                            assert tuple(tri["value"] for tri in frames[panel][split + 1:split + 1 + len(b)]) == raw_b
                            complete.append((panel, start, a, b, gap, r))
    receipt = dict(controls=control, renderings=[firsts, seconds], first_line_constraints=variants,
                   counts=counts, first_line=first_line, complete=complete,
                   bodies_with_raw_heads=sorted({x[0] for x in complete if x[-1] == 0}),
                   bodies_with_additive_heads=sorted({x[0] for x in complete}),
                   wall_seconds=perf_counter() - begun)
    screen.dump(screen.OUT / "FLEXIBLE_HEAD.json", receipt)
    print(counts, len(first_line), len(complete), receipt["bodies_with_raw_heads"],
          receipt["bodies_with_additive_heads"], receipt["wall_seconds"])


if __name__ == "__main__":
    main()
