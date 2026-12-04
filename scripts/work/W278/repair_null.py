"""Price one omission per title/ending span across the full W278 offset menu."""
from __future__ import annotations

import argparse
from collections import Counter
from functools import lru_cache
from itertools import product
import json
from pathlib import Path
from random import Random
import time

from crib import PANELS, WORDS
from run import RESULTS, PROTOCOL, load_eyes, sha
from at_fork import source_draw, column_draw
from homophony import Cell, FLOOR, cells_for, placements

SOURCE_SEED = 278226631
GLYPH_SEED = 278226632
CONTROL_SEED = 278226633
ZERO = (0, 0)


def independent_retention(cells):
    """For each retained glyph spelling, optimize forecasts under two loss caps."""
    groups = {c.glyph: tuple(x for x in cells if x.glyph == c.glyph) for c in cells}
    frontier = {(0, 0): 0}
    for group in groups.values():
        options = set()
        for letter in {x.letter for x in group}:
            remains = [x for x in group if x.letter == letter]
            cost = tuple(sum(x.side == side and x.letter != letter for x in group) for side in range(2))
            makes_forecast = any(x.held for x in remains) and any(not x.held for x in remains)
            options.add((*cost, int(makes_forecast)))
        next_frontier = {}
        for (u, v), score in frontier.items():
            for a, b, support in options:
                if u + a <= 1 and v + b <= 1:
                    key = (u + a, v + b)
                    next_frontier[key] = max(score + support, next_frontier.get(key, 0))
        frontier = next_frontier
    return max(((3 - sum(losses), n) for losses, n in frontier.items() if n >= FLOOR), default=ZERO)


def conflicts_and_forecasts(cells):
    chart = {}
    for c in cells:
        before = chart.setdefault(c.glyph, c)
        if c.letter != before.letter:
            return (before, c), ()
    trained = {}
    for c in cells:
        if not c.held:
            trained.setdefault(c.glyph, c)
    forecast = tuple((trained[c.glyph], c) for c in cells if c.held and c.glyph in trained)
    return (), forecast


def branch(cells):
    """An omitted-cell witness has to hit an endpoint of every clash."""
    def scan(retained, omitted):
        conflict, predictions = conflicts_and_forecasts(retained)
        if not conflict:
            score = (3 - len(omitted), len(predictions)) if len(predictions) >= FLOOR else ZERO
            return [(score, omitted, predictions)] if score != ZERO else []
        options = []
        used_sides = {c.side for c in omitted}
        for c in conflict:
            if c.side not in used_sides:
                options.extend(scan(tuple(x for x in retained if x != c), omitted + (c,)))
        return options

    options = scan(cells, ())
    best = max((x[0] for x in options), default=ZERO)
    return best, [x[1:] for x in options if x[0] == best]


def exhaustive(cells):
    best = ZERO
    first = (None,) + tuple(c for c in cells if c.side == 0)
    second = (None,) + tuple(c for c in cells if c.side == 1)
    for left, right in product(first, second):
        selected = tuple(c for c in cells if c not in (left, right))
        if any(len({c.letter for c in selected if c.glyph == g}) > 1 for g in {c.glyph for c in selected}):
            continue
        forecasts = 0
        for c in selected:
            if c.held and any(g.glyph == c.glyph and g.letter == c.letter for g in selected if not g.held):
                forecasts += 1
        if forecasts >= FLOOR:
            best = max(best, (3 - (left is not None) - (right is not None), forecasts))
    return best


def qualifications():
    rng = Random(CONTROL_SEED)
    distribution = Counter()
    for test in range(128):
        if test < 64:
            left = [rng.choice("ABCD") for _ in range(4)]
            right = rng.sample(list("ABCD"), 4)
            cells = tuple(Cell(s, i, letter, rng.randrange(5), s == 1)
                          for s, plain in enumerate((left, right)) for i, letter in enumerate(plain))
        else:
            codes = rng.sample(range(9), 6)
            cells = tuple(Cell(s, i, letter, g, s == 1) for s in range(2)
                          for i, (letter, g) in enumerate(zip("ABCD", codes)))
            fixtures = (
                ((0, codes[4]), (0, codes[5])),
                ((0, codes[0]), (1, codes[5])),
                ((0, codes[0]), (1, codes[1])),
                ((0, codes[0]), (0, codes[1])),
            )
            cells += tuple(Cell(side, 4 + i, letter, g, False)
                           for i, ((side, g), letter) in enumerate(zip(fixtures[test % 4], "EF")))
        score = branch(cells)[0]
        assert score == independent_retention(cells) == exhaustive(cells)
        distribution[score] += 1
    assert all(distribution[(n, 4)] for n in (1, 2, 3))
    return [[*score, n] for score, n in sorted(distribution.items())]


