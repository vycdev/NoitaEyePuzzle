"""Fixed short phase charts for the two complete W299 excerpts."""

from collections import Counter, defaultdict
import csv
from itertools import combinations, product
import json
from random import Random
from time import perf_counter
from typing import NamedTuple

import screen
import replay

TAGS = tuple(range(2, 11)) + ("orientation",)
SEED = 2990210
MOD = 83
H = 21


class Leg(NamedTuple):
    start: int
    arm: int
    head: str
    tags: tuple
    raw: tuple
    corrected: tuple
    chart: dict
    oracle: tuple


def physical_tags(frames):
    tags = {panel: tuple(int(coords[0][0] > coords[2][0]) for coords, _, _ in cells[1:])
            for panel, cells in frames.items()}
    csv_tags = defaultdict(list)
    with (screen.ROOT / screen.framing.CSV).open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if int(row["index"]) == 0:
                continue
            panel = row["message"][0].upper() + row["message"][-1]
            assert row["type"] in ("up", "down")
            csv_tags[panel].append(int(row["type"] == "down"))
    assert tags == {panel: tuple(t) for panel, t in csv_tags.items()}
    return tags


def tags_at(tag, panel, start, stop, orientations):
    if tag == "orientation":
        return orientations[panel][start:stop]
    return tuple(i % tag for i in range(start, stop))


def bind(word, tags, glyphs):
    chart, reverse = {}, {}
    for c, phase, glyph in zip(word, tags, glyphs):
        if ((phase, c) in chart and chart[phase, c] != glyph
                or (phase, glyph) in reverse and reverse[phase, glyph] != c):
            return None
        chart[phase, c] = glyph
        reverse[phase, glyph] = c
    return chart


def partitions(word, tags, corrected):
    for phase in set(tags):
        take = [i for i, t in enumerate(tags) if t == phase]
        text = tuple(word[i] for i in take)
        glyphs = tuple(corrected[i] for i in take)
        if replay.kernel(text) != replay.kernel(glyphs):
            return False
    return True


def opportunities(head, held, other, tags):
    trained = set(zip(tags, head))
    reference = tuple((i, c) for i, c in enumerate(held) if (tags[H + i], c) in trained)
    difference = tuple(i for i, (c, d) in enumerate(zip(held, other))
                       if c != d and (tags[H + i], c) in trained and (tags[H + i], d) in trained)
    return reference, difference


def build_leg(tag, spelling, arm, panel, start, version, data, orientations):
    head = screen.HEADS[spelling][version]
    span = data[panel][start:start + H + max(map(len, screen.HOLDS.values()))]
    tags = tags_at(tag, panel, start, start + len(span), orientations)
    raw = tuple(span)
    corrected = tuple((g - arm * i) % MOD for i, g in enumerate(raw, start))
    assert len(tags) == len(raw)
    chart = bind(head, tags[:H], corrected[:H])
    assert (chart is not None) == partitions(head, tags[:H], corrected[:H])
    other = screen.OTHER[version]
    oracle = opportunities(head, screen.HOLDS[version], screen.HOLDS[other], tags)
    return Leg(start, arm, head, tags, raw, corrected, chart, oracle)


def complete(leg, held, other):
    n = H + len(held)
    if leg.chart is None:
        return None, False, False, (), False
    typed = leg.head + held
    chart = bind(typed, leg.tags[:n], leg.corrected[:n])
    exact = partitions(typed, leg.tags[:n], leg.corrected[:n])
    assert (chart is not None) == exact
    if not exact:
        return None, False, False, (), False
    strict = len(set(chart.values())) == len(chart)
    forecasts, differs = opportunities(leg.head, held, other, leg.tags)
    true = tuple((i, c, (leg.chart[leg.tags[H + i], c] + leg.arm * (leg.start + H + i)) % MOD)
                 for i, c in forecasts)
    assert all(leg.raw[H + i] == predicted for i, _, predicted in true)
    power = len(true) >= 4 and len({c for _, c, _ in true}) >= 3
    for i, c in enumerate(typed):
        assert (chart[leg.tags[i], c] + leg.arm * (leg.start + i)) % MOD == leg.raw[i]
    return chart, power, bool(differs), true, strict


def fit_in_bounds(atlas, bodies, row, offset, order):
    return all(start + offset + H + len(screen.HOLDS[v]) <= len(bodies[panel])
               for (panel, start, _), v in zip(atlas[row], order))


