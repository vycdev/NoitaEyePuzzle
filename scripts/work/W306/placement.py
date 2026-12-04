"""Exact placement and reset support for the fixed Kalevala verse pair."""

from collections import Counter, defaultdict
from itertools import product
import json
import random
from time import perf_counter

from scripts.work.W306 import replay, sampling, screen as base

SEED = 20261204307
PLANT_SEED = 30602


def signature(sequence):
    first = {}
    return tuple(first.setdefault(item, i) for i, item in enumerate(sequence))


def isolated_windows(body, tags, audit):
    kernel = signature(tags)
    repeated = [(first, i) for i, first in enumerate(kernel) if i != first]
    exact, functional = [], []
    for pos in range(base.MASK, len(body) - len(tags) + 1):
        window = body[pos:pos + len(tags)]
        same_repeats = all(window[a] == window[b] for a, b in repeated)
        same_kernel = signature(window) == kernel
        if audit:
            assert same_kernel == (replay.first_conflict(tags, window) is None)
            assert same_repeats == all(
                len({glyph for t, glyph in zip(tags, window) if t == tag}) == 1
                for tag in set(tags))
        if same_repeats:
            functional.append(pos)
        if same_kernel:
            exact.append(pos)
    return exact, functional


def index_stems(body):
    heads = defaultdict(list)
    for first in range(base.MASK, len(body) - base.HEAD_LENGTH - base.TAIL_LENGTH + 1):
        heads[body[first + 4:first + 9]].append(first)
    return [(first, second)
            for second in range(base.MASK + base.HEAD_LENGTH, len(body) - base.TAIL_LENGTH + 1)
            for first in heads.get(body[second:second + 5], ())
            if first + base.HEAD_LENGTH <= second]


def menu(source, bodies, audit=False):
    lengths = (base.HEAD_LENGTH, base.TAIL_LENGTH)
    result = {"panels": {}, "totals": {}, "stem_pairs": [], "exact": []}
    totals = {law: Counter() for law in base.LAWS}
    for panel, body in bodies.items():
        hcount = len(body) - base.MASK - lengths[0] + 1
        tcount = len(body) - base.MASK - lengths[1] + 1
        width = max(0, len(body) - base.MASK - sum(lengths) + 1)
        frame_count = width * (width + 1) // 2
        stems = index_stems(body)
        if audit:
            pairs = [(first, second)
                     for first in range(base.MASK, len(body) - lengths[0] + 1)
                     for second in range(first + lengths[0], len(body) - lengths[1] + 1)]
            assert frame_count == len(pairs)
            assert sorted(stems) == [
                (first, second) for first, second in pairs
                if body[first + 4:first + 9] == body[second:second + 5]]
            result["stem_pairs"].extend((panel, first, second) for first, second in stems)
        panel_result = {"head_windows": hcount, "tail_windows": tcount, "pairs": frame_count,
                        "stem_matches": len(stems)}
        for law in base.LAWS:
            tags = base.encode_tags(source, law)
            head, head_fn = isolated_windows(body, tags[:lengths[0]], audit)
            tail_tags = replay.tags_for(("", source[1]), law)
            assert tail_tags == tags[lengths[0]:]
            tail, tail_fn = isolated_windows(body, tail_tags, audit)
            counts = Counter(head_exact=len(head), head_functional=len(head_fn),
                             tail_exact=len(tail), tail_functional=len(tail_fn),
                             reset_exact=0, shared_exact=0, qualified=0)
            for first, second in product(head, tail):
                if first + lengths[0] > second:
                    continue
                counts["reset_exact"] += 1
                frame = base.Frame(panel, first, second)
                glyphs = frame.extract(body)
                fit = base.grade(tags, glyphs)
                if audit or fit["conflict"] is None:
                    assert fit == replay.check(source, law, glyphs)
                if fit["conflict"] is None:
                    counts["shared_exact"] += 1
                    counts["qualified"] += int(fit["qualifies"])
                    if audit:
                        result["exact"].append((law, panel, first, second, fit))
            panel_result[law] = {**counts, "head_exact_offsets": head, "head_functional_offsets": head_fn,
                                 "tail_exact_offsets": tail, "tail_functional_offsets": tail_fn}
            totals[law].update(counts)
        result["panels"][panel] = panel_result
    result["totals"] = totals
    return result


