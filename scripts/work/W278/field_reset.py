"""Test a shared but separately trained chart for the ending."""
from __future__ import annotations

import argparse
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
from random import Random
import time

from crib import PANELS, PARITY, STATIONARY, WORDS, plan, tag_text
from run import RESULTS, PROTOCOL, load_eyes, sha
from at_fork import source_draw, column_draw
from homophony import Placement, cells_for, bound, placements
from oracle import oracle_forks

SOURCE_SEED = 278226641
GLYPH_SEED = 278226642
PLANT_SEED = 278226643
FLOOR = 4


def title_chart(text, cipher):
    known = {}
    for letter, glyph in zip(text, cipher):
        before = known.setdefault(glyph, letter)
        if before != letter:
            return None
    return known


def ending_check(left, right):
    if len(set(left)) != 6 or len(set(right)) != 6:
        return None
    inverse = {glyph: k for k, glyph in enumerate(left)}
    for k, glyph in enumerate(right):
        if glyph in inverse and inverse[glyph] != k:
            return None
    return sum(a == b for a, b in zip(left, right))


def title_laws(texts, glyphs):
    compatible = []
    for law in (PARITY, STATIONARY):
        bindings = set()
        for text, cipher in zip(texts, glyphs):
            bindings.update(zip(tag_text(text, law), cipher))
        if len(bindings) == len({tag for tag, _ in bindings}) == len({g for _, g in bindings}):
            compatible.append(law)
    return compatible


def evaluate(words, bodies, rows, physical=None):
    counts = Counter()
    witnesses = []
    maximum = 0

    @lru_cache(maxsize=None)
    def slot(panel, start, title, spaces):
        text = words[title] + (" " if spaces else "")
        suffix_start = start + len(text)
        present = bodies[panel][start:suffix_start]
        suffix = bodies[panel][suffix_start:suffix_start + len(words[2])]
        return text, present, suffix, title_chart(text, present), frozenset(zip(present, text))

    for row in rows:
        first, second = row.panels
        a, b = row.starts
        w, g, x, cmap, eq1 = slot(first, a, row.title, row.spaces)
        v, h, y, dmap, eq2 = slot(second, b, 1 - row.title, row.spaces)
        title_exact = cmap is not None and dmap is not None and all(g not in cmap or cmap[g] == letter
                                                                  for g, letter in dmap.items())
        required = eq1 | eq2
        assert title_exact == (len(required) == len({gg for gg, _ in required}))
        counts["title_exact"] += title_exact
        matched = ending_check(x, y)
        # Compare all positional counterparts of every symbol in the two physical windows.
        independent_end = (
            len(set(x + y)) == len({(glyph, i) for suffix in (x, y) for i, glyph in enumerate(suffix)})
        )
        assert (matched is not None) == independent_end
        counts["ending_exact"] += independent_end
        if matched is None:
            continue
        direct = sum(1 for i, value in enumerate(y) if value in x and x.index(value) == i)
        assert matched == direct
        counts["ending_six"] += matched == 6
        if not title_exact:
            continue
        counts["joint_exact"] += 1
        counts["joint_six"] += matched == 6
        if matched >= FLOOR:
            maximum = max(maximum, matched)
            counts["qualified"] += 1
        if physical is not None:
            left = physical[first][a + 1:a + 1 + len(w) + len(words[2])]
            right = physical[second][b + 1:b + 1 + len(v) + len(words[2])]
            assert tuple(t[3] for t in left) == g + x
            assert tuple(t[3] for t in right) == h + y
            # Keep observed homophone choices for exact forward replay.
            restored_titles = ["".join(dict(required)[label] for label in chart) for chart in (g, h)]
            restored_endings = ["".join(dict(zip(x + y, words[2] * 2))[label] for label in chart)
                                for chart in (x, y)]
            assert restored_titles == [w, v] and restored_endings == [words[2]] * 2
            witnesses.append({
                "row": row.serialize(), "supported": matched, "title_laws": title_laws((w, v), (g, h)),
                "title_texts": restored_titles, "ending_texts": restored_endings,
                "glyphs": [g + x, h + y], "ending_physical": [left[-6:], right[-6:]],
            })

    keys = ("title_exact", "ending_exact", "ending_six", "joint_exact", "joint_six", "qualified")
    return dict(maximum=maximum, **{k: counts[k] for k in keys}), witnesses


