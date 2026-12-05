"""Frozen W365 adjacent triple scan and controls."""

import argparse
import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path
from statistics import median
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from lag4_isomorph_precision import EulerSampler

OUT = ROOT / "results/work/W365"
JSON = ROOT / "data/derived/messages.json"
CSV = ROOT / "data/derived/trigrams.csv"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PREFIX = 24
WIDTHS = range(8, 35)
NULL_COUNT = 399
ALPHABET = tuple(range(83))


def dump(filename, obj):
    (OUT / filename).write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_eyes():
    obj = json.loads(JSON.read_text(encoding="utf-8"))["messages"]
    seqs = [tuple(obj[name]["values"]) for name in NAMES]
    assert all(seq[1] == 66 and no_doubles(seq) for seq in seqs)
    bodies = tuple(seq[1:] for seq in seqs)
    assert tuple(map(len, bodies)) == LENGTHS
    assert set().union(*map(set, bodies)) == set(ALPHABET)
    return bodies


def no_doubles(seq):
    return all(a != b for a, b in zip(seq, seq[1:]))


def fingerprints(body, widths, cutoff):
    """First-occurrence encodings built once per start, then sliced by width."""
    limit = max(widths)
    lowest = min(widths)
    patterns = {}
    for start in range(cutoff, len(body) - lowest + 1):
        ids = {}
        patterns[start] = bytes(
            ids.setdefault(value, len(ids)) for value in body[start:start + limit]
        )
    return patterns


def match(a, b, c):
    """Return held-out distinct bindings, forward conflicts, and inverse conflicts."""
    first = dict(zip(a, b))
    second = dict(zip(b, c))
    sources = first.keys() & second.keys()
    held = tuple(sorted((x, first[x], second[x]) for x in sources))
    forward = tuple((x, expected, actual) for x, expected, actual in held if expected != actual)
    first_inverse = {value: key for key, value in first.items()}
    second_inverse = {value: key for key, value in second.items()}
    inverse = tuple(
        (y, first_inverse[y], second_inverse[y])
        for y in sorted(first_inverse.keys() & second_inverse.keys())
        if first_inverse[y] != second_inverse[y]
    )
    return held, forward, inverse


def merge_components(hits):
    """Merge occupied intervals of eligible triples, retaining transfer counts."""
    components = []
    for row in sorted(hits, key=lambda hit: (hit["start"], hit["width"])):
        start = row["start"]
        end = start + 3 * row["width"]
        if not components or start >= components[-1]["end"]:
            components.append({"start": start, "end": end, "eligible": 0, "pass": 0})
        group = components[-1]
        group["end"] = max(group["end"], end)
        group["eligible"] += 1
        group["pass"] += row["pass"]
    return components


