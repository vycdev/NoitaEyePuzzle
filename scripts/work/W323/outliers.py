"""One arbitrary complete block in an otherwise balanced clipped parse."""
import json
import time
from collections import Counter

from clipped import phase_grid
from screen import RESULTS, load_eye, no_doubles, utc, write_json
from verify import annotated_eye_spans, read_physical_bodies


def compare(word, p, h, k, excluded):
    full = [word[h + i * p:h + (i + 1) * p] for i in range(k) if i != excluded]
    bag = Counter(full[0])
    if not all(Counter(piece) == bag for piece in full):
        return None
    if Counter(word[:h]) - bag or Counter(word[h + k * p:]) - bag:
        return None
    return "literal" if all(piece == full[0] for piece in full) else "reordered"


def census(word):
    histogram = Counter(word)
    rare = [i for i, glyph in enumerate(word) if histogram[glyph] == 1]
    result = {"phases": 0, "exception_choices": 0, "choices_after_singletons": 0,
              "singleton_positions": rare, "survivors": []}
    for p, h, k, t in phase_grid(len(word)):
        if k < 3:
            continue
        result["phases"] += 1
        result["exception_choices"] += k + 1
        if not rare:
            eligible = range(-1, k)
        else:
            first, last = (rare[0] - h) // p, (rare[-1] - h) // p
            eligible = [first] if 0 <= first == last < k else []
        for mark in eligible:
            result["choices_after_singletons"] += 1
            kind = compare(word, p, h, k, mark)
            if kind is not None:
                result["survivors"].append([p, h, k, t, mark, kind])
    return result


def oracle(word, grid):
    hits = []
    tested = 0
    for p, head, full, tail in grid:
        starts = list(range(head, head + full * p, p))
        rendered = [word[i:i + p] for i in starts]
        sorted_units = [sorted(part) for part in rendered]
        pieces = [word[:head], word[starts[-1] + p:]]
        for ignored in range(-1, full):
            tested += 1
            remaining = [i for i in range(full) if i != ignored]
            base = sorted_units[remaining[0]]
            if any(sorted_units[i] != base for i in remaining[1:]):
                continue
            for edge in pieces:
                spare = base.copy()
                for glyph in edge:
                    if glyph not in spare:
                        break
                    spare.remove(glyph)
                else:
                    continue
                break
            else:
                orders = {tuple(rendered[i]) for i in remaining}
                kind = "literal" if len(orders) == 1 else "reordered"
                hits.append([p, head, full, tail, ignored, kind])
    return tested, hits


def replay(word, measured):
    grid = []
    n = len(word)
    for width in range(1, n // 3 + 1):
        for head in range(width):
            starts = list(range(head, n - width + 1, width))
            if len(starts) >= 3:
                grid.append((width, head, len(starts), n - starts[-1] - width))
    expected = oracle(word, grid)
    assert measured["phases"] == len(grid)
    assert (measured["exception_choices"], measured["survivors"]) == expected
    assert measured["singleton_positions"] == [i for i, glyph in enumerate(word) if word.count(glyph) == 1]
    rare = measured["singleton_positions"]
    candidates = 0
    for w, head, count, _ in grid:
        for i in range(-1, count):
            covered = set() if i == -1 else set(range(head + i * w, head + (i + 1) * w))
            candidates += set(rare) <= covered
    assert candidates == measured["choices_after_singletons"]


def controls():
    raw = json.loads((RESULTS / "plants.json").read_text())
    clipped = json.loads((RESULTS / "clipped.json").read_text())["plants"]
    output = []
    for plant, clip in zip(raw, clipped):
        p, h, k, t, _ = clip["target"]
        word = plant["positive"]
        fresh = sorted(set(range(83)) - set(word))
        assert len(fresh) >= 2 * p
        before, after = word[-h:], word[:t]
        pos = before + word + fresh[:p] + after
        negative = before + fresh[p:2 * p] + word[p:] + fresh[:p] + after
        for arm in (pos, negative):
            assert no_doubles(arm)
        positive = census(pos)
        decoy = census(negative)
        replay(pos, positive)
        replay(negative, decoy)
        assert [p, h, k + 1, t, k, "reordered"] in positive["survivors"]
        assert not any(row[:4] == [p, h, k + 1, t] for row in decoy["survivors"])
        output.append({"target": [p, h, k + 1, t], "positive": positive, "negative": decoy})
    return output


def main():
    start = utc()
    t0 = time.perf_counter()
    plants = controls()
    t1 = time.perf_counter()
    bodies, spans = load_eye()
    physical, _ = read_physical_bodies()
    assert bodies == physical and spans == annotated_eye_spans(physical)
    eye = {}
    for name, (panel, lo, hi) in spans.items():
        eye[name] = census(bodies[panel][lo:hi])
        replay(physical[panel][lo:hi], eye[name])
    t2 = time.perf_counter()
    write_json("outliers.json", {"utc_start": start, "utc_end": utc(), "eye": eye, "plants": plants,
                                "plant_seconds": t1 - t0, "eye_seconds": t2 - t1})
    print({key: sum(row[key] for row in eye.values()) for key in
           ("phases", "exception_choices", "choices_after_singletons")})
    print("outlier survivors", sum(len(row["survivors"]) for row in eye.values()))


if __name__ == "__main__":
    main()
