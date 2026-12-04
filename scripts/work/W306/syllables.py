"""Whole syllables and onset/rime charts for the fixed W306 lines."""

from collections import Counter
import json
import random
from time import perf_counter

from scripts.work.W306 import placement, replay, sampling, screen as base

VERSE = (
    ("PE", "SI", "SIL", "MÄT", "SIR", "KE", "ÄK", "SI"),
    ("SIL", "MÄ", "KUL", "MAT", "KUK", "KE", "AK", "SI"),
)
VOWELS = "AEIOUYÄÖ"
ARMS = ("whole", "split")
PLANT_SEED = 30605
SOURCE_SEED = 20261204311
EULER_SEED = 20261204312


def tags(line, arm):
    if arm == "whole":
        return tuple((0, syllable) for syllable in line)
    units = []
    for syllable in line:
        start = next(i for i, char in enumerate(syllable) if char in VOWELS)
        onset, rime = syllable[:start], syllable[start:]
        assert all(char not in VOWELS for char in onset)
        units.extend(((0, onset), (1, rime)))
    assert tuple(units[i][1] + units[i + 1][1] for i in range(0, len(units), 2)) == line
    return tuple(units)


def observed_units(states, glyphs):
    return tuple((state, number) for (state, _), number in zip(states, glyphs))


def forecast_detail(head, tail, head_glyphs, tail_glyphs, stem_cells):
    training = {tag: glyph for tag, glyph in reversed(tuple(zip(head, head_glyphs)))}
    forecasts = {i: training[tag] for i, tag in enumerate(tail) if tag in training}
    hits = [i for i, predicted in forecasts.items() if predicted == tail_glyphs[i]]
    distinct = len({tail[i] for i in hits})
    outside = len({tail[i] for i in hits if i >= stem_cells})
    return {"forecasts": forecasts, "hits": hits, "distinct": distinct, "outside": outside}


def isolated(body, units, audit):
    firsts = placement.signature(units)
    exact = {}
    for start in range(base.MASK, len(body) - len(units) + 1):
        window = observed_units(units, body[start:start + len(units)])
        fits = placement.signature(window) == firsts
        if audit:
            assert fits == (replay.first_conflict(units, window) is None)
        if fits:
            exact[start] = window
    return exact


def original_offsets(lengths, starts, legs, width):
    origins = set()
    for panel, seams in starts.items():
        for h, t in zip(seams, seams[1:]):
            if h >= base.MASK and h + width <= t and t + width <= lengths[panel]:
                origins.add((panel, h, t))
    for _, endpoints in legs:
        origins.update((panel, h, h + width) for panel, h, _ in endpoints
                       if h >= base.MASK and h + 2 * width <= lengths[panel])
    return origins


def score(source, bodies, original, audit=False):
    totals, witnesses = {}, []
    for arm in ARMS:
        head, tail = (tags(line, arm) for line in source)
        stem_cells = 2 if arm == "whole" else 4
        width = len(head)
        assert len(tail) == width
        pattern = placement.signature(head + tail)
        counts = Counter(frames=0, head=0, tail=0, pairs=0, qualified=0,
                         original_frames=len(original[arm]), original_pairs=0, original_qualified=0)
        for panel, body in bodies.items():
            n = max(0, len(body) - base.MASK - 2 * width + 1)
            counts["frames"] += n * (n + 1) // 2
            heads, tails = isolated(body, head, audit), isolated(body, tail, audit)
            counts["head"] += len(heads)
            counts["tail"] += len(tails)
            if audit:
                assert n * (n + 1) // 2 == sum(
                    1 for a in range(base.MASK, len(body) - width + 1)
                    for b in range(a + width, len(body) - width + 1))
            for a, first in heads.items():
                for b, second in tails.items():
                    if a + width > b:
                        continue
                    full = first + second
                    exact = placement.signature(full) == pattern
                    if audit or exact:
                        assert exact == (replay.first_conflict(head + tail, full) is None)
                    if not exact:
                        continue
                    detail = forecast_detail(head, tail, first, second, stem_cells)
                    qualifies = len(detail["hits"]) >= 8 and detail["distinct"] >= 4 and detail["outside"] >= 3
                    in_original = (panel, a, b) in original[arm]
                    inverse = dict(zip(full, head + tail))
                    assert tuple(inverse[glyph] for glyph in full) == head + tail
                    chart = dict(zip(head + tail, full))
                    assert tuple(chart[unit] for unit in head + tail) == full
                    counts["pairs"] += 1
                    counts["qualified"] += int(qualifies)
                    counts["original_pairs"] += int(in_original)
                    counts["original_qualified"] += int(in_original and qualifies)
                    if audit:
                        witnesses.append({"arm": arm, "frame": [panel, a, b],
                                          "in_original": in_original, "qualified": qualifies,
                                          "forecasts": detail})
        totals[arm] = counts
    return totals, witnesses