def roster(atlas, bodies, orientations, full_stats=False):
    cache = {}
    active = []
    stats = defaultdict(Counter)
    tags_by_row = [(row, t, spelling, arm, offset)
                   for row, t, spelling, arm, offset in product(atlas, TAGS, screen.SPELLINGS, (0, 1), (0, 4))]
    for row, tag, spelling, arm, offset in tags_by_row:
        placements = tuple((panel, begin + offset) for panel, begin, _ in atlas[row])
        for order in screen.ORDERS:
            if not fit_in_bounds(atlas, bodies, row, offset, order):
                continue
            selected_legs = []
            for (panel, start), v in zip(placements, order):
                k = (tag, spelling, arm, panel, start, v)
                if k not in cache:
                    cache[k] = build_leg(tag, spelling, arm, panel, start, v, bodies, orientations)
                selected_legs.append(cache[k])
            oracle_threshold = all(len(x.oracle[0]) >= 4 and len({c for _, c in x.oracle[0]}) >= 3
                                   for x in selected_legs)
            distinct = any(x.oracle[1] for x in selected_legs)
            legal_head = all(leg.chart is not None for leg in selected_legs)
            if full_stats:
                group = stats[str(tag), order in screen.MIXED]
                group.update(bounds=1, oracle=oracle_threshold and distinct, training=legal_head)
            if legal_head:
                active.append(((row, offset, tag, spelling, arm, order), placements, selected_legs))
    return active, stats


def menu(active, held, detailed=False):
    edges, qualified, exact = [], [], []
    ledger = defaultdict(Counter)
    for ident, placements, legs in active:
        row, offset, tag, spelling, arm, order = ident
        a, b = [complete(leg, held[v], held[screen.OTHER[v]]) for leg, v in zip(legs, order)]
        if a[0] is None or b[0] is None:
            continue
        mixed = order in screen.MIXED
        strict = a[-1] and b[-1]
        group = ledger[str(tag), mixed]
        group.update(exact=1, strict_exact=strict)
        exact.append(ident)
        if mixed and a[1] and b[1] and (a[2] or b[2]):
            edges.append(tuple(panel for panel, _ in placements))
            qualified.append(ident)
            group["qualified"] += 1
    count = replay.matching(edges)
    assert count == screen.matching(tuple(sorted({tuple(sorted(x)) for x in edges})))
    totals = {"score": count, "mixed_exact_count": sum(x[-1] in screen.MIXED for x in exact),
              "same_exact_count": sum(x[-1] not in screen.MIXED for x in exact)}
    if detailed:
        totals.update(exact=exact, qualified=qualified, ledger=ledger)
    return totals


def check_physical(active, results, frames):
    exact = set(results["exact"])
    n = 0
    for ident, placements, legs in active:
        if ident not in exact:
            continue
        order = ident[-1]
        for (panel, start), v, leg in zip(placements, order, legs):
            held = screen.HOLDS[v]
            word = leg.head + held
            chart, *rest = complete(leg, held, screen.HOLDS[screen.OTHER[v]])
            assert chart is not None
            inverse = {(p, glyph): letter for (p, letter), glyph in chart.items()}
            assert len(inverse) == len(chart)
            recovered = []
            for i, glyph in enumerate(frames[panel][start + 1:start + len(word) + 1]):
                raw = replay.read_observed(glyph)
                if ident[2] == "orientation":
                    coords = glyph[0]
                    assert leg.tags[i] == int(coords[0][0] > coords[2][0])
                recovered.append(inverse[leg.tags[i], (raw - leg.arm * (start + i)) % MOD])
                n += 1
            assert "".join(recovered) == word
    return n


def synthetic_shapes(bodies, old_frames):
    synthetic = {}
    for panel, new in bodies.items():
        coordinates = old_frames[panel]
        synthetic[panel] = [(xyz, replay.physical.base5(glyph), glyph)
                            for glyph, (xyz, _, _) in zip([66] + new, coordinates)]
        assert len(new) + 1 == len(synthetic[panel])
    return synthetic