def qualifications():
    rng = Random(PLANT_SEED)
    witnesses = []
    for i in range(16):
        primary = plan(i)
        f = primary.start + 1
        starts = [f, f]
        starts[i % 2] = max(1, f - (i % 3))
        row = Placement(primary.panels, primary.first_title, tuple(starts), primary.spaces, f)
        titles = tuple(WORDS[a] + (" " if row.spaces else "") for a in (row.title, 1 - row.title))
        names = sorted(set("".join(titles)))
        pool = [g for g in range(83) if g != 66]
        picked = rng.sample(pool, len(names) + 6)
        title = dict(zip(names, picked[:len(names)]))
        end = dict(zip("OSTRA", picked[len(names):]))
        end["N"] = title["E"]
        alternate = picked[-1]
        filler = sorted(set(pool) - set(picked))
        bodies = []
        for _ in PANELS:
            body = [66]
            for _ in range(63):
                body.append(rng.choice([g for g in filler if g != body[-1]]))
            bodies.append(body)
        for side, (panel, start, text) in enumerate(zip(row.panels, row.starts, titles)):
            values = [title[x] for x in text]
            values.extend(alternate if i % 2 and side == 1 and x == "R" else end[x] for x in WORDS[2])
            bodies[panel][start:start + len(values)] = values
        earlier = 0 if row.starts[0] <= row.starts[1] else 1
        p, q = row.panels[earlier], row.panels[1 - earlier]
        bodies[q][:f] = bodies[p][:f]
        assert oracle_forks(bodies)[tuple(sorted(row.panels))] == f
        assert all(a != b for body in bodies for a, b in zip(body, body[1:]))
        control, _ = evaluate(WORDS, bodies, [row])
        value = 5 if i % 2 else 6
        assert control["maximum"] == value and control["joint_exact"] == 1
        assert bound(cells_for(WORDS, row, bodies)).loss > 0
        held = row.starts[1] + len(titles[1])
        trained = bodies[row.panels[0]][row.starts[0] + len(titles[0])]
        assert trained == end["N"]
        bodies[row.panels[1]][held] = end["T"]
        after, _ = evaluate(WORDS, bodies, [row])
        assert after["ending_exact"] == 0 and after["title_exact"] == 1
        assert bodies[row.panels[0]][row.starts[0] + len(titles[0])] == trained
        witnesses.append({"placement": row.serialize(), "fit": value,
                          "held_mutation_index": held, "expected": trained, "mutated": end["T"]})
    return witnesses


def protocol():
    text = PROTOCOL.read_text()
    heading = "### Follow-up 4 — Separate shared charts for the titles and the ending\n"
    return text.split(heading, 1)[1].split("\n#### Outcome\n", 1)[0]


def record():
    tested = qualifications()
    eyes, physical = load_eyes()
    rows = placements(eyes)
    observed, witnesses = evaluate(WORDS, eyes, rows, physical)
    sources, columns = [], []
    source_rng, column_rng = Random(SOURCE_SEED), Random(GLYPH_SEED)
    for _ in range(199):
        words = source_draw(source_rng)
        counts, _ = evaluate(words, eyes, rows)
        sources.append(dict(counts, words=words))
        shuffled, rejected = column_draw(eyes, column_rng)
        counts, _ = evaluate(WORDS, shuffled, rows)
        columns.append(dict(counts, rejected_column_proposals=rejected))
    return {
        "qualification": tested, "tested": len(rows),
        "observed": dict(observed, exact_rows=witnesses),
        "source_null": sources, "glyph_null": columns,
        "source_inclusive": 1 + sum(draw["maximum"] >= observed["maximum"] for draw in sources),
        "glyph_inclusive": 1 + sum(draw["maximum"] >= observed["maximum"] for draw in columns),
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
        seeds={"sources": SOURCE_SEED, "columns": GLYPH_SEED, "plants": PLANT_SEED},
    )
    (RESULTS / "field_reset.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print({k: result[k] for k in ("elapsed_s", "tested", "source_inclusive", "glyph_inclusive")})


if __name__ == "__main__":
    main()
