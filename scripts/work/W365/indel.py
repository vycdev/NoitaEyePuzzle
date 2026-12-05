"""One indel in one adjacent tile, with exact shortlist and held-out replay."""

import random
from collections import Counter
from itertools import combinations
from time import perf_counter

from one_change import brute_full, shape, untouched_sources
from replay import equality_prefixes, physical_input
from screen import (
    ALPHABET, NULL_COUNT, PANELS, PREFIX, WIDTHS, dump, fingerprints, legal_draw,
    match, no_doubles, planted_packet, read_eyes, shuffles,
)


def locations(start, width, delta, changed):
    return tuple(start + j * width + delta * (changed < j) for j in range(3))


def snippets(body, start, width, delta, changed):
    return tuple(
        body[lo:lo + width + delta * (j == changed)]
        for j, lo in enumerate(locations(start, width, delta, changed))
    )


def assemble(tiles, changed, replacement):
    result = list(tiles)
    result[changed] = replacement
    return tuple(result)


def alternatives(tiles, changed, delta, outer):
    current = tiles[changed]
    template = shape(tiles[(changed + 1) % 3])
    width = len(template)
    results = []
    limit = len(current) + (delta < 0)
    for position in range(limit):
        if delta > 0:
            candidates = [(current[position], current[:position] + current[position + 1:])]
        else:
            if shape(template[:position] + template[position + 1:]) != shape(current):
                continue
            repeats = {
                current[i - int(i > position)]
                for i, label in enumerate(template) if i != position and label == template[position]
            }
            labels = repeats or (set(ALPHABET) - set(current))
            candidates = [(label, current[:position] + (label,) + current[position:]) for label in sorted(labels)]
        for label, proposed in candidates:
            if shape(proposed) != template:
                continue
            a, b, c = assemble(tiles, changed, proposed)
            repaired = (outer[0],) + a + b + c + (outer[1],)
            if repaired[-1] is None:
                repaired = repaired[:-1]
            if not no_doubles(repaired):
                continue
            held, forward, inverse = match(a, b, c)
            if len(held) < 3 or forward or inverse:
                continue
            original_support = len(held) if delta > 0 else untouched_sources(a, b, width * changed + position, width)
            if original_support >= 3:
                results.append((position, label, len(held), original_support))
    return sorted(results)


def component_count(spans):
    end = -1
    count = 0
    for start, stop in sorted(spans):
        count += start >= end
        end = max(end, stop)
    return count


