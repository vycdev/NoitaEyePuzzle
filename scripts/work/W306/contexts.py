"""Finite two-chart relaxations of the W306 source pair."""

from collections import Counter
from itertools import product
import json
import random
from time import perf_counter

from scripts.work.W306 import placement, replay, sampling, screen as base

SPLITS = ("orientation", "word_initial")
WORD_INITIALS = ((0, 4, 10), (0, 11))
SOURCE_SEED = 20261204308
EULER_SEED = 20261204309
PLANT_SEED = 30603
LENGTHS = (base.HEAD_LENGTH, base.TAIL_LENGTH)


def context_path(split, line, start, orientations):
    length = LENGTHS[line]
    if split == "orientation":
        return orientations[start:start + length]
    return tuple(int(i in WORD_INITIALS[line]) for i in range(length))


def forms(source, law, split, line, start, orientations):
    context = context_path(split, line, start, orientations)
    tags = base.encode_tags(source, law)
    cut = LENGTHS[0]
    line_tags = tags[:cut] if line == 0 else tags[cut:]
    return tuple(zip(context, line_tags)), context


def check_context(tags, glyphs):
    forward_conflicts, reverse_conflicts = [], []
    for i, (tag, glyph) in enumerate(zip(tags, glyphs)):
        first_tag = tags.index(tag)
        first_glyph = glyphs.index(glyph)
        if glyphs[first_tag] != glyph:
            forward_conflicts.append((first_tag, i, "binding"))
        if tags[first_glyph] != tag:
            reverse_conflicts.append((first_glyph, i, "glyph"))
    failures = forward_conflicts + reverse_conflicts
    conflict = min(failures, key=lambda x: (x[1], x[2])) if failures else None
    cut = LENGTHS[0]
    if conflict and conflict[1] < cut:
        return {"head_exact": False, "conflict": conflict, "qualifies": False}
    trained = dict(reversed(list(zip(tags[:cut], glyphs[:cut]))))
    forecasts = {i: trained[tag] for i, tag in enumerate(tags[cut:]) if tag in trained}
    hits = [i for i, glyph in forecasts.items() if glyph == glyphs[cut + i]]
    distinct = len({tags[cut + i] for i in hits})
    outside = len({tags[cut + i] for i in hits if i >= 5})
    if conflict is None:
        chart = dict(zip(tags, glyphs))
        inverse = dict(zip(glyphs, tags))
        assert tuple(chart[tag] for tag in tags) == glyphs
        assert tuple(inverse[glyph] for glyph in glyphs) == tags
    return {"head_exact": True, "conflict": conflict, "forecasts": forecasts, "hits": hits,
            "distinct_hits": distinct, "outside_distinct_hits": outside,
            "qualifies": conflict is None and len(hits) >= 8 and distinct >= 4 and outside >= 3}


def compatible_windows(body, orientations, source, law, split, line, audit):
    kernels = {}
    exact = {}
    offset = 0 if line == 0 else LENGTHS[0]
    length = LENGTHS[line]
    raw = base.encode_tags(source, law)[offset:offset + length]
    for start in range(base.MASK, len(body) - length + 1):
        context = context_path(split, line, start, orientations)
        if context not in kernels:
            tags = tuple(zip(context, raw))
            kernels[context] = tags, placement.signature(tags)
        tags, kernel = kernels[context]
        glyphs = tuple(zip(context, body[start:start + length]))
        fits = placement.signature(glyphs) == kernel
        if audit:
            assert fits == (replay.first_conflict(tags, glyphs) is None)
        if fits:
            exact[start] = tags, glyphs
    return exact


def could_qualify(head_tags, tail_tags):
    head = set(head_tags)
    returning = [tag for tag in tail_tags if tag in head]
    outside = {tag for tag in tail_tags[5:] if tag in head}
    return len(returning) >= 8 and len(set(returning)) >= 4 and len(outside) >= 3


