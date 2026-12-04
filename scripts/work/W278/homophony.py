"""Sharp fixed-crib support and erasure bounds over all title offsets."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, permutations, product
import json
from pathlib import Path
from random import Random
import time

from crib import PANELS, WORDS, forks, plan
from run import RESULTS, PROTOCOL, load_eyes, sha
from at_fork import column_draw, source_draw
from oracle import oracle_forks

TINY_SEED = 278226621
SOURCE_SEED = 278226622
GLYPH_SEED = 278226623
PLANT_SEED = 278226624
FLOOR = 4


@dataclass(frozen=True)
class Placement:
    panels: tuple
    title: int
    starts: tuple
    spaces: bool
    fork: int

    def serialize(self):
        return [*(PANELS[i] for i in self.panels), WORDS[self.title], *self.starts, self.spaces, self.fork]


@dataclass(frozen=True)
class Cell:
    side: int
    position: int
    letter: str
    glyph: int
    held: bool


@dataclass(frozen=True)
class Bound:
    loss: int
    four_loss: int | None
    potential: int
    cap: bool
    cap_four: bool

    @property
    def score(self):
        return self.potential if self.loss == 0 and self.potential >= FLOOR else 0


def placements(bodies):
    splits = forks(bodies)
    rows = []
    for (i, j), f in splits.items():
        assert f is not None
        for panels, a, spaces in product(((i, j), (j, i)), (0, 1), (False, True)):
            starts = [range(max(0, f + 1 - len(WORDS[k])), f + 1) for k in (a, 1 - a)]
            rows.extend(Placement(panels, a, start, spaces, f) for start in product(*starts))
    checked = set()
    for i, j in permutations(range(len(bodies)), 2):
        f = oracle_forks(bodies)[tuple(sorted((i, j)))]
        for a, spaces in product((0, 1), (True, False)):
            left = [k for k in range(f + 1) if f in range(k, k + len(WORDS[a]))]
            right = [k for k in range(f + 1) if f in range(k, k + len(WORDS[1 - a]))]
            checked.update(Placement((i, j), a, (x, y), spaces, f) for x, y in product(left, right))
    assert checked == set(rows) and len(checked) == len(rows)
    return rows


def cells_for(words, row, bodies):
    stem = tuple(words[k] + (" " if row.spaces else "") for k in (row.title, 1 - row.title))
    sections = []
    for side, (panel, start, prefix) in enumerate(zip(row.panels, row.starts, stem)):
        text = prefix + words[2]
        cells = tuple(Cell(side, start + k, x, bodies[panel][start + k], side == 1 and k >= len(prefix))
                      for k, x in enumerate(text))
        sections.append((cells[:len(prefix)], cells[len(prefix):]))
    return sections[0][0] + sections[1][0] + sections[0][1] + sections[1][1]


def cap_by_retention(groups, support):
    states = {(0, 0): 0}
    for glyph, counts in groups.items():
        sizes = tuple(sum(count[side] for count in counts.values()) for side in range(2))
        options = [(sizes[0] - count[0], sizes[1] - count[1], int((glyph, letter) in support))
                   for letter, count in counts.items()]
        new_states = {}
        for (used_a, used_b), n in states.items():
            for da, db, offered in options:
                a, b = used_a + da, used_b + db
                if a <= 1 and b <= 1:
                    new_states[a, b] = max(new_states.get((a, b), 0), n + offered)
        states = new_states
        if not states:
            break
    return bool(states), max(states.values(), default=0) >= FLOOR


def bound(cells):
    groups = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    training, held = set(), set()
    for cell in cells:
        groups[cell.glyph][cell.letter][cell.side] += 1
        (held if cell.held else training).add((cell.glyph, cell.letter))
    support = training & held
    cost = 0
    extras = []
    for glyph, counts in groups.items():
        best = max(map(sum, counts.values()))
        cost += sum(map(sum, counts.values())) - best
        offered = [sum(count) for x, count in counts.items() if (glyph, x) in support]
        if offered:
            extras.append(best - max(offered))
    four = cost + sum(sorted(extras)[:FLOOR]) if len(extras) >= FLOOR else None
    cap, cap_four = cap_by_retention(groups, support) if cost <= 2 else (False, False)
    return Bound(cost, four, len(extras), cap, cap_four)


def audit(cells):
    train = tuple(c for c in cells if not c.held)
    reserved = tuple(c for c in cells if c.held)
    assert len({c.letter for c in reserved}) == len(reserved)
    candidates = {(h.glyph, h.letter) for h in reserved for t in train
                  if h.glyph == t.glyph and h.letter == t.letter}
    glyphs = sorted({c.glyph for c in cells})
    # Maximize retained equations with each attained forecast count, capped at four.
    states = {0: 0}
    for glyph in glyphs:
        matching = tuple(c.letter for c in cells if c.glyph == glyph)
        next_states = {}
        for previous, kept in states.items():
            for letter in set(matching):
                n = min(FLOOR, previous + ((glyph, letter) in candidates))
                next_states[n] = max(next_states.get(n, 0), kept + matching.count(letter))
        states = next_states

    def cannot_share(retained):
        seen = {}
        for c in retained:
            first = seen.setdefault(c.glyph, c)
            if first.letter != c.letter:
                return first, c
        return ()

    def branch(retained, used):
        conflict = cannot_share(retained)
        if not conflict:
            evidence = sum(any(t.glyph == h.glyph and t.letter == h.letter
                               for t in retained if not t.held) for h in retained if h.held)
            return True, evidence >= FLOOR
        children = [branch(tuple(c for c in retained if c != candidate),
                           used | {candidate.side})
                    for candidate in conflict if candidate.side not in used]
        return any(a for a, _ in children), any(b for _, b in children)

    cap, cap_four = branch(cells, set())
    return Bound(
        len(cells) - max(states.values()),
        len(cells) - states[FLOOR] if FLOOR in states else None,
        len({g for g, _ in candidates}),
        cap, cap_four,
    )


def exhaustive(cells):
    best = len(cells)
    best_four = None
    cap = cap_four = False
    for keep in product((False, True), repeat=len(cells)):
        retained = tuple(c for c, k in zip(cells, keep) if k)
        if any(a.glyph == b.glyph and a.letter != b.letter for a, b in combinations(retained, 2)):
            continue
        omitted = tuple(c for c, k in zip(cells, keep) if not k)
        predictions = sum(any(t.glyph == h.glyph and t.letter == h.letter
                              for t in retained if not t.held) for h in retained if h.held)
        best = min(best, len(omitted))
        within = all(sum(c.side == side for c in omitted) <= 1 for side in range(2))
        cap |= within
        if predictions >= FLOOR:
            best_four = len(omitted) if best_four is None else min(best_four, len(omitted))
            cap_four |= within
    return best, best_four, cap, cap_four


def tiny_controls():
    rng = Random(TINY_SEED)
    summary = Counter()
    for i in range(128):
        if i < 64:
            first = [rng.choice("ABCD") for _ in range(4)]
            second = [rng.choice("ABCD") for _ in range(2)] + rng.sample(list("ABCD"), 2)
            cells = tuple(Cell(side, k, x, rng.randrange(5), side == 1 and k >= 2)
                          for side, letters in enumerate((first, second)) for k, x in enumerate(letters))
        else:
            codes = rng.sample(range(9), 4)
            cells = tuple(Cell(side, k, x, code, side == 1)
                          for side in range(2) for k, (x, code) in enumerate(zip("ABCD", codes)))
            alternatives = (codes[0], codes[0]) if i % 2 else (codes[0], codes[1])
            cells += tuple(Cell(0, 4 + j, "E", code, False) for j, code in enumerate(alternatives))
        witness = bound(cells)
        assert witness == audit(cells)
        assert exhaustive(cells) == (witness.loss, witness.four_loss, witness.cap, witness.cap_four)
        summary[(witness.four_loss is not None, witness.cap, witness.cap_four)] += 1
    return [[*k, n] for k, n in sorted(summary.items())]


def full_controls():
    rng = Random(PLANT_SEED)
    rows = []
    for i in range(16):
        primary = plan(i)
        f = primary.start + 1
        starts = [f, f]
        starts[i % 2] = max(1, f - (i % 3))
        row = Placement(primary.panels, primary.first_title, tuple(starts), primary.spaces, f)
        words = tuple(WORDS[a] + (" " if row.spaces else "") + WORDS[2]
                      for a in (row.title, 1 - row.title))
        names = sorted(set("".join(words))) + ["second S alias"]
        chart = dict(zip(names, rng.sample([g for g in range(83) if g != 66], len(names))))
        filler = sorted(set(range(83)) - {66} - set(chart.values()))
        bodies = []
        for _ in PANELS:
            body = [66]
            for _ in range(63):
                body.append(rng.choice([g for g in filler if g != body[-1]]))
            bodies.append(body)
        for panel, start, word in zip(row.panels, row.starts, words):
            occurrence = 0
            values = []
            for x in word:
                occurrence += (x == "S")
                tag = "second S alias" if x == "S" and occurrence >= 2 else x
                values.append(chart[tag])
            bodies[panel][start:start + len(values)] = values
        earlier = 0 if row.starts[0] <= row.starts[1] else 1
        a, b = row.panels[earlier], row.panels[1 - earlier]
        bodies[b][:f] = bodies[a][:f]
        assert all(x != y for body in bodies for x, y in zip(body, body[1:]))
        actual_fork = oracle_forks(tuple(tuple(body) for body in bodies))[tuple(sorted(row.panels))]
        assert f == actual_fork
        cells = cells_for(WORDS, row, bodies)
        hit = bound(cells)
        assert hit == audit(cells) and hit.loss == 0 and hit.score == 6

        held = [c for c in cells if c.held]
        for c, char in zip(held[:2], "EI"):
            bodies[row.panels[1]][c.position] = chart[char]
        bad = bound(cells_for(WORDS, row, bodies))
        assert bad == audit(cells_for(WORDS, row, bodies))
        assert bad.loss == 2 and bad.four_loss == 2 and not bad.cap
        rows.append({"placement": row.serialize(), "exact_forecasts": hit.score,
                     "mutated_minimum_omissions": bad.loss, "mutated_four_loss": bad.four_loss})
    return rows


def conflict_witness(cells, row, physical):
    first = {}
    for c in cells:
        before = first.setdefault(c.glyph, c)
        if before.letter == c.letter:
            continue
        coords = []
        for cell in (before, c):
            p = row.panels[cell.side]
            raw = cell.position + 1
            r, face, digits, glyph, eyes = physical[p][raw]
            assert glyph == cell.glyph
            coords.append([PANELS[p], raw, cell.letter, r, face, digits, eyes])
        return coords
    return None


def protocol():
    s = PROTOCOL.read_text()
    heading = "### Follow-up 2 — All title offsets spanning the fork under a shared homophonic chart\n"
    return s.split(heading, 1)[1].split("\n#### Outcome\n", 1)[0]


def null_menu(eyes, rows, observed):
    sources, columns = [], []
    source_rng, column_rng = Random(SOURCE_SEED), Random(GLYPH_SEED)
    for _ in range(199):
        words = source_draw(source_rng)
        bodies, rejected = column_draw(eyes, column_rng)
        for collection, source, glyphs in ((sources, words, eyes), (columns, WORDS, bodies)):
            maximum = 0
            for row in rows:
                cells = cells_for(source, row, glyphs)
                result = bound(cells)
                assert result == audit(cells)
                maximum = max(maximum, result.score)
            collection.append(maximum)
    return {"source_maxima": sources, "glyph_maxima": columns,
            "source_inclusive": 1 + sum(score >= observed for score in sources),
            "glyph_inclusive": 1 + sum(score >= observed for score in columns)}


def record():
    tiny = tiny_controls()
    plants = full_controls()
    eyes, physical = load_eyes()
    rows = placements(eyes)
    observed = 0
    results = []
    exact = []
    example = []
    for row in rows:
        cells = cells_for(WORDS, row, eyes)
        result = bound(cells)
        assert result == audit(cells), row
        results.append([*row.serialize(), result.loss, result.four_loss, result.potential,
                        result.cap, result.cap_four])
        observed = max(observed, result.score)
        if result.loss == 0:
            glyph_to_letter = {c.glyph: c.letter for c in cells}
            original = []
            for side in (0, 1):
                ordered = sorted((c for c in cells if c.side == side), key=lambda c: c.position)
                decoded = "".join(glyph_to_letter[c.glyph] for c in ordered)
                intended = WORDS[row.title if side == 0 else 1 - row.title]
                intended += (" " if row.spaces else "") + WORDS[2]
                assert decoded == intended
                original.append(decoded)
                assert [c.glyph for c in ordered] == [eyes[row.panels[side]][c.position] for c in ordered]
            exact.append([row.serialize(), result.potential, original])
        elif len(example) < 12:
            example.append([row.serialize(), conflict_witness(cells, row, physical)])
    return {"tiny": tiny, "plants": plants, "tested": len(rows),
            "row_schema": ["training_panel", "held_panel", "training_title", "training_start",
                           "held_start", "space", "fork", "minimum_omissions",
                           "minimum_with_four_forecasts", "potential_forecasts", "one_per_span",
                           "one_per_span_with_four_forecasts"],
            "rows": results, "exact": exact, "examples": example, "maximum": observed,
            "null": null_menu(eyes, rows, observed) if observed else None}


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
        seeds={"tiny": TINY_SEED, "source": SOURCE_SEED, "glyph": GLYPH_SEED, "plant": PLANT_SEED},
    )
    (RESULTS / "homophony.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print({"tested": result["tested"], "exact": len(result["exact"]), "forecast_maximum": result["maximum"],
           "elapsed_s": result["elapsed_s"]})


if __name__ == "__main__":
    main()