def shortlist(bodies, audit=False):
    for p, body in enumerate(bodies):
        cache = equality_prefixes(body, PREFIX, WIDTHS) if audit else fingerprints(body, WIDTHS, PREFIX)
        for width in WIDTHS:
            enough = set()
            if audit:
                possible = {row[width] for row in cache.values() if len(row) > width}
                for mask in possible:
                    ties = sum(
                        bool(mask & (((1 << j) - 1) << (j * (j - 1) // 2))) for j in range(1, width)
                    )
                    if ties >= 3:
                        enough.add(mask)
            else:
                enough = {row[:width] for row in cache.values() if len(row) >= width and width - max(row[:width]) - 1 >= 3}
            if not enough:
                continue
            for delta in (-1, 1):
                for changed in range(3):
                    other1, other2 = sorted({0, 1, 2} - {changed})
                    for start in range(PREFIX, len(body) - (3 * width + delta) + 1):
                        starts = locations(start, width, delta, changed)
                        if audit:
                            a, b = cache[starts[other1]][width], cache[starts[other2]][width]
                        else:
                            a, b = cache[starts[other1]][:width], cache[starts[other2]][:width]
                        if a == b and a in enough:
                            yield p, start, width, delta, changed


def by_geometries(bodies):
    return 3 * sum(
        max(0, len(body) - PREFIX - (3 * width + delta) + 1)
        for body in bodies for width in WIDTHS for delta in (-1, 1)
    )


def replay_alternatives(tiles, changed, delta, outer):
    current = tiles[changed]
    target = tiles[(changed + 1) % 3]
    width = len(target)
    fixed = [tuple(x) for x in tiles]
    results = []
    if delta > 0:
        possibilities = [(i, current[i], current[:i] + current[i+1:]) for i in range(len(current))]
    else:
        possibilities = []
        for i in range(width):
            kept = tuple(k for k in range(width) if k != i)
            aligned = dict(zip(kept, current))
            if any(
                (aligned[a] == aligned[b]) != (target[a] == target[b])
                for a, b in combinations(kept, 2)
            ):
                continue
            for label in ALPHABET:
                if all((label == aligned[j]) == (target[i] == target[j]) for j in kept):
                    possibilities.append((i, label, current[:i] + (label,) + current[i:]))
    for pos, label, proposed in possibilities:
        fixed[changed] = proposed
        repaired = sum(fixed, ())
        with_neighbors = (outer[0],) + repaired
        if outer[1] is not None:
            with_neighbors += (outer[1],)
        if not no_doubles(with_neighbors):
            continue
        checked = brute_full(repaired, width, 3, 3, None if delta > 0 else changed * width + pos)
        if checked is not None and checked[1] >= 3:
            results.append((pos, label, *checked))
    return sorted(results)


def scan(bodies, audit=True, detail=False, mandated=()):
    geometries = set(shortlist(bodies))
    if audit:
        assert geometries == set(shortlist(bodies, audit=True))
    counts = Counter({"menu": by_geometries(bodies), "shortlisted": len(geometries)})
    registered = set(mandated)
    details = []
    spans = [set() for _ in PANELS]
    for p, start, width, delta, changed in sorted(geometries | registered):
        body = bodies[p]
        tiles = snippets(body, start, width, delta, changed)
        end = start + 3 * width + delta
        outer = (body[start - 1], body[end] if end < len(body) else None)
        if (p, start, width, delta, changed) in geometries:
            edits = alternatives(tiles, changed, delta, outer)
        else:
            edits = []
        if audit:
            assert edits == replay_alternatives(tiles, changed, delta, outer)
        if edits:
            counts["witnesses"] += len(edits)
            counts["long_repairs" if delta > 0 else "short_repairs"] += 1
            spans[p].add((start, end))
        if detail:
            details.append({
                "panel": p, "start": start, "width": width, "delta": delta,
                "changed_tile": changed, "edits": [list(x) for x in edits],
            })
    components = [component_count(rows) for rows in spans]
    counts["occupied_spans"] = sum(map(len, spans))
    counts["components"] = sum(components)
    counts["panel_calls"] = sum(n > 0 for n in components)
    return dict(counts), details


def remove(seq, position):
    return seq[:position] + seq[position + 1:]


def insert(seq, position, label):
    return seq[:position] + (label,) + seq[position:]


def delete_options(a, b, start, width, changed):
    tiles = snippets(a, start, width, 0, changed)
    A, B, _ = tiles
    return [
        i for i in range(width)
        if untouched_sources(A, B, width * changed + i, width) >= 3
        and no_doubles(remove(a, start + changed * width + i))
        and no_doubles(remove(b, start + changed * width + i))
    ]


def controls():
    scores = []
    for index in range(24):
        rng = random.Random(36581000 + index)
        true, false, targets, _ = planted_packet(index)
        pair = [list(true), list(false)]
        selected = []
        for j, target in enumerate(targets):
            p, start, width = (target[k] for k in ("panel", "start", "width"))
            delta = 1 if (index + j) % 2 else -1
            changed = rng.randrange(3)
            fallback = False
            if delta < 0:
                possibilities = delete_options(true[p], false[p], start, width, changed)
                if possibilities:
                    local = rng.choice(possibilities)
                else:
                    fallback = True
                    selected_tile = [
                        (tile, i) for tile in range(3)
                        for i in delete_options(true[p], false[p], start, width, tile)
                    ]
                    changed, local = rng.choice(selected_tile)
                position = start + changed * width + local
                original = true[p][position]
                for arm, body in enumerate((true[p], false[p])):
                    pair[arm][p] = remove(body, position)
            else:
                local = rng.randrange(width + 1)
                position = start + changed * width + local
                for arm, body in enumerate((true[p], false[p])):
                    new = legal_draw(
                        lambda: rng.choice(ALPHABET),
                        lambda label: no_doubles(insert(body, position, label)),
                    )
                    pair[arm][p] = insert(body, position, new)
                    if arm == 0:
                        original = new
            selected.append((p, start, width, delta, changed, local, original, fallback))
        geometry = [target[:5] for target in selected]
        yes, no = [scan(packet, detail=True, mandated=geometry) for packet in pair]
        calls = []
        for p, start, width, delta, changed, local, label, fallback in selected:
            row = next(
                row for row in yes[1] if (row["panel"], row["start"], row["width"], row["delta"], row["changed_tile"])
                == (p, start, width, delta, changed)
            )
            calls.append({
                "panel": PANELS[p], "start": start, "width": width, "delta": delta, "changed_tile": changed,
                "edit_position": local, "edit_glyph": label, "fallback": fallback,
                "admissible_repairs": len(row["edits"]),
                "true": any(edit[:2] == [local, label] for edit in row["edits"]),
            })
        scores.append({
            "index": index, "selected": calls, "positive": yes[0], "negative": no[0],
            "true_call": all(row["true"] for row in calls), "false_call": no[0]["panel_calls"] >= 2,
        })
    return scores


def main():
    before = perf_counter()
    calibration = controls()
    controls_seconds = perf_counter() - before
    eye = read_eyes()
    csv_eye, _ = physical_input()
    assert eye == csv_eye
    counts, candidates = scan(csv_eye, detail=True)
    null_scores = [
        scan(packet)[0] for packet in shuffles(eye, seed=36582000)
    ]
    exceed = sum(row["components"] >= counts["components"] for row in null_scores)
    result = {
        "controls": calibration, "true_calls": sum(row["true_call"] for row in calibration),
        "false_calls": sum(row["false_call"] for row in calibration),
        "eye": counts, "eye_candidates": candidates, "null_draws": len(null_scores),
        "null_summary": {
            field: dict(Counter(row.get(field, 0) for row in null_scores))
            for field in ("shortlisted", "occupied_spans", "components")
        },
        "inclusive_tail": (1 + exceed) / (NULL_COUNT + 1), "controls_seconds": controls_seconds,
        "seconds": perf_counter() - before,
    }
    dump("indel.json", result)
    print(counts, result["true_calls"], result["false_calls"], result["inclusive_tail"])


if __name__ == "__main__":
    main()
