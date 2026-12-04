"""Interleave the two W306 lines on separate physical orientation rails."""

from bisect import bisect_left
from collections import Counter
import json
from itertools import product
import random
from time import perf_counter

from scripts.work.W306 import contexts, replay, sampling, screen as base

PLANT_SEED = 30609
SEED = 20261204316
CAP = 5000
ROUTES = ("up", "down")


def frames(orientations, anchors, audit=False):
    lengths = (base.HEAD_LENGTH, base.TAIL_LENGTH)
    result = {}
    for panel, states in orientations.items():
        rails = {route: tuple(i for i, state in enumerate(states) if state == route) for route in ROUTES}
        if audit:
            assert all(a != b for a, b in zip(states, states[1:]))
        for side in ROUTES:
            opposite = "down" if side == "up" else "up"
            for anchor in range(base.MASK, len(states)):
                a, b = [bisect_left(rails[route], anchor) for route in (side, opposite)]
                head = rails[side][a:a + lengths[0]]
                tail = rails[opposite][b:b + lengths[1]]
                if audit:
                    actual = [tuple(i for i in range(anchor, len(states)) if states[i] == route)[:length]
                              for route, length in zip((side, opposite), lengths)]
                    assert [head, tail] == actual
                if len(head) == lengths[0] and len(tail) == lengths[1]:
                    result.setdefault((panel, side, head, tail), []).append(anchor)
    return {key: {"anchors": indices, "registered": any(i in anchors[key[0]] for i in indices)}
            for key, indices in result.items()}


def menu(source, bodies, shapes, audit=False):
    counts, witnesses, double_witnesses = {}, [], {}
    for law in base.LAWS:
        tags = base.encode_tags(source, law)
        tag_sets = (tags[:base.HEAD_LENGTH], tags[base.HEAD_LENGTH:])
        if audit:
            assert tags == replay.tags_for(source, law)
        for side in ROUTES:
            counts[f"{law}_{side}"] = Counter(frames=0, head=0, exact=0, qualified=0,
                                             registered=0, registered_exact=0, forced_double=0)
        for (panel, side, head, tail), origin in shapes.items():
            key = f"{law}_{side}"
            count = counts[key]
            count["frames"] += 1
            count["registered"] += int(origin["registered"])
            body = bodies[panel]
            glyphs = tuple(body[i] for i in head + tail)
            grade = base.grade(tags, glyphs)
            if audit:
                assert grade == replay.check(source, law, glyphs)
                physical = dict(zip(head, tag_sets[0])) | dict(zip(tail, tag_sets[1]))
                doubled = [(i, i + 1) for i in sorted(physical) if physical[i] == physical.get(i + 1)]
                if doubled:
                    count["forced_double"] += 1
                    assert grade["conflict"] is not None
                    assert all(body[a] != body[b] for a, b in doubled)
                    double_witnesses.setdefault(key, {
                        "panel": panel, "anchor": origin["anchors"][0],
                        "positions": doubled[0], "tag": physical[doubled[0][0]],
                        "observed": [body[i] for i in doubled[0]],
                    })
            count["head"] += int(grade["head_exact"])
            if grade["conflict"] is None:
                count["exact"] += 1
                count["qualified"] += int(grade["qualifies"])
                count["registered_exact"] += int(origin["registered"])
                if audit:
                    witnesses.append({"panel": panel, "side": side, "law": law, "head": head, "tail": tail,
                                      "grade": grade})
    return counts, witnesses, double_witnesses


def plants(source):
    rng = random.Random(PLANT_SEED)
    values = [0] * 130
    cells = replay.physical_cells(replay.paint_carrier(values))[1:]
    orientation = {"plant": tuple(cell.orientation for cell in cells)}
    shapes = frames(orientation, {"plant": {25, 30, 51, 56}}, audit=True)
    controls = []
    for side, law, anchor in product(ROUTES, base.LAWS, (25, 30, 51, 56)):
        frame = next(shape for shape, origin in shapes.items() if shape[1] == side and anchor in origin["anchors"])
        _, _, head, tail = frame
        tags = base.encode_tags(source, law)
        alphabet = tuple(dict.fromkeys(tags))
        labels = rng.sample(range(83), len(alphabet) + 1)
        chart, spare = dict(zip(alphabet, labels)), labels[-1]
        values = [rng.randrange(83) for _ in range(130)]
        for position, tag in zip(head + tail, tags):
            values[position + 1] = chart[tag]
        physical = replay.physical_cells(replay.paint_carrier(values))[1:]
        actual = tuple(physical[i].value for i in head + tail)
        positive = base.grade(tags, actual)
        assert positive["qualifies"] and positive == replay.check(source, law, actual)
        interleaved = sorted(zip(head + tail, tags))
        forced = [(p, q) for (p, one), (q, two) in zip(interleaved, interleaved[1:]) if q == p + 1 and one == two]
        assert forced and all(physical[p].value == physical[q].value for p, q in forced)
        values[tail[5] + 1] = spare
        altered = replay.physical_cells(replay.paint_carrier(values))[1:]
        wrong = tuple(altered[i].value for i in head + tail)
        rejected = base.grade(tags, wrong)
        assert rejected == replay.check(source, law, wrong)
        assert rejected["conflict"][1:] == (base.HEAD_LENGTH + 5, "binding")
        controls.append({"side": side, "law": law, "anchor": anchor, "positive": positive,
                         "forced": forced, "negative": rejected})
    return controls