def scope(source, orientations, originals, split, law):
    counts = Counter(all=0, original=0)
    for panel, states in orientations.items():
        starts = [{i: forms(source, law, split, line, i, states)[0]
                   for i in range(base.MASK, len(states) - LENGTHS[line] + 1)} for line in (0, 1)]
        known = {}
        for first, head in starts[0].items():
            for second in range(first + LENGTHS[0], len(states) - LENGTHS[1] + 1):
                tail = starts[1][second]
                key = head, tail
                if key not in known:
                    known[key] = could_qualify(*key)
                if known[key]:
                    counts["all"] += 1
                    counts["original"] += int(base.Frame(panel, first, second) in originals)
    return counts


def menu(source, bodies, orientations, originals, audit=False):
    totals, exact_pairs = {}, []
    for split, law in product(SPLITS, base.LAWS):
        counts = Counter(head=0, tail=0, exact=0, qualified=0, original_exact=0, original_qualified=0)
        if audit:
            opportunities = scope(source, orientations, originals, split, law)
            counts["potential"] = opportunities["all"]
            counts["original_potential"] = opportunities["original"]
        for panel, body in bodies.items():
            settings = (body, orientations[panel], source, law, split)
            heads = compatible_windows(*settings, 0, audit)
            tails = compatible_windows(*settings, 1, audit)
            counts["head"] += len(heads)
            counts["tail"] += len(tails)
            for first, second in product(heads, tails):
                if first + LENGTHS[0] > second:
                    continue
                head_tags, head_glyphs = heads[first]
                tail_tags, tail_glyphs = tails[second]
                tags, glyphs = head_tags + tail_tags, head_glyphs + tail_glyphs
                fit = base.grade(tags, glyphs)
                if audit or fit["conflict"] is None:
                    assert fit == check_context(tags, glyphs)
                if fit["conflict"] is not None:
                    continue
                original = base.Frame(panel, first, second) in originals
                counts["exact"] += 1
                counts["qualified"] += int(fit["qualifies"])
                counts["original_exact"] += int(original)
                counts["original_qualified"] += int(original and fit["qualifies"])
                if audit:
                    exact_pairs.append({"panel": panel, "head": first, "tail": second,
                                        "split": split, "law": law, "grade": fit})
        totals[f"{split}_{law}"] = counts
    return totals, exact_pairs


def controls(source):
    rng = random.Random(PLANT_SEED)
    controls = []
    reused = Counter()
    physical = replay.physical_cells(replay.paint_carrier([0] * 130))[1:]
    orientations = tuple(cell.orientation == "up" for cell in physical)
    for split, law, replicate in product(SPLITS, base.LAWS, range(4)):
        first = (25, 51, 36, 57)[replicate]
        second = first + (26 if replicate < 2 else LENGTHS[0])
        frame = base.Frame("plant", first, second)
        tags0, ctx0 = forms(source, law, split, 0, first, orientations)
        tags1, ctx1 = forms(source, law, split, 1, second, orientations)
        tags, context = tags0 + tags1, ctx0 + ctx1
        alphabet = tuple(dict.fromkeys(tags))
        labels = rng.sample(range(83), len(alphabet) + 1)
        chart, spare = dict(zip(alphabet, labels)), labels[-1]
        adjacent = {frozenset(pair) for pair in zip(tags, tags[1:])}
        first_share, second_share = next(
            (a, b) for a, b in product(alphabet, repeat=2)
            if a[0] != b[0] and a[1][0] != b[1][0] and frozenset((a, b)) not in adjacent)
        chart[second_share] = chart[first_share]
        raw = [rng.randrange(83) for _ in range(130)]
        for position, tag in zip(frame.positions(), tags):
            raw[position + 1] = chart[tag]
        observed = replay.physical_cells(replay.paint_carrier(raw))[1:]
        glyphs = tuple(zip(context, frame.extract(tuple(cell.value for cell in observed))))
        for tag, (_, value) in zip(tags, glyphs):
            assert chart[tag] == value
        exact = base.grade(tags, glyphs)
        assert exact["conflict"] is None and exact == check_context(tags, glyphs)
        assert exact["qualifies"] == could_qualify(tags0, tags1)
        mutation = next(i for i in exact["hits"] if i >= 5)
        broken = list(glyphs)
        broken[LENGTHS[0] + mutation] = (context[LENGTHS[0] + mutation], spare)
        negative = base.grade(tags, tuple(broken))
        assert negative == check_context(tags, tuple(broken))
        assert negative["conflict"][1:] == (LENGTHS[0] + mutation, "binding")
        reused[split, law] += int(exact["qualifies"])
        controls.append({"split": split, "law": law, "frame": [first, second],
                         "reused_glyph": chart[first_share], "duplicate_tags": [first_share, second_share],
                         "changed_tail_offset": mutation, "exact": exact, "negative": negative})
    assert all(value > 0 for value in reused.values()) and len(reused) == 4
    return controls


