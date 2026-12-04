"""Known source-neighbor charts and their forecast opportunity ceiling."""

from collections import Counter
from itertools import product
import json
import random
from time import perf_counter

from scripts.work.W306 import contexts, placement, replay, sampling, screen as base

DIRECTIONS = ("before", "after")
BOUNDARIES = ("carry", "stop")
SEED = 20261204313
PLANT_SEED = 30606


def tags(source, direction, boundary, length=1):
    sequences = ("".join(source),) if boundary == "carry" else source
    result = []
    for line in sequences:
        wrapped = "^" * length + line + "$" * length
        for i, current in enumerate(line):
            context = wrapped[i:i + length] if direction == "before" else wrapped[i + length + 1:i + 2 * length + 1]
            result.append((context, current))
    return tuple(result)


def reference_tags(source, direction, boundary, length=1):
    head, tail = source
    combined = head + tail
    result = []
    for i, current in enumerate(combined):
        start, stop = 0, len(combined)
        if boundary == "stop":
            if i < len(head):
                stop = len(head)
            else:
                start = len(head)
        offsets = range(-length, 0) if direction == "before" else range(1, length + 1)
        surrounding = tuple("^" if i + j < start else "$" if i + j >= stop else combined[i + j]
                            for j in offsets)
        result.append(("".join(surrounding), current))
    return tuple(result)


def opportunity(tokens):
    head, tail = tokens[:base.HEAD_LENGTH], tokens[base.HEAD_LENGTH:]
    trained = set(head)
    occurrences = [i for i, token in enumerate(tail) if token in trained]
    return {"positions": occurrences, "bindings": len({tail[i] for i in occurrences}),
            "outside": len({tail[i] for i in occurrences if i >= 5})}


def windows(body, line_tags, audit=False):
    signature = placement.signature(line_tags)
    repeat_tests = [(j, i) for i, j in enumerate(signature) if i != j]
    exact, functional = {}, 0
    for start in range(base.MASK, len(body) - len(line_tags) + 1):
        window = body[start:start + len(line_tags)]
        consistent = all(window[j] == window[i] for j, i in repeat_tests)
        if audit:
            assert consistent == all(len({window[i] for i, token in enumerate(line_tags) if token == tag}) == 1
                                     for tag in set(line_tags))
        if not consistent:
            continue
        functional += 1
        context_glyphs = tuple((context, glyph) for (context, _), glyph in zip(line_tags, window))
        compatible = placement.signature(context_glyphs) == signature
        if audit:
            assert compatible == (replay.first_conflict(line_tags, context_glyphs) is None)
        if compatible:
            exact[start] = context_glyphs
    return exact, functional


def menu(source, bodies, original, audit=False):
    output, witnesses = {}, []
    for direction, boundary in product(DIRECTIONS, BOUNDARIES):
        encoding = tags(source, direction, boundary)
        if audit:
            assert encoding == reference_tags(source, direction, boundary)
        head, tail = encoding[:base.HEAD_LENGTH], encoding[base.HEAD_LENGTH:]
        counts = Counter(head=0, head_functional=0, tail=0, exact=0, qualified=0,
                         original_exact=0, original_qualified=0)
        for panel, body in bodies.items():
            first, possible = windows(body, head, audit)
            second, _ = windows(body, tail, audit)
            counts["head"] += len(first)
            counts["head_functional"] += possible
            counts["tail"] += len(second)
            for a, b in product(first, second):
                if a + base.HEAD_LENGTH > b:
                    continue
                observations = first[a] + second[b]
                fit = base.grade(encoding, observations)
                if audit or fit["conflict"] is None:
                    assert fit == contexts.check_context(encoding, observations)
                if fit["conflict"] is None:
                    official = base.Frame(panel, a, b) in original
                    counts["exact"] += 1
                    counts["qualified"] += int(fit["qualifies"])
                    counts["original_exact"] += int(official)
                    counts["original_qualified"] += int(official and fit["qualifies"])
                    if audit:
                        witnesses.append({"setting": [direction, boundary], "frame": [panel, a, b],
                                          "in_original": official, "fit": fit})
        output[f"{direction}_{boundary}"] = counts
    return output, witnesses


