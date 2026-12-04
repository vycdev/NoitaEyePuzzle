"""One interior source omission or physical marker per W306 line."""

from collections import Counter
from dataclasses import dataclass
from itertools import product
import json
import random
from time import perf_counter

from scripts.work.W306 import contexts, placement, replay, sampling, screen as base

CLOCKS = ("full", "emitted")
KINDS = ("none", "marker", "omission")
PLANT_SEED = 30607
NULL_SEED = 20261204314
DRAWS = 99
LENGTHS = (base.HEAD_LENGTH, base.TAIL_LENGTH)


@dataclass(frozen=True)
class Edit:
    kind: str
    index: int
    width: int
    source_indices: tuple
    glyph_indices: tuple
    tags: tuple


def edits(source, line_no, clock):
    line = source[line_no]
    width = len(line)
    stem = base.STEMS[line_no]
    natural = tuple(range(width))
    preceding = "" if line_no == 0 else source[0][-1]

    def tagged(text):
        return tuple((char, int(char == previous))
                     for char, previous in zip(text, preceding + text if preceding else " " + text))

    unchanged = tagged(line)
    yield Edit("none", -1, width, natural, natural, unchanged)
    for i in range(1, width):
        indices = tuple(j for j in range(width + 1) if j != i)
        yield Edit("marker", i, width + 1, natural, indices, unchanged)
    for i in range(1, width - 1):
        if stem <= i < stem + len(base.STEM):
            continue
        indices = tuple(j for j in natural if j != i)
        if clock == "full":
            tokens = tuple(unchanged[j] for j in indices)
        else:
            tokens = tagged("".join(line[j] for j in indices))
        yield Edit("omission", i, width - 1, indices, natural[:-1], tokens)


def compatible(body, source_edits, audit=False):
    hits = []
    for edit in source_edits:
        kernel = placement.signature(edit.tags)
        constraints = [(edit.glyph_indices[j], edit.glyph_indices[i])
                       for i, j in enumerate(kernel) if i != j]
        for start in range(base.MASK, len(body) - edit.width + 1):
            repeats_pass = all(body[start + i] == body[start + j] for i, j in constraints)
            if repeats_pass or audit:
                values = tuple(body[start + i] for i in edit.glyph_indices)
                conflict = replay.first_conflict(edit.tags, values) if audit else None
                if audit:
                    assert (conflict is None) == (placement.signature(values) == kernel)
                    if conflict is None:
                        assert repeats_pass
                if repeats_pass and placement.signature(values) == kernel:
                    hits.append((start, edit, values))
    return hits


def grade(first_edit, second_edit, head, tail):
    h, t = first_edit.tags, second_edit.tags
    source, glyphs = h + t, head + tail
    conflict = replay.first_conflict(source, glyphs)
    trained = dict(zip(h, head))
    assert replay.first_conflict(h, head) is None
    forecasts = {i: trained[tag] for i, tag in enumerate(t) if tag in trained}
    hits = [i for i, predicted in forecasts.items() if predicted == tail[i]]
    distinct = len({t[i] for i in hits})
    outside = len({t[i] for i in hits if second_edit.source_indices[i] >= 5})
    if conflict is None:
        chart = dict(zip(source, glyphs))
        reverse = dict(zip(glyphs, source))
        assert tuple(chart[tag] for tag in source) == glyphs
        assert tuple(reverse[glyph] for glyph in glyphs) == source
        assert placement.signature(source) == placement.signature(glyphs)
    return {
        "conflict": conflict, "forecasts": forecasts, "hits": hits,
        "distinct": distinct, "outside": outside,
        "qualifies": conflict is None and len(hits) >= 8 and distinct >= 4 and outside >= 3,
    }


