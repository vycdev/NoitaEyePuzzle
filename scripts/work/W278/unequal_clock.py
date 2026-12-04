"""Certify held evidence that transfers from another panel at a different clock."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
from random import Random
import time

from crib import WORDS
from run import RESULTS, PROTOCOL, load_eyes, sha
from homophony import Cell, cells_for, placements
from interruption import catalogue

SEED = 278226661
FLOOR = 4


def expanded_cells(row, eyes):
    cells = []
    for side, (panel, t, start) in enumerate(zip(row.panels, (row.title, 1 - row.title), row.starts)):
        title = WORDS[t] + (" " if row.spaces else "")
        frame = row.marker if row.interrupted_side == side else None
        for offset, ch in enumerate(title + WORDS[2]):
            pos = start + offset + (frame is not None and start + offset >= frame)
            cells.append(Cell(side, pos, ch, eyes[panel][pos], side == 1 and offset >= len(title)))
    return tuple(cells)


def primary(cells, other_body):
    counts = defaultdict(Counter)
    left = defaultdict(set)
    for c in cells:
        counts[c.glyph][c.letter] += 1
        if c.side == 0:
            left[c.glyph, c.letter].add(c.position)
    costs = ({}, {})
    for c in (x for x in cells if x.held):
        if not (left[c.glyph, c.letter] - {c.position}):
            continue
        histogram = counts[c.glyph]
        extra = max(histogram.values()) - histogram[c.letter]
        for cost in costs if other_body[c.position] != c.glyph else costs[:1]:
            cost[c.glyph] = min(extra, cost.get(c.glyph, extra))
    minimum = sum(sum(labels.values()) - max(labels.values()) for labels in counts.values())
    support = tuple(len(cost) for cost in costs)
    bounds = tuple(minimum + sum(sorted(cost.values())[:FLOOR]) if count >= FLOOR else None
                   for cost, count in zip(costs, support))
    return minimum == 0, support, bounds


def independent(cells, physical_first):
    original = {(c.glyph, c.letter) for c in cells}
    alphabet = {c.glyph for c in cells}
    left = [c for c in cells if c.side == 0]
    held = [c for c in cells if c.held]
    broad = {(h.glyph, h.letter) for h in held
             for t in left if h.glyph == t.glyph and h.letter == t.letter and h.position != t.position}
    strict = {(g, letter) for g, letter in broad
              if any(c.glyph == g and c.letter == letter and physical_first[c.position] != g for c in held)}
    maximum = tuple(len({g for g, _ in opted}) for opted in (broad, strict))
    results = []
    for selected, n in zip((broad, strict), maximum):
        if n < FLOOR:
            results.append(None)
            continue
        states = {0: 0}
        for glyph in alphabet:
            build = {}
            decoded = [c.letter for c in cells if c.glyph == glyph]
            for letter in set(decoded):
                score = int((glyph, letter) in selected)
                for attained, kept in states.items():
                    key = min(FLOOR, attained + score)
                    build[key] = max(build.get(key, 0), kept + decoded.count(letter))
            states = build
        results.append(len(cells) - states[FLOOR])
    return len(original) == len(alphabet), maximum, tuple(results)


def exhaustive(cells, first):
    minima = [None, None]
    for retained_bits in product((False, True), repeat=len(cells)):
        kept = [c for c, retained in zip(cells, retained_bits) if retained]
        if len({(c.glyph, c.letter) for c in kept}) != len({c.glyph for c in kept}):
            continue
        candidates = [b for b in kept if b.held and any(
            a.side == 0 and a.glyph == b.glyph and a.letter == b.letter and a.position != b.position for a in kept
        )]
        scores = (len({c.glyph for c in candidates}),
                  len({c.glyph for c in candidates if first[c.position] != c.glyph}))
        for i, score in enumerate(scores):
            if score >= FLOOR:
                loss = len(cells) - len(kept)
                minima[i] = loss if minima[i] is None else min(minima[i], loss)
    return tuple(minima)


def controls():
    rng = Random(SEED)
    distribution = Counter()
    for i in range(128):
        names = "ABCD"
        shift = 0 if i % 3 == 1 else 1 + rng.randrange(3)
        labels = rng.sample(range(20), 4)
        left = [Cell(0, k, n, g, False) for k, (n, g) in enumerate(zip(names, labels))]
        right = [
            Cell(1, shift + k, n, g if i % 3 != 2 else rng.choice(labels), True)
            for k, (n, g) in enumerate(zip(names, labels))
        ]
        if i % 2:
            left.append(Cell(0, 8, "E", labels[0], False))
        physical = [81] * 12
        for c in left:
            physical[c.position] = c.glyph
        cells = tuple(left + right)
        code = primary(cells, physical)
        assert code == independent(cells, physical)
        assert code[2] == exhaustive(cells, physical)
        if i % 3 == 0:
            assert code[1] == (4, 4)
        elif i % 3 == 1:
            assert code[1] == (0, 0)
        distribution[code[1] + code[2]] += 1
    return [[*k, n] for k, n in distribution.items()]


def census(rows, body, raw, build):
    population = Counter()
    complete = Counter()
    four = Counter()
    best = [None, None]
    some = []
    for row in rows:
        equations = build(row)
        p = row.panels[0]
        for c in equations:
            assert c.glyph == raw[row.panels[c.side]][c.position + 1][3]
        legal, n, need = primary(equations, body[p])
        independently = tuple(trigram[3] for trigram in raw[p][1:])
        assert (legal, n, need) == independent(equations, independently)
        population[n] += 1
        if legal:
            complete[n] += 1
        four[need] += 1
        if n[0] >= FLOOR:
            some.append([row.serialize(), legal, n, need])
            for i, loss in enumerate(need):
                if loss is not None:
                    best[i] = loss if best[i] is None else min(best[i], loss)
    return {
        "tested": len(rows),
        "population": [[*k, n] for k, n in sorted(population.items())],
        "exact": [[*k, n] for k, n in sorted(complete.items())],
        "four_losses": [[*k, n] for k, n in four.items()],
        "minimum_omissions": best,
        "potentially_powered": some,
    }


def protocol():
    text = PROTOCOL.read_text()
    heading = "### Follow-up 6 — Bound forecasts beyond same-clock rejoining\n"
    return text.split(heading, 1)[1].split("\n#### Outcome\n", 1)[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    args = parser.parse_args()
    t0 = time.perf_counter()
    fixed = protocol()
    tiny = controls()
    eyes, raw = load_eyes()
    baseline = census(placements(eyes), eyes, raw, lambda row: cells_for(WORDS, row, eyes))
    framed = census(catalogue(eyes), eyes, raw, lambda row: expanded_cells(row, eyes))
    output = {
        "qualification": tiny, "all_offsets": baseline, "interrupted": framed,
        "started_utc": args.started_utc, "elapsed_s": time.perf_counter() - t0,
        "protocol_sha256": sha(fixed.encode()), "source_sha256": sha(Path(__file__).read_bytes()),
        "seed": SEED,
    }
    (RESULTS / "unequal_clock.json").write_text(json.dumps(output, separators=(",", ":")) + "\n")
    print(output["elapsed_s"], [(arm["tested"], arm["minimum_omissions"], arm["exact"])
                                for arm in (baseline, framed)])


if __name__ == "__main__":
    main()