def euler_on_rails(body, orientation, rng):
    by_side = {side: tuple(i for i in range(base.MASK, len(body)) if orientation[i] == side) for side in ROUTES}
    rails = {side: tuple(body[i] for i in indices) for side, indices in by_side.items()}
    for attempt in range(1, CAP + 1):
        changed = list(body)
        for side, indices in by_side.items():
            trail = sampling.euler_reorder(rails[side], rng, protected=0, require_no_doubles=False)
            for i, value in zip(indices, trail):
                changed[i] = value
        if all(a != b for a, b in zip(changed, changed[1:])):
            assert tuple(changed[:base.MASK]) == body[:base.MASK]
            for side, positions in by_side.items():
                values = tuple(changed[i] for i in positions)
                before = rails[side]
                assert Counter(values) == Counter(before)
                assert (values[0], values[-1]) == (before[0], before[-1])
                assert Counter(zip(values, values[1:])) == Counter(zip(before, before[1:]))
            return tuple(changed), attempt
    raise RuntimeError("The fixed per-panel Euler proposal cap was reached")


def main():
    start, begun = base.utc(), perf_counter()
    source = base.load_source((base.ROOT / base.SOURCE_PATH).read_bytes())
    controls = plants(source)
    bodies, starts, records = base.load_target((base.ROOT / base.TRIGRAMS).read_bytes())
    atlas = (base.ROOT / base.ATLAS).read_text()
    legs = base.atlas_rows(atlas)
    originals, _ = base.frames_for({p: len(bodies[p]) for p in base.NAMES}, starts, legs)
    geometry, _ = replay.audit_geometry(
        (base.ROOT / base.MESSAGES).read_bytes(), atlas, base.NAMES, records, starts, originals)
    orientations = {p: tuple(row["type"] for row in rows[1:]) for p, rows in records.items()}
    for p, states in orientations.items():
        assert states == tuple(cell.orientation for cell in geometry[p])
    anchors = {p: set(seams) for p, seams in starts.items()}
    for _, endpoints in legs:
        for panel, start_at, _ in endpoints:
            anchors[panel].add(start_at)

    shapes = frames(orientations, anchors, audit=True)
    target, witnesses, doubles = menu(source, bodies, shapes, audit=True)
    for row in witnesses:
        cells = geometry[row["panel"]]
        positions = row["head"] + row["tail"]
        row["physical_glyphs"] = [cells[i].value for i in positions]
        row["physical_pupils"] = [cells[i].coordinates for i in positions]
    for example in doubles.values():
        cells = geometry[example["panel"]]
        example["pupils"] = [cells[i].coordinates for i in example["positions"]]
    decoys, _ = contexts.source_controls(source)
    rng = random.Random(SEED)
    nulls = {"source": [], "euler": []}
    proposals = []
    for decoy in decoys:
        nulls["source"].append(menu(decoy, bodies, shapes)[0])
        draw = {p: euler_on_rails(body, orientations[p], rng) for p, body in bodies.items()}
        proposals.append([attempts for _, attempts in draw.values()])
        nulls["euler"].append(menu(source, {p: body for p, (body, _) in draw.items()}, shapes)[0])

    score = contexts.grade_total(target)
    tails = {k: 1 + sum(contexts.grade_total(draw) >= score for draw in draws) for k, draws in nulls.items()}
    result = {
        "start_utc": start, "end_utc": base.utc(), "seconds": perf_counter() - begun,
        "seeds": {"plants": PLANT_SEED, "source": contexts.SOURCE_SEED, "euler": SEED},
        "controls": controls, "target": target, "witnesses": witnesses, "double_witnesses": doubles,
        "nulls": nulls, "euler_proposals": proposals, "euler_proposal_cap": CAP,
        "tail_numerators": tails, "tail_denominator": base.DRAWS + 1,
    }
    (base.RESULTS / "rails.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"seconds": result["seconds"], "target": target,
                      "max_euler_proposals": max(max(draw) for draw in proposals), "tails": tails}))


if __name__ == "__main__":
    main()
