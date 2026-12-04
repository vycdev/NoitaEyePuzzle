"""Exact edit bounds for three chart laws on the full W306 placement menu."""

from collections import Counter, defaultdict
from functools import lru_cache
import json
import random
from time import perf_counter

from scripts.work.W306 import contexts, replay, sampling, screen as base

SEED = 20261204310
PLANT_SEED = 30604
TOTAL = base.HEAD_LENGTH + base.TAIL_LENGTH


def table(head, tail, head_ids, tail_ids):
    return Counter(zip(head_ids + tail_ids, head + tail))


def bounds(counts, n_tags):
    rows, columns = [0] * n_tags, [0] * 83
    for (tag, glyph), amount in counts.items():
        if amount > rows[tag]:
            rows[tag] = amount
        if amount > columns[glyph]:
            columns[glyph] = amount
    return TOTAL - sum(rows), TOTAL - sum(columns)


def match(row_count, counts):
    """Minimum-cost rectangular assignment with integral dual potentials."""
    real = sorted({glyph for _, glyph in counts})
    labels = real + [i for i in range(83) if i not in real][:max(0, row_count - len(real))]
    columns = len(labels)
    cost = [[-counts.get((row, label), 0) for label in labels] for row in range(row_count)]
    u, v = [0] * (row_count + 1), [0] * (columns + 1)
    p, way = [0] * (columns + 1), [0] * (columns + 1)
    for row in range(1, row_count + 1):
        p[0] = row
        current = 0
        unused = set(range(1, columns + 1))
        slack = [TOTAL + 1] * (columns + 1)
        while True:
            cost_row = p[current]
            for j in unused:
                residual = cost[cost_row - 1][j - 1] - u[cost_row] - v[j]
                if residual < slack[j]:
                    slack[j], way[j] = residual, current
            column = min(unused, key=slack.__getitem__)
            step = slack[column]
            for j in range(columns + 1):
                if j in unused:
                    slack[j] -= step
                elif j != 0:
                    u[p[j]] += step
                    v[j] -= step
            u[p[0]] += step
            current = column
            unused.remove(current)
            if p[current] == 0:
                break
        while current:
            predecessor = way[current]
            p[current] = p[predecessor]
            current = predecessor
    used = {row - 1: column - 1 for column, row in enumerate(p[1:], 1) if row}
    assert sorted(used) == list(range(row_count)) and len(set(used.values())) == row_count
    assert all(v[j] <= 0 and (p[j] or v[j] == 0) for j in range(1, columns + 1))
    assert all(cost[i][j] >= u[i + 1] + v[j + 1] for i in range(row_count) for j in range(columns))
    actual = sum(cost[i][j] for i, j in used.items())
    assert actual == sum(u[1:]) + sum(v[1:])
    return -actual, {row: labels[col] for row, col in used.items()}


def independent_match(counts, n_tags):
    """Take private labels as baselines, then enumerate contended assignments."""
    owners = defaultdict(set)
    for tag, glyph in counts:
        owners[glyph].add(tag)
    private = [0] * n_tags
    contested = defaultdict(dict)
    for (tag, glyph), weight in counts.items():
        if len(owners[glyph]) == 1:
            private[tag] = max(private[tag], weight)
        else:
            contested[tag][glyph] = weight - private[tag]
    # The private baseline may increase after the contended entries were visited.
    contested = {tag: {glyph: counts[tag, glyph] - private[tag] for glyph in edges
                       if counts[tag, glyph] > private[tag]}
                 for tag, edges in contested.items()}
    active = {tag for tag in contested if contested[tag]}
    retained = sum(private)
    while active:
        frontier = {min(active)}
        component = set()
        labels = set()
        while frontier:
            component.update(frontier)
            labels.update(glyph for tag in frontier for glyph in contested[tag])
            frontier = {tag for tag in active - component if labels.intersection(contested[tag])}
        active.difference_update(component)
        bits = {glyph: 1 << i for i, glyph in enumerate(sorted(labels))}
        members = sorted(component, key=lambda tag: (len(contested[tag]), tag))
        choices = [tuple((bits[glyph], gain) for glyph, gain in contested[tag].items()) for tag in members]

        @lru_cache(maxsize=None)
        def visit(i, used):
            if i == len(choices):
                return 0
            return max([visit(i + 1, used)] +
                       [gain + visit(i + 1, used | bit) for bit, gain in choices[i] if not used & bit])

        retained += visit(0, 0)
    return retained


def tag_ids(source):
    tagged = base.encode_tags(source, "repeat")
    alphabet = tuple(dict.fromkeys(tagged))
    ids = tuple(alphabet.index(tag) for tag in tagged)
    return alphabet, ids[:base.HEAD_LENGTH], ids[base.HEAD_LENGTH:]


def extract(entry, bodies):
    panel, first, second = entry
    body = bodies[panel]
    return body[first:first + base.HEAD_LENGTH], body[second:second + base.TAIL_LENGTH]


def candidate_frames(bodies):
    return [(panel, first, second)
            for panel, body in bodies.items()
            for first in range(base.MASK, len(body) - TOTAL + 1)
            for second in range(first + base.HEAD_LENGTH, len(body) - base.TAIL_LENGTH + 1)]