def controls(source):
    rng = random.Random(PLANT_SEED)
    controls = []
    for direction, boundary in product(DIRECTIONS, BOUNDARIES):
        encoding = tags(source, direction, boundary)
        assert encoding == reference_tags(source, direction, boundary)
        alphabet = tuple(dict.fromkeys(encoding))
        for replicate in range(4):
            h, t = [(25, 51), (51, 77), (36, 55), (57, 76)][replicate]
            frame = base.Frame("plant", h, t)
            glyphs = rng.sample(range(83), len(alphabet) + 1)
            chart, extra = dict(zip(alphabet, glyphs)), glyphs[-1]
            raw = [rng.randrange(83) for _ in range(130)]
            for pos, tag in zip(frame.positions(), encoding):
                raw[pos + 1] = chart[tag]
            physical = replay.physical_cells(replay.paint_carrier(raw))[1:]
            observed = frame.extract(tuple(cell.value for cell in physical))
            observed = tuple((tag[0], glyph) for tag, glyph in zip(encoding, observed))
            fit = base.grade(encoding, observed)
            assert fit == contexts.check_context(encoding, observed) and fit["qualifies"]
            offset = next(i for i in fit["hits"] if i >= 5)
            raw[t + offset + 1] = extra
            physical_bad = replay.physical_cells(replay.paint_carrier(raw))[1:]
            altered = frame.extract(tuple(cell.value for cell in physical_bad))
            altered = tuple((tag[0], glyph) for tag, glyph in zip(encoding, altered))
            rejected = base.grade(encoding, altered)
            assert rejected == contexts.check_context(encoding, altered)
            assert rejected["conflict"][1:] == (base.HEAD_LENGTH + offset, "binding")
            controls.append({"setting": [direction, boundary], "positions": [h, t], "grade": fit,
                             "mutation_tail_offset": offset, "rejected": rejected})
    return controls


def opportunity_audit(source):
    possible = {}
    for direction, boundary in product(DIRECTIONS, BOUNDARIES):
        shorter_positions = set(range(base.TAIL_LENGTH))
        trace = []
        for length in range(sum(map(len, source)) + 1):
            encoding = tags(source, direction, boundary, length)
            assert encoding == reference_tags(source, direction, boundary, length)
            current = opportunity(encoding)
            positions = set(current["positions"])
            assert positions <= shorter_positions
            shorter_positions = positions
            if length == 1:
                assert len(positions) >= 8 and current["bindings"] >= 4 and current["outside"] >= 3
            if length >= 2:
                assert len(positions) < 8
            trace.append(current)
        possible[f"{direction}_{boundary}"] = trace
    return possible


def main():
    start, begun = base.utc(), perf_counter()
    source = base.load_source((base.ROOT / base.SOURCE_PATH).read_bytes())
    plants = controls(source)
    opportunities = opportunity_audit(source)
    bodies, starts, records = base.load_target((base.ROOT / base.TRIGRAMS).read_bytes())
    atlas = (base.ROOT / base.ATLAS).read_text()
    original, _ = base.frames_for({p: len(bodies[p]) for p in base.NAMES}, starts, base.atlas_rows(atlas))
    geometry, _ = replay.audit_geometry(
        (base.ROOT / base.MESSAGES).read_bytes(), atlas, base.NAMES, records, starts, original)
    widths = [len(body) - base.MASK - base.HEAD_LENGTH - base.TAIL_LENGTH + 1
              for body in bodies.values()]
    assert sum(width * (width + 1) // 2 for width in widths) == 13047
    target, witnesses = menu(source, bodies, original, audit=True)
    for row in witnesses:
        panel, h, t = row["frame"]
        cells = geometry[panel]
        row["physical_glyphs"] = [cells[i].value for i in base.Frame(panel, h, t).positions()]
    decoys, _ = contexts.source_controls(source)
    rng = random.Random(SEED)
    nulls = {"source": [], "euler": []}
    for decoy in decoys:
        nulls["source"].append(menu(decoy, bodies, original)[0])
        shuffled = {p: sampling.euler_reorder(body, rng) for p, body in bodies.items()}
        nulls["euler"].append(menu(source, shuffled, original)[0])
    statistic = contexts.grade_total(target)
    tails = {k: 1 + sum(contexts.grade_total(draw) >= statistic for draw in draws)
             for k, draws in nulls.items()}
    result = {
        "start_utc": start, "end_utc": base.utc(), "seconds": perf_counter() - begun,
        "seeds": {"plants": PLANT_SEED, "source": contexts.SOURCE_SEED, "euler": SEED},
        "controls": plants, "target": target, "opportunity": opportunities, "witnesses": witnesses,
        "nulls": nulls, "tail_numerators": tails, "tail_denominator": base.DRAWS + 1,
    }
    (base.RESULTS / "neighbors.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"seconds": result["seconds"], "target": target, "tails": tails}))


if __name__ == "__main__":
    main()
