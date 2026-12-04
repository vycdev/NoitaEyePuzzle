"""One fixed extra physical slot inside either title at the opening fork."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import permutations, product
import json
from pathlib import Path
from random import Random
import time

from crib import PANELS, WORDS, forks, plan
from run import RESULTS, PROTOCOL, load_eyes, sha
from at_fork import source_draw, column_draw
from oracle import oracle_forks

SOURCE_SEED = 278226651
GLYPH_SEED = 278226652
PLANT_SEED = 278226653
FLOOR = 4


@dataclass(frozen=True)
class Interruption:
    panels: tuple
    title: int
    starts: tuple
    spaces: bool
    fork: int
    interrupted_side: int
    marker: int

    def serialize(self):
        return [*(PANELS[i] for i in self.panels), WORDS[self.title], *self.starts,
                self.spaces, self.fork, PANELS[self.panels[self.interrupted_side]], self.marker]


def catalogue(bodies):
    splits = forks(bodies)
    rows = []
    for (u, v), f in splits.items():
        assert f is not None
        for panels, a, spaces, side, marker in product(
            ((u, v), (v, u)), (0, 1), (False, True), (0, 1), (f - 1, f)
        ):
            lengths = (len(WORDS[a]), len(WORDS[1 - a]))
            width = (lengths[0] + (side == 0), lengths[1] + (side == 1))
            starts = [range(max(0, f + 1 - n), f + 1) for n in width]
            for origin in product(*starts):
                if origin[side] < marker < origin[side] + width[side] - 1:
                    rows.append(Interruption(panels, a, origin, spaces, f, side, marker))
    split_check = oracle_forks(bodies)
    assert split_check == splits
    oracle = set()
    for p, q in permutations(range(len(bodies)), 2):
        f = split_check[tuple(sorted((p, q)))]
        for a, first, second, side, marker in product((0, 1), range(f + 1), range(f + 1), (0, 1), (f - 1, f)):
            offsets = [list(range(start, start + len(WORDS[t]) + (side == s)))
                       for s, (start, t) in enumerate(((first, a), (second, 1 - a)))]
            if all(f in cells for cells in offsets) and marker in offsets[side][1:-1]:
                rests = (first, second)
                oracle.update(Interruption((p, q), a, rests, space, f, side, marker)
                              for space in (True, False))
    assert set(rows) == oracle and len(rows) == len(oracle)
    return rows


def stable_chart(equations):
    spelling = {}
    for glyph, letter in equations:
        if spelling.setdefault(glyph, letter) != letter:
            return None
    return spelling


def evaluate(words, bodies, rows, physical=None):
    counts = Counter()
    witnesses = []
    maximum = 0

    @lru_cache(maxsize=None)
    def slot(panel, start, title, spacing, marker):
        text = words[title] + (" " if spacing else "") + words[2]
        stop = start + len(text) + (marker is not None)
        positions = tuple(i for i in range(start, stop) if i != marker)
        if marker is not None:
            oracle_positions = tuple(start + k + (start + k >= marker) for k in range(len(text)))
        else:
            oracle_positions = tuple(range(start, stop))
        assert positions == oracle_positions
        assert len(text) == len(positions) and stop <= len(bodies[panel])
        glyphs = tuple(bodies[panel][i] for i in positions)
        parts = tuple(zip(glyphs, text))
        cut = len(text) - len(words[2])
        return text, positions, stable_chart(parts), parts[:cut], parts[cut:], frozenset(parts)

    for row in rows:
        decoded = tuple(slot(panel, start, title, row.spaces,
                             row.marker if side == row.interrupted_side else None)
                        for side, (panel, start, title) in enumerate(zip(
                            row.panels, row.starts, (row.title, 1 - row.title))))
        (a, pa, amap, title_a, suffix_a, set_a), (b, pb, bmap, title_b, suffix_b, set_b) = decoded
        exact = amap is not None and bmap is not None and all(g not in amap or amap[g] == letter
                                                              for g, letter in bmap.items())
        required = set_a | set_b
        assert exact == (len(required) == len({g for g, _ in required}))
        if not exact:
            continue
        training = title_a + title_b + suffix_a
        frozen = stable_chart(training)
        assert frozen is not None
        held = sum(frozen.get(g) == letter for g, letter in suffix_b)
        independent = sum(any(g == known and letter == value for known, value in training)
                          for g, letter in suffix_b)
        assert held == independent
        counts[held] += 1
        if held >= FLOOR:
            maximum = max(maximum, held)
        if physical is not None:
            details = []
            for side, (panel, text, positions) in enumerate(zip(row.panels, (a, b), (pa, pb))):
                reverse = dict(required)
                glyphs = [physical[panel][p + 1][3] for p in positions]
                assert "".join(reverse[g] for g in glyphs) == text
                assert glyphs == [bodies[panel][p] for p in positions]
                if side == row.interrupted_side:
                    g = physical[panel][row.marker + 1][3]
                    glyphs.insert(row.marker - row.starts[side], g)
                assert glyphs == list(bodies[panel][row.starts[side]:row.starts[side] + len(glyphs)])
                details.append({"text": text, "retained_body_indices": positions, "replayed_span": glyphs})
            panel = row.panels[row.interrupted_side]
            witnesses.append({
                "row": row.serialize(), "held": held, "marker_physical": physical[panel][row.marker + 1],
                "spans": details,
            })
    return {
        "maximum": maximum, "exact": sum(counts.values()), "exact_by_held": dict(counts),
    }, witnesses


def certification():
    rng = Random(PLANT_SEED)
    witnesses = []
    for i in range(16):
        primary = plan(i)
        f = primary.start + 1
        side = i % 2
        marker = f if i % 4 in (0, 1) or f <= 2 else f - 1
        starts = [f, f]
        starts[side] = marker - 1
        row = Interruption(primary.panels, primary.first_title, tuple(starts), primary.spaces, f, side, marker)
        original = tuple(WORDS[a] + (" " if row.spaces else "") + WORDS[2]
                         for a in (row.title, 1 - row.title))
        names = sorted(set("".join(original)))
        pool = [g for g in range(83) if g != 66]
        picked = rng.sample(pool, len(names) + 1)
        chart = dict(zip(names, picked))
        extra = picked[-1]
        filler = sorted(set(pool) - set(picked))
        bodies = []
        for _ in PANELS:
            body = [66]
            for _ in range(63):
                body.append(rng.choice([g for g in filler if g != body[-1]]))
            bodies.append(body)
        for k, (panel, text, start) in enumerate(zip(row.panels, original, starts)):
            values = [chart[ch] for ch in text]
            if k == side:
                values.insert(marker - start, extra)
            bodies[panel][start:start + len(values)] = values
            assert list(values) == bodies[panel][start:start + len(values)]
        bodies[row.panels[1 - side]][:f] = bodies[row.panels[side]][:f]
        assert oracle_forks(bodies)[tuple(sorted(row.panels))] == f
        assert all(g != h for body in bodies for g, h in zip(body, body[1:]))
        control, _ = evaluate(WORDS, bodies, [row])
        assert control["maximum"] == 6 and control["exact"] == 1
        assert bodies[row.panels[side]][marker] == extra
        if side == 0:
            logical_index = starts[0] + len(original[0]) - len(WORDS[2]) + 1
        else:
            logical_index = starts[0] + len(original[0]) - len(WORDS[2])
        held = starts[1] + len(original[1]) - len(WORDS[2]) + (side == 1)
        assert bodies[row.panels[0]][logical_index] == chart["N"]
        assert bodies[row.panels[1]][held] == chart["N"]
        bodies[row.panels[1]][held] = chart["T"]
        after, _ = evaluate(WORDS, bodies, [row])
        assert after["exact"] == 0
        assert bodies[row.panels[0]][logical_index] == chart["N"]
        assert bodies[row.panels[side]][marker] == extra
        witnesses.append({"placement": row.serialize(), "marker_glyph": extra, "held_mutation": held,
                          "expected": chart["N"], "mutated": chart["T"]})
    return witnesses


def protocol():
    text = PROTOCOL.read_text()
    heading = "### Follow-up 5 — One physical interruption at the fork\n"
    return text.split(heading, 1)[1].split("\n#### Outcome\n", 1)[0]


def record():
    tested = certification()
    eyes, physical = load_eyes()
    rows = catalogue(eyes)
    observed, witnesses = evaluate(WORDS, eyes, rows, physical)
    sources, columns = [], []
    source_rng, column_rng = Random(SOURCE_SEED), Random(GLYPH_SEED)
    if observed["maximum"] >= FLOOR:
        for _ in range(199):
            words = source_draw(source_rng)
            source, _ = evaluate(words, eyes, rows)
            sources.append(dict(source, words=words))
            shuffled, rejected = column_draw(eyes, column_rng)
            glyphs, _ = evaluate(WORDS, shuffled, rows)
            columns.append(dict(glyphs, rejected_column_proposals=rejected))
    return {
        "qualification": tested, "tested": len(rows),
        "rows_by_fork": dict(Counter(row.fork for row in rows)),
        "observed": dict(observed, exact_rows=witnesses),
        "source_null": sources, "glyph_null": columns,
        "source_inclusive": 1 + sum(draw["maximum"] >= observed["maximum"] for draw in sources) if sources else None,
        "glyph_inclusive": 1 + sum(draw["maximum"] >= observed["maximum"] for draw in columns) if columns else None,
        "null_denominator": 1 + len(sources) if sources else None,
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
        seeds={"sources": SOURCE_SEED, "columns": GLYPH_SEED, "plants": PLANT_SEED},
    )
    (RESULTS / "interruption.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print({k: result[k] for k in ("elapsed_s", "tested", "source_inclusive", "glyph_inclusive")})


if __name__ == "__main__":
    main()