def controls():
    rng = random.Random(PLANT_SEED)
    controls = []
    for arm in ARMS:
        head, tail = (tags(line, arm) for line in VERSE)
        width = len(head)
        stem_cells = 2 if arm == "whole" else 4
        alphabet = tuple(dict.fromkeys(head + tail))
        for replicate in range(8):
            row_arm = replicate < 4
            a = 25 + 26 * (replicate % 3) if row_arm else 34 + 5 * replicate
            b = a + (26 if row_arm else width)
            identities = rng.sample(range(83), len(alphabet) + 1)
            chart, unused = dict(zip(alphabet, identities)), identities[-1]
            raw = [rng.randrange(83) for _ in range(130)]
            raw[a + 1:a + width + 1] = [chart[unit] for unit in head]
            raw[b + 1:b + width + 1] = [chart[unit] for unit in tail]
            physical = replay.physical_cells(replay.paint_carrier(raw))
            body = tuple(cell.value for cell in physical[1:])
            first = observed_units(head, body[a:a + width])
            second = observed_units(tail, body[b:b + width])
            assert replay.first_conflict(head + tail, first + second) is None
            forecasts = forecast_detail(head, tail, first, second, stem_cells)
            assert len(forecasts["hits"]) == (3 if arm == "whole" else 11)
            assert forecasts["outside"] == (2 if arm == "whole" else 6)
            mutation = next(i for i in forecasts["hits"] if i >= stem_cells)
            raw[b + mutation + 1] = unused
            bad = replay.physical_cells(replay.paint_carrier(raw))
            broken = observed_units(tail, tuple(cell.value for cell in bad[b + 1:b + width + 1]))
            assert replay.first_conflict(head + tail, first + broken)[1:] == (width + mutation, "binding")
            rows = {"plant": [25, 51, 77, 103]}
            legs = [] if row_arm else [("P00", (("plant", a, 129),))]
            original = {key: original_offsets({"plant": len(body)}, rows, legs, len(tags(VERSE[0], key)))
                        for key in ARMS}
            observed, witnesses = score(VERSE, {"plant": body}, original, audit=True)
            assert any(row["arm"] == arm and row["frame"] == ["plant", a, b] and row["in_original"]
                       for row in witnesses)
            body_bad = tuple(cell.value for cell in bad[1:])
            _, bad_witnesses = score(VERSE, {"plant": body_bad}, original, audit=True)
            assert not any(row["arm"] == arm and row["frame"] == ["plant", a, b] for row in bad_witnesses)
            controls.append({"arm": arm, "framing": "row" if row_arm else "packed", "frame": [a, b],
                             "forecasts": forecasts, "mutation": mutation, "counts": observed[arm]})
    return controls


def adjacent(source):
    joined = source[0] + source[1]
    return tuple(i for i in range(1, len(joined)) if joined[i - 1] == joined[i])


def permute(rng):
    expected = adjacent(VERSE)
    while True:
        shuffled = []
        for line, anchor in zip(VERSE, (2, 0)):
            donors = list(line[:anchor] + line[anchor + 2:])
            rng.shuffle(donors)
            result = tuple(donors[:anchor]) + line[anchor:anchor + 2] + tuple(donors[anchor:])
            assert Counter(result) == Counter(line)
            assert result[anchor:anchor + 2] == line[anchor:anchor + 2]
            shuffled.append(result)
        if adjacent(shuffled) == expected:
            return tuple(shuffled)


def main():
    start, begun = base.utc(), perf_counter()
    source = base.load_source((base.ROOT / base.SOURCE_PATH).read_bytes())
    assert tuple("".join(line) for line in VERSE) == source
    plants = controls()
    bodies, starts, records = base.load_target((base.ROOT / base.TRIGRAMS).read_bytes())
    atlas = (base.ROOT / base.ATLAS).read_text()
    lengths = {p: len(bodies[p]) for p in base.NAMES}
    legs = base.atlas_rows(atlas)
    ordinary, _ = base.frames_for(lengths, starts, legs)
    geometry, _ = replay.audit_geometry(
        (base.ROOT / base.MESSAGES).read_bytes(), atlas, base.NAMES, records, starts, ordinary)
    original = {arm: original_offsets(lengths, starts, legs, len(tags(VERSE[0], arm))) for arm in ARMS}
    target, witnesses = score(VERSE, bodies, original, audit=True)
    for result in witnesses:
        panel, a, b = result["frame"]
        cells = geometry[panel]
        width = len(tags(VERSE[0], result["arm"]))
        result["glyphs"] = [[cell.value for cell in cells[pos:pos + width]] for pos in (a, b)]
        result["pupils"] = [[cell.coordinates for cell in cells[pos:pos + width]] for pos in (a, b)]

    nulls = {"source": [], "euler": []}
    source_rng, euler_rng = random.Random(SOURCE_SEED), random.Random(EULER_SEED)
    for _ in range(base.DRAWS):
        decoy = permute(source_rng)
        counts, _ = score(decoy, bodies, original)
        nulls["source"].append({"source": decoy, "counts": counts})
        control = {p: sampling.euler_reorder(body, euler_rng) for p, body in bodies.items()}
        counts, _ = score(VERSE, control, original)
        nulls["euler"].append({"counts": counts})

    observed = sum(row["qualified"] for row in target.values())
    tails = {name: 1 + sum(sum(row["qualified"] for row in draw["counts"].values()) >= observed
                           for draw in draws) for name, draws in nulls.items()}
    result = {
        "start_utc": start, "end_utc": base.utc(), "seconds": perf_counter() - begun,
        "seeds": {"plants": PLANT_SEED, "source": SOURCE_SEED, "euler": EULER_SEED},
        "source": VERSE, "controls": plants, "target": target, "witnesses": witnesses,
        "nulls": nulls, "tail_numerators": tails, "tail_denominator": base.DRAWS + 1,
    }
    (base.RESULTS / "syllables.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"seconds": result["seconds"], "target": target, "tails": tails}))


if __name__ == "__main__":
    main()