def plants(source):
    rng = random.Random(PLANT_SEED)
    controls = []
    for law, reset, replicate in product(base.LAWS, (False, True), range(2)):
        tags = base.encode_tags(source, law)
        alphabet = tuple(dict.fromkeys(tags))
        first = 27 + replicate * 9
        second = first + base.HEAD_LENGTH + 2 + replicate * 7
        draw = rng.sample(range(83), len(alphabet) * 2)
        chart = dict(zip(alphabet, draw))
        tail_chart = dict(zip(alphabet, draw[len(alphabet):])) if reset else chart
        raw = [rng.randrange(83) for _ in range(130)]
        for i, tag in enumerate(tags[:base.HEAD_LENGTH], first + 1):
            raw[i] = chart[tag]
        for i, tag in enumerate(tags[base.HEAD_LENGTH:], second + 1):
            raw[i] = tail_chart[tag]
        body = tuple(cell.value for cell in replay.physical_cells(replay.paint_carrier(raw))[1:])
        assert first not in (25, 51, 77, 103) and second - first > base.HEAD_LENGTH
        result = menu(source, {"plant": body}, audit=True)
        layout = base.Frame("plant", first, second)
        glyphs = layout.extract(body)
        fit = base.grade(tags, glyphs)
        assert fit == replay.check(source, law, glyphs)
        assert fit["qualifies"] == (not reset)
        panel = result["panels"]["plant"][law]
        assert first in panel["head_exact_offsets"] and second in panel["tail_exact_offsets"]
        assert panel["reset_exact"] >= 1
        assert (("plant", first, second) in result["stem_pairs"]) == (not reset)
        controls.append({"law": law, "reset": reset, "positions": [first, second], "grade": fit})
    return controls


def main():
    start, begun = base.utc(), perf_counter()
    source = base.load_source((base.ROOT / base.SOURCE_PATH).read_bytes())
    controls = plants(source)
    bodies, starts, records = base.load_target((base.ROOT / base.TRIGRAMS).read_bytes())
    atlas = (base.ROOT / base.ATLAS).read_text()
    frames, _ = base.frames_for({p: len(bodies[p]) for p in base.NAMES}, starts, base.atlas_rows(atlas))
    geometry, _ = replay.audit_geometry(
        (base.ROOT / base.MESSAGES).read_bytes(), atlas, base.NAMES, records, starts, frames)
    for panel, cells in geometry.items():
        assert tuple(cell.value for cell in cells) == bodies[panel]
    target = menu(source, bodies, audit=True)
    observed = sum(row["qualified"] for row in target["totals"].values())
    rng = random.Random(SEED)
    nulls = []
    for _ in range(base.DRAWS):
        null_bodies = {p: sampling.euler_reorder(body, rng) for p, body in bodies.items()}
        result = menu(source, null_bodies)
        stem_matches = sum(row["stem_matches"] for row in result["panels"].values())
        nulls.append({"totals": result["totals"], "stem_pairs": stem_matches})
    numerator = 1 + sum(sum(row["qualified"] for row in draw["totals"].values()) >= observed
                        for draw in nulls)
    result = {
        "start_utc": start, "end_utc": base.utc(), "seconds": perf_counter() - begun,
        "seeds": {"nulls": SEED, "plants": PLANT_SEED},
        "controls": controls, "target": target, "nulls": nulls,
        "tail_numerator": numerator, "tail_denominator": base.DRAWS + 1,
    }
    (base.RESULTS / "placements.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"seconds": result["seconds"], "totals": target["totals"],
                      "head_windows": sum(p["head_windows"] for p in target["panels"].values()),
                      "tail_windows": sum(p["tail_windows"] for p in target["panels"].values()),
                      "pairs": sum(p["pairs"] for p in target["panels"].values()),
                      "stem_pairs": len(target["stem_pairs"]), "tail_numerator": numerator}))


if __name__ == "__main__":
    main()