def score(source, bodies, frames, details=False):
    alphabet, hi, ti = tag_ids(source)
    n_tags = len(alphabet)
    buckets = defaultdict(list)
    forward, inverse = Counter(), Counter()
    for entry in frames:
        counts = table(*extract(entry, bodies), hi, ti)
        a, b = bounds(counts, n_tags)
        forward[a] += 1
        inverse[b] += 1
        buckets[max(a, b)].append(entry)
    best = TOTAL + 1
    witnesses = []
    evaluated = 0
    for lower in sorted(buckets):
        if lower > best:
            break
        for entry in buckets[lower]:
            head, tail = extract(entry, bodies)
            counts = table(head, tail, hi, ti)
            kept, assignment = match(n_tags, counts)
            assert kept == independent_match(counts, n_tags)
            evaluated += 1
            distance = TOTAL - kept
            assert distance >= lower
            if distance < best:
                best = distance
                witnesses.clear()
            if distance == best:
                edited = tuple(assignment[tag] for tag in hi + ti)
                assert sum(a != b for a, b in zip(head + tail, edited)) == distance
                assert replay.check(source, "repeat", edited)["conflict"] is None
                if details:
                    witnesses.append({
                        "frame": entry, "original": head + tail, "edited": edited,
                        "assignment": [[alphabet[tag], glyph] for tag, glyph in assignment.items()],
                        "changed_offsets": [i for i, (a, b) in enumerate(zip(head + tail, edited)) if a != b],
                    })
    assert len(frames) == sum(forward.values()) == sum(inverse.values())
    assert evaluated == sum(len(items) for lower, items in buckets.items() if lower <= best)
    return {"minimum": best, "frames": len(frames), "assignments": evaluated,
            "forward": dict(sorted(forward.items())), "inverse": dict(sorted(inverse.items())),
            "lower_bound": {k: len(v) for k, v in sorted(buckets.items())},
            "witnesses": witnesses}


def controls(source):
    rng = random.Random(PLANT_SEED)

    def exhaustive(rows, labels, counts):
        if not rows:
            return 0
        row, other = rows[0], rows[1:]
        return max([exhaustive(other, labels, counts)] +
                   [counts[row, label] + exhaustive(other, labels - {label}, counts)
                    for label in labels if (row, label) in counts])

    for _ in range(128):
        r, c = rng.randint(1, 5), rng.randint(1, 6)
        counts = {(i, j): rng.randrange(1, 6) for i in range(r) for j in range(c) if rng.random() < 0.6}
        assert match(r, counts)[0] == independent_match(counts, r) == exhaustive(tuple(range(r)), set(range(c)), counts)

    alphabet, hi, ti = tag_ids(source)
    for _ in range(8):
        chart = rng.sample(range(83), len(alphabet))
        h, t = tuple(chart[i] for i in hi), tuple(chart[i] for i in ti)
        changed = t[:5] + (chart[hi[0]],) + t[6:]
        for tail, expected in ((t, 0), (changed, 1)):
            counts = table(h, tail, hi, ti)
            assert bounds(counts, len(alphabet)) == (expected, expected)
            assert TOTAL - match(len(alphabet), counts)[0] == expected
            assert TOTAL - independent_match(counts, len(alphabet)) == expected
    return {"random_count_tables": 128, "positive_placements": 8, "one_edit_pairs": 8}


def main():
    start, begun = base.utc(), perf_counter()
    source = base.load_source((base.ROOT / base.SOURCE_PATH).read_bytes())
    checks = controls(source)
    bodies, starts, records = base.load_target((base.ROOT / base.TRIGRAMS).read_bytes())
    atlas = (base.ROOT / base.ATLAS).read_text()
    original, _ = base.frames_for({p: len(bodies[p]) for p in base.NAMES}, starts, base.atlas_rows(atlas))
    geometry, _ = replay.audit_geometry(
        (base.ROOT / base.MESSAGES).read_bytes(), atlas, base.NAMES, records, starts, original)
    frames = candidate_frames(bodies)
    assert len(frames) == 13047
    original = [(frame.panel, frame.head, frame.tail) for frame in original]
    assert set(original) <= set(frames)
    target = score(source, bodies, frames, details=True)
    primary = score(source, bodies, original, details=True)
    for row in target["witnesses"] + primary["witnesses"]:
        panel, head, tail = row["frame"]
        positions = base.Frame(panel, head, tail).positions()
        cells = geometry[panel]
        assert tuple(cells[j].value for j in positions) == row["original"]
        row["physical_changes"] = [
            {"body": positions[i], "pupils": cells[positions[i]].coordinates,
             "before": row["original"][i], "after": row["edited"][i]}
            for i in row["changed_offsets"]
        ]

    decoys, _ = contexts.source_controls(source)
    rng = random.Random(SEED)
    nulls = {"source": [], "euler": []}
    for i, decoy in enumerate(decoys):
        for name, pair, carriers in (
            ("source", decoy, bodies),
            ("euler", source, {p: sampling.euler_reorder(body, rng) for p, body in bodies.items()}),
        ):
            draw = score(pair, carriers, frames)
            nulls[name].append([draw["minimum"], draw["assignments"]])
        if (i + 1) % 25 == 0:
            print(f"{i + 1}/199 draws from each null, {perf_counter() - begun:.1f}s", flush=True)

    exact = target["minimum"]
    tails = {name: 1 + sum(draw[0] <= exact for draw in draws) for name, draws in nulls.items()}
    result = {
        "start_utc": start, "end_utc": base.utc(), "seconds": perf_counter() - begun,
        "seeds": {"plants": PLANT_SEED, "source": contexts.SOURCE_SEED, "euler": SEED},
        "controls": checks, "target": target, "primary": primary, "nulls": nulls,
        "tail_numerators": tails, "tail_denominator": base.DRAWS + 1,
    }
    (base.RESULTS / "distance.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"seconds": result["seconds"], "minima": [exact, primary["minimum"]], "tails": tails}))


if __name__ == "__main__":
    main()