def repeat_path(source):
    text = "".join(source)
    return tuple(i for i, (a, b) in enumerate(zip(text, text[1:]), 1) if a == b)


def source_controls(source):
    rng = random.Random(SOURCE_SEED)
    expected = repeat_path(source)
    accepted, attempted = [], 0
    while len(accepted) < base.DRAWS:
        attempted += 1
        decoy = base.shuffle_source(source, rng)
        if repeat_path(decoy) == expected:
            for i, (real, shuffled) in enumerate(zip(source, decoy)):
                anchor = base.STEMS[i]
                assert shuffled[anchor:anchor + 5] == base.STEM and Counter(real) == Counter(shuffled)
            accepted.append(decoy)
    return accepted, attempted


def grade_total(counts):
    return sum(row["qualified"] for row in counts.values())


def main():
    start, begun = base.utc(), perf_counter()
    source = base.load_source((base.ROOT / base.SOURCE_PATH).read_bytes())
    plants = controls(source)
    decoys, attempted = source_controls(source)
    bodies, starts, records = base.load_target((base.ROOT / base.TRIGRAMS).read_bytes())
    atlas = (base.ROOT / base.ATLAS).read_text()
    frames, _ = base.frames_for({p: len(bodies[p]) for p in base.NAMES}, starts, base.atlas_rows(atlas))
    geometry, _ = replay.audit_geometry(
        (base.ROOT / base.MESSAGES).read_bytes(), atlas, base.NAMES, records, starts, frames)
    orientations = {p: tuple(int(cell.orientation == "up") for cell in cells)
                    for p, cells in geometry.items()}
    for panel, states in orientations.items():
        assert states == tuple(int(row["type"] == "up") for row in records[panel][1:])
    observed, exact = menu(source, bodies, orientations, frames, audit=True)
    source_nulls = [{"source": pair, "counts": menu(pair, bodies, orientations, frames)[0]}
                    for pair in decoys]
    rng = random.Random(EULER_SEED)
    euler_nulls = [menu(source, {p: sampling.euler_reorder(body, rng) for p, body in bodies.items()},
                        orientations, frames)[0] for _ in range(base.DRAWS)]
    score = grade_total(observed)
    tails = {null: 1 + sum(grade_total(draw) >= score for draw in counts)
             for null, counts in (("source", [row["counts"] for row in source_nulls]), ("euler", euler_nulls))}
    result = {
        "start_utc": start, "end_utc": base.utc(), "seconds": perf_counter() - begun,
        "seeds": {"plants": PLANT_SEED, "source": SOURCE_SEED, "euler": EULER_SEED},
        "controls": plants, "source_proposals": attempted, "target": observed,
        "exact": exact, "source_nulls": source_nulls, "euler_nulls": euler_nulls,
        "tail_numerators": tails, "tail_denominator": base.DRAWS + 1,
    }
    (base.RESULTS / "contexts.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"seconds": result["seconds"], "source_proposals": attempted,
                      "target": observed, "tails": tails}))


if __name__ == "__main__":
    main()