def controls(atlas, bodies, frames, orientations, nulls):
    rng = Random(SEED)
    row_pairs = [(a, b) for a, b in combinations(atlas, 2)
                 if not ({p for p, _, _ in atlas[a]} & {p for p, _, _ in atlas[b]})
                 and fit_in_bounds(atlas, bodies, a, 0, "AB") and fit_in_bounds(atlas, bodies, b, 4, "BA")]
    tested = []
    by_tag_with_nulls = Counter()
    for tag, spelling, arm in product(TAGS, screen.SPELLINGS, (0, 1)):
        selected = rng.choice(row_pairs)
        packet = {panel: [rng.randrange(MOD) for _ in old] for panel, old in bodies.items()}
        nominated = []
        for row, offset, order in zip(selected, (0, 4), screen.MIXED):
            true_exposure = []
            includes_doubles = []
            for (panel, begin, _), v in zip(atlas[row], order):
                start = begin + offset
                head = screen.HEADS[spelling][v]
                word = head + screen.HOLDS[v]
                tags = tags_at(tag, panel, start, start + len(word), orientations)
                key = {}
                for phase in sorted(set(tags)):
                    letters = sorted({c for t, c in zip(tags, word) if t == phase})
                    key.update({(phase, c): g for c, g in zip(letters, rng.sample(range(MOD), len(letters)))})
                emitted = [(arm * i + key[p, c]) % MOD for i, (c, p) in enumerate(zip(word, tags), start)]
                packet[panel][start:start + len(word)] = emitted
                other = screen.HOLDS[screen.OTHER[v]]
                power, different = opportunities(head, screen.HOLDS[v], other, tags)
                true_exposure.append((len(power), len({c for _, c in power}), len(different)))
                includes_doubles.append(any(a == b for a, b in zip(emitted, emitted[1:])))
            ident = (row, offset, tag, spelling, arm, order)
            qualified = all(n >= 4 and k >= 3 for n, k, _ in true_exposure) and any(k for _, _, k in true_exposure)
            nominated.append({"id": ident, "oracle": true_exposure, "no_double_span": [not x for x in includes_doubles],
                              "true_qualifies": qualified})
        prepared, _ = roster(atlas, packet, orientations)
        positive = menu(prepared, screen.HOLDS, detailed=True)
        for item in nominated:
            assert item["id"] in positive["exact"]
            assert item["true_qualifies"] == (item["id"] in positive["qualified"])
        physical_cells = check_physical(prepared, positive, synthetic_shapes(packet, frames))
        tail = None
        if positive["score"] >= 2 and by_tag_with_nulls[tag] < 2:
            control_scores = [menu(prepared, draw)["score"] for draw in nulls]
            tail = [1 + sum(n >= positive["score"] for n in control_scores), 1 + len(nulls)]
            by_tag_with_nulls[tag] += 1
        tested.append({"tag": tag, "spelling": spelling, "arm": arm, "nominated": nominated,
                       "score": positive["score"], "tail": tail, "physical_cells": physical_cells})
    return {"seed": SEED, "packets": tested}


def main():
    started = perf_counter()
    atlas, bodies, frames = replay.physical.load_frames()
    orientations = physical_tags(frames)
    nulls = list(replay.null_words(screen.HOLDS))
    bank = controls(atlas, bodies, frames, orientations, nulls)
    prepared, stats = roster(atlas, bodies, orientations, full_stats=True)
    eyes = menu(prepared, screen.HOLDS, detailed=True)
    for k, row in eyes.pop("ledger").items():
        stats[k].update(row)
    eye_cells = check_physical(prepared, eyes, frames)
    null_grades = [menu(prepared, draw) for draw in nulls]
    tail = [1 + sum(r["score"] >= eyes["score"] for r in null_grades), 1 + len(nulls)]
    alternation = {}
    for panel, angles in orientations.items():
        alternation[panel] = sum(t != ((i % 2 + angles[0]) % 2) for i, t in enumerate(angles))
    result = {"controls": bank, "eye_grade": eyes, "eye_confirmed_physical_cells": eye_cells,
              "eye_by_tag": [[tag, mixed, counts] for (tag, mixed), counts in stats.items()],
              "eye_orientation_parity_mismatches": alternation, "null_grades": null_grades,
              "tail_inclusive": tail, "wall_seconds": perf_counter() - started}
    (replay.OUT / "phase_charts.json").write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n")
    print({"eye_score": eyes["score"], "eye_exact_mixed": eyes["mixed_exact_count"],
           "eye_exact_same": eyes["same_exact_count"], "tail": tail, "alternation": alternation,
           "positive_qualified": sum(c["true_qualifies"] for p in bank["packets"] for c in p["nominated"]),
           "seconds": result["wall_seconds"], "exact": eyes["exact"]})


if __name__ == "__main__":
    main()