def screen_catalog(words, bodies, rows, capture=False):
    """Retain only rows with at least four possible learned held equations."""
    @lru_cache(maxsize=None)
    def packed(panel, start, text):
        return frozenset((ord(c) << 7) | bodies[panel][start + i] for i, c in enumerate(text))

    @lru_cache(maxsize=None)
    def name_masks(panel, start, text):
        counts = {}
        for pos, letter in enumerate(text, start):
            glyph = bodies[panel][pos]
            counts[glyph] = counts.get(glyph, 0) | (1 << ord(letter))
        return counts

    @lru_cache(maxsize=None)
    def ending(panel, start):
        labels = bodies[panel][start:start + len(words[2])]
        coded = tuple((ord(c) << 7) | g for g, c in zip(labels, words[2]))
        bits = tuple((g, 1 << ord(c)) for g, c in zip(labels, words[2]))
        return coded, bits

    best = ZERO
    qualified = []
    counts = Counter()
    for row in rows:
        first, second = row.panels
        a, b = row.starts
        separator = " " if row.spaces else ""
        left = words[row.title] + separator + words[2]
        right = words[1 - row.title] + separator
        held_codes, held_bits = ending(second, b + len(right))

        train_a = packed(first, a, left)
        train_b = packed(second, b, right)
        eligible = sum(k in train_a or k in train_b for k in held_codes)
        mask_a = name_masks(first, a, left)
        mask_b = name_masks(second, b, right)
        assert eligible == sum(bool((mask_a.get(g, 0) | mask_b.get(g, 0)) & flag) for g, flag in held_bits)
        if eligible < FLOOR:
            continue
        counts["support_candidates"] += 1
        cells = cells_for(words, row, bodies)
        score, witnesses = branch(cells)
        assert score == independent_retention(cells)
        if score == ZERO:
            continue
        counts["feasible"] += 1
        best = max(best, score)
        if capture:
            qualified.append((row, score, witnesses, cells))
    return {"score": best, "support_candidates": counts["support_candidates"],
            "feasible": counts["feasible"]}, qualified


def provenance(row, c, physical):
    panel = row.panels[c.side]
    index = c.position + 1
    pair, face, digits, glyph, eyes = physical[panel][index]
    assert glyph == c.glyph
    return [PANELS[panel], c.position, index, c.letter, c.held, glyph, pair, face, digits, eyes]


def deliver(qualified, physical):
    output = []
    for row, score, witnesses, cells in qualified:
        evidence = []
        for omissions, predictions in witnesses:
            kept = tuple(c for c in cells if c not in omissions)
            candidate = {c.glyph: c.letter for c in kept}
            assert all(candidate[c.glyph] == c.letter for c in kept)
            conflicts = [[provenance(row, x, physical) for x in (c, other)]
                         for c in omissions
                         for other in kept if c.glyph == other.glyph and c.letter != other.letter]
            evidence.append({
                "omitted": [provenance(row, c, physical) for c in omissions],
                "conflicts": conflicts,
                "forecasts": [[provenance(row, c, physical) for c in pair] for pair in predictions],
                "retained_source_spans": [
                    "".join(c.letter if c not in omissions else "?" for c in
                            sorted((x for x in cells if x.side == side), key=lambda x: x.position))
                    for side in range(2)
                ],
            })
        output.append({"row": row.serialize(), "score": score, "evidence": evidence})
    return output


def protocol():
    text = PROTOCOL.read_text()
    heading = "### Follow-up 3 — Price the bounded repair across the whole offset menu\n"
    return text.split(heading, 1)[1].split("\n#### Outcome\n", 1)[0]


def record():
    tested = qualifications()
    eyes, physical = load_eyes()
    rows = placements(eyes)
    observed, qualified = screen_catalog(WORDS, eyes, rows, capture=True)
    evidence = deliver(qualified, physical)

    source_rng, glyph_rng = Random(SOURCE_SEED), Random(GLYPH_SEED)
    source, glyphs = [], []
    for _ in range(199):
        words = source_draw(source_rng)
        counts, _ = screen_catalog(words, eyes, rows)
        source.append(dict(counts, words=words))
        shuffled, rejections = column_draw(eyes, glyph_rng)
        counts, _ = screen_catalog(WORDS, shuffled, rows)
        glyphs.append(dict(counts, rejected_column_proposals=rejections))
    maximum = observed["score"]
    return {
        "qualification": tested, "tested": len(rows),
        "observed": dict(observed, witnesses=evidence), "source_null": source, "glyph_null": glyphs,
        "source_inclusive": 1 + sum(draw["score"] >= maximum for draw in source),
        "glyph_inclusive": 1 + sum(draw["score"] >= maximum for draw in glyphs),
        "null_denominator": 200,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--started-utc", required=True)
    args = parser.parse_args()
    t0 = time.perf_counter()
    fixed = protocol()
    result = record()
    result.update(
        started_utc=args.started_utc, elapsed_s=time.perf_counter() - t0,
        protocol_sha256=sha(fixed.encode()), source_sha256=sha(Path(__file__).read_bytes()),
        seeds={"sources": SOURCE_SEED, "columns": GLYPH_SEED, "tiny": CONTROL_SEED},
    )
    (RESULTS / "repair_null.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print({k: result[k] for k in ("elapsed_s", "tested", "source_inclusive", "glyph_inclusive")})


if __name__ == "__main__":
    main()