def geometry_count(bodies, forms, row_pairs, registered):
    both = 0
    original = 0
    width_counts = tuple(Counter(edit.width for edit in line) for line in forms)
    for panel, body in bodies.items():
        for h, t in product(*width_counts):
            ways = width_counts[0][h] * width_counts[1][t]
            opportunities = max(0, len(body) - base.MASK - h - t + 1)
            expected = opportunities * (opportunities + 1) // 2
            counted = sum(max(0, len(body) - t - first - h + 1)
                          for first in range(base.MASK, len(body) - h + 1))
            assert expected == counted
            both += expected * ways
            framing = {(a, b) for a, b in row_pairs[panel]
                       if a >= base.MASK and a + h <= b and b + t <= len(body)}
            framing.update((a, a + h) for a in registered[panel]
                           if a >= base.MASK and a + h + t <= len(body))
            original += len(framing) * ways
    return both, original


def menu(source, bodies, row_pairs, registered, audit=False):
    counts, witnesses = {}, []
    for clock in CLOCKS:
        forms = tuple(tuple(edits(source, i, clock)) for i in (0, 1))
        count = Counter(exact=0, qualified=0, original_exact=0, original_qualified=0)
        if audit:
            count["frames"], count["original"] = geometry_count(bodies, forms, row_pairs, registered)
        for panel, body in bodies.items():
            first, second = (compatible(body, options, audit) for options in forms)
            for label, hits in (("head", first), ("tail", second)):
                count.update({f"{label}_{kind}": sum(edit.kind == kind for _, edit, _ in hits)
                              for kind in KINDS})
            for (a, edit1, head), (b, edit2, tail) in product(first, second):
                if a + edit1.width > b:
                    continue
                result = grade(edit1, edit2, head, tail)
                if result["conflict"] is not None:
                    continue
                planned = (a, b) in row_pairs[panel] or (a in registered[panel] and b == a + edit1.width)
                count["exact"] += 1
                count["qualified"] += int(result["qualifies"])
                count["original_exact"] += int(planned)
                count["original_qualified"] += int(planned and result["qualifies"])
                if audit:
                    witnesses.append({
                        "clock": clock, "frame": [panel, a, b], "original": planned,
                        "edits": [[edit.kind, edit.index] for edit in (edit1, edit2)],
                        "positions": [[start + i for i in edit.glyph_indices]
                                      for start, edit in ((a, edit1), (b, edit2))],
                        "replay": result,
                    })
        counts[clock] = count
    return counts, witnesses


def controls(source):
    rng = random.Random(PLANT_SEED)
    witnesses = []
    pairs = [p for p in product(KINDS, repeat=2) if p != ("none", "none")]
    for clock, kinds in product(CLOCKS, pairs):
        options = [list(edits(source, i, clock)) for i in (0, 1)]
        chosen = []
        for i, kind in enumerate(kinds):
            index = {"none": -1, "marker": 7, "omission": (3, 13)[i]}[kind]
            edit = next(e for e in options[i] if e.kind == kind and e.index == index)
            if kind == "omission":
                other_clock = "full" if clock == "emitted" else "emitted"
                opposed = next(x for x in edits(source, i, other_clock) if x.kind == kind and x.index == index)
                assert {k for k, (a, b) in enumerate(zip(edit.tags, opposed.tags)) if a != b} == {index}
            chosen.append(edit)
        h, t = 25, 51
        alphabet = tuple(dict.fromkeys(chosen[0].tags + chosen[1].tags))
        labels = rng.sample(range(83), len(alphabet) + 2)
        chart, marker, spare = dict(zip(alphabet, labels)), labels[-2], labels[-1]
        raw = [rng.randrange(83) for _ in range(130)]
        for start, edit in zip((h, t), chosen):
            raw[start + 1:start + edit.width + 1] = [marker] * edit.width
            for index, tag in zip(edit.glyph_indices, edit.tags):
                raw[start + index + 1] = chart[tag]
        cells = replay.physical_cells(replay.paint_carrier(raw))[1:]
        readings = [tuple(cells[start + i].value for i in edit.glyph_indices)
                    for start, edit in zip((h, t), chosen)]
        good = grade(*chosen, *readings)
        assert good["qualifies"]
        row_pairs, registered = {"plant": {(25, 51)}}, {"plant": set()}
        body = tuple(cell.value for cell in cells)
        _, matches = menu(source, {"plant": body}, row_pairs, registered, audit=True)
        edit_plan = [[edit.kind, edit.index] for edit in chosen]
        assert any(row["clock"] == clock and row["frame"] == ["plant", h, t]
                   and row["edits"] == edit_plan and row["replay"]["qualifies"] for row in matches)
        offset = next(i for i in good["hits"] if chosen[1].source_indices[i] >= 5)
        raw[t + chosen[1].glyph_indices[offset] + 1] = spare
        bad_cells = replay.physical_cells(replay.paint_carrier(raw))[1:]
        bad_tail = tuple(bad_cells[t + i].value for i in chosen[1].glyph_indices)
        bad = grade(*chosen, readings[0], bad_tail)
        assert bad["conflict"][1:] == (len(chosen[0].tags) + offset, "binding")
        witnesses.append({"clock": clock, "edits": edit_plan, "grade": good,
                          "mutation": offset, "rejection": bad})
    return witnesses