def scan(bodies, widths=WIDTHS, minimum_ties=3, minimum_held=3, cutoff=PREFIX, detail=False):
    totals = Counter()
    panels = {}
    for panel, body in zip(PANELS, bodies):
        cache = fingerprints(body, widths, cutoff)
        counts = Counter()
        widths_counts = {}
        shapes = []
        eligible = []
        for width in widths:
            row_counts = Counter()
            for start in range(cutoff, len(body) - 3 * width + 1):
                row_counts["menu"] += 1
                middle, last = start + width, start + 2 * width
                form = cache[start][:width]
                if form != cache[middle][:width]:
                    continue
                row_counts["first_pair"] += 1
                if form != cache[last][:width]:
                    continue
                row_counts["common_shape"] += 1
                tied = width - max(form) - 1
                row_counts["shape_with_repeat"] += tied > 0
                row_counts["shape_ties_ge_2"] += tied >= 2
                row_counts["shape_ties_ge_3"] += tied >= 3
                if tied < minimum_ties and not (detail and tied):
                    continue
                a = body[start:middle]
                b = body[middle:last]
                c = body[last:last + width]
                held, forward, inverse = match(a, b, c)
                passed = not (forward or inverse)
                row = {
                    "start": start,
                    "width": width,
                    "ties": tied,
                    "equal_pairs": sum(n * (n - 1) // 2 for n in Counter(a).values()),
                    "held": [list(x) for x in held],
                    "forward": [list(x) for x in forward],
                    "inverse": [list(x) for x in inverse],
                    "pass": passed,
                }
                if detail:
                    shapes.append(row)
                if tied < minimum_ties or len(held) < minimum_held:
                    continue
                row_counts["eligible"] += 1
                row_counts["forward_conflict"] += bool(forward)
                row_counts["inverse_conflict"] += bool(inverse)
                row_counts["pass"] += passed
                eligible.append(row)
            counts.update(row_counts)
            if detail:
                widths_counts[width] = dict(row_counts)
        components = merge_components(eligible)
        counts["components"] = sum(group["pass"] > 0 for group in components)
        counts["panel_calls"] = int(counts["components"] > 0)
        totals.update(counts)
        entry = {"counts": dict(counts), "components": components}
        if detail:
            entry.update(widths=widths_counts, repeat_shapes=shapes, eligible=eligible)
        panels[panel] = entry
    return {"totals": dict(totals), "panels": panels}


def positive_composition(total, slots, rng):
    cuts = [0] + sorted(rng.sample(range(1, total), slots - 1)) + [total]
    return [b - a for a, b in zip(cuts, cuts[1:])]


def legal_draw(generator, condition):
    for _ in range(10_000):
        item = generator()
        if condition(item):
            return item
    raise RuntimeError("10,000 synthetic proposals exhausted")


def no_double_carrier(length, rng, forbidden_first=()):
    if not length:
        return ()
    seq = [rng.choice([x for x in ALPHABET if x not in forbidden_first])]
    for _ in range(length - 1):
        label = rng.randrange(82)
        seq.append(label + (label >= seq[-1]))
    return tuple(seq)


def encode(template, chart):
    return tuple(chart[token] for token in template)


def join_tiles(tiles):
    return tuple(x for tile in tiles for x in tile)


def planted_packet(index):
    rng = random.Random(36510000 + index)
    cycle = rng.sample(ALPHABET, len(ALPHABET))
    perm = dict(zip(cycle, cycle[1:] + cycle[:1]))
    positive = []
    negative = []
    for length in LENGTHS:
        common = no_double_carrier(length, rng)
        positive.append(common)
        negative.append(common)
    targets = []
    used_panels = set()
    for j, width in enumerate((8 + index, 34 - index)):
        candidates = ((index + 4 * j + offset) % len(PANELS) for offset in range(len(PANELS)))
        panel = next(
            p for p in candidates if p not in used_panels and LENGTHS[p] >= PREFIX + 3 * width
        )
        used_panels.add(panel)
        length = LENGTHS[panel]
        start = rng.randrange(PREFIX, length - 3 * width + 1)
        excess = min(3 + (index + j) % 5, width - 4)
        distinct = width - excess
        overlap = 3 + (2 * index + j) % (distinct - 3)
        tokens = list(range(distinct)) + rng.choices(range(distinct), k=excess)
        template = legal_draw(lambda: rng.sample(tokens, len(tokens)), no_doubles)
        count = distinct - overlap
        runs = positive_composition(distinct, count, rng)
        gaps = positive_composition(len(ALPHABET) - distinct, count, rng)
        offset = rng.randrange(len(ALPHABET))
        rotated = cycle[offset:] + cycle[:offset]
        support = []
        at = 0
        for run, gap in zip(runs, gaps):
            support.extend(rotated[at:at + run])
            at += run + gap
        supports = [support, [perm[x] for x in support]]
        supports.append([perm[x] for x in supports[1]])
        assert len(set(supports[0]) & set(supports[1])) == overlap

        def stationary():
            chart = rng.sample(support, distinct)
            a = encode(template, chart)
            b = tuple(perm[x] for x in a)
            c = tuple(perm[x] for x in b)
            return a + b + c

        def independent():
            return join_tiles(
                encode(template, rng.sample(symbols, distinct)) for symbols in supports
            )

        clean = legal_draw(stationary, no_doubles)
        control = legal_draw(independent, no_doubles)
        left = no_double_carrier(start, rng, (clean[0], control[0]))[::-1]
        right = no_double_carrier(length - start - 3 * width, rng, (clean[-1], control[-1]))
        positive[panel] = left + clean + right
        negative[panel] = left + control + right
        targets.append({
            "panel": panel, "start": start, "width": width, "ties": excess, "overlap": overlap,
            "template": template, "supports": supports,
        })
    return tuple(positive), tuple(negative), targets, perm


def score_controls():
    rows = []
    for index in range(24):
        positive, negative, targets, _ = planted_packet(index)
        pair = [scan(packet, detail=True) for packet in (positive, negative)]
        for target in targets:
            panel = PANELS[target["panel"]]
            start, width = target["start"], target["width"]
            target["arm"] = [
                next(
                    hit for hit in result["panels"][panel]["eligible"]
                    if (hit["start"], hit["width"]) == (start, width)
                )
                for result in pair
            ]
        rows.append({
            "index": index,
            "targets": targets,
            "positive": pair[0]["totals"],
            "negative": pair[1]["totals"],
            "true_call": all(target["arm"][0]["pass"] for target in targets),
            "false_call": pair[1]["totals"]["panel_calls"] >= 2,
        })
    return {
        "packets": rows, "true_calls": sum(row["true_call"] for row in rows),
        "false_calls": sum(row["false_call"] for row in rows),
    }


def shuffles(bodies, seed=36520000, draws=NULL_COUNT):
    rng = random.Random(seed)
    samplers = [EulerSampler(body[PREFIX - 1:]) for body in bodies]
    for _ in range(draws):
        yield tuple(
            body[:PREFIX - 1] + tuple(sampler.draw(rng))
            for body, sampler in zip(bodies, samplers)
        )


def distribution(values):
    return dict(sorted(Counter(values).items()))


def score_eyes():
    bodies = read_eyes()
    eye = scan(bodies, detail=True)
    shuffled_counts = []
    seen = set()
    seen_panels = [set() for _ in PANELS]
    changed = []
    for packet in shuffles(bodies):
        seen.add(packet)
        for pool, body in zip(seen_panels, packet):
            pool.add(body)
        changed.append(sum(a != b for body, new in zip(bodies, packet) for a, b in zip(body, new)))
        shuffled_counts.append(scan(packet)["totals"])
    score = eye["totals"]["components"]
    exceedances = sum(row["components"] >= score for row in shuffled_counts)
    return {
        "inputs": {str(path.relative_to(ROOT)): sha(path) for path in (JSON, CSV)},
        "eye": eye,
        "null": {
            "seed": 36520000, "draws": NULL_COUNT,
            "scores": shuffled_counts, "exceedances": exceedances,
            "inclusive_tail": (1 + exceedances) / (NULL_COUNT + 1),
            "score_histogram": distribution(row["components"] for row in shuffled_counts),
            "distinct_packets": len(seen),
            "distinct_by_panel": [len(pool) for pool in seen_panels],
            "changed_cells_min_median_max": [min(changed), median(changed), max(changed)],
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    stage = parser.parse_args().stage
    before = perf_counter()
    if stage == "eye":
        qualified = json.loads((OUT / "controls.json").read_text(encoding="utf-8"))
        if qualified["true_calls"] < 18 or qualified["false_calls"] > 2:
            raise RuntimeError("packet qualification failed")
        result = score_eyes()
    else:
        result = score_controls()
    result["seconds"] = perf_counter() - before
    dump(stage + ".json", result)
    print(stage, result["seconds"])


if __name__ == "__main__":
    main()