def qualify(counts):
    return sum(row["qualified"] for row in counts.values())


def main():
    start, begun = base.utc(), perf_counter()
    source = base.load_source((base.ROOT / base.SOURCE_PATH).read_bytes())
    plants = controls(source)
    bodies, starts, records = base.load_target((base.ROOT / base.TRIGRAMS).read_bytes())
    atlas = (base.ROOT / base.ATLAS).read_text()
    legs = base.atlas_rows(atlas)
    originals, _ = base.frames_for({p: len(bodies[p]) for p in base.NAMES}, starts, legs)
    geometry, _ = replay.audit_geometry(
        (base.ROOT / base.MESSAGES).read_bytes(), atlas, base.NAMES, records, starts, originals)
    row_pairs = {p: set(zip(seams, seams[1:])) for p, seams in starts.items()}
    registered = {p: {start for _, endpoints in legs for panel, start, _ in endpoints if panel == p}
                  for p in bodies}
    target, witnesses = menu(source, bodies, row_pairs, registered, audit=True)
    for row in witnesses:
        panel = row["frame"][0]
        row["physical"] = [{"glyphs": [geometry[panel][i].value for i in indices],
                            "pupils": [geometry[panel][i].coordinates for i in indices]}
                           for indices in row["positions"]]
    decoys, _ = contexts.source_controls(source)
    rng = random.Random(NULL_SEED)
    nulls = {"source": [], "euler": []}
    for i, decoy in enumerate(decoys[:DRAWS], 1):
        nulls["source"].append(menu(decoy, bodies, row_pairs, registered)[0])
        shuffled = {p: sampling.euler_reorder(body, rng) for p, body in bodies.items()}
        nulls["euler"].append(menu(source, shuffled, row_pairs, registered)[0])
        if i % 25 == 0:
            print(f"{i}/{DRAWS} draws per null, {perf_counter() - begun:.1f}s", flush=True)

    observed = qualify(target)
    tails = {k: 1 + sum(qualify(draw) >= observed for draw in draws) for k, draws in nulls.items()}
    output = {"start_utc": start, "end_utc": base.utc(), "seconds": perf_counter() - begun,
              "seeds": {"plants": PLANT_SEED, "source": contexts.SOURCE_SEED, "euler": NULL_SEED},
              "controls": plants, "target": target, "witnesses": witnesses, "nulls": nulls,
              "tail_numerators": tails, "tail_denominator": DRAWS + 1}
    (base.RESULTS / "slips.json").write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"seconds": output["seconds"], "target": target, "tails": tails}))


if __name__ == "__main__":
    main()
