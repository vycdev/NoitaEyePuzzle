"""Exact Euler null unions via split-state replay and compressed intersections."""

from collections import Counter, defaultdict
from itertools import product
from math import log10
import signal
from time import process_time

import euler_support as support
import replay
import samples
from model import BULK, OUT, PREFIX, RADIX, decode, decode_terms, hamming, read, utc, write

TABLE_CAP = 200_000
DISTANCE = support.MIN_DISTANCE


def split_paths(trail, left_glyph, first_plain, key, charts, radix, size, seam=(1, 2)):
    k, a, b, _ = key
    target = Counter(zip(trail, trail[1:]))
    strides = {}
    modulus = 1
    for edge, copies in sorted(target.items()):
        strides[edge] = modulus
        modulus *= copies + 1
    full = modulus - 1
    end = trail[-1]
    total = len(trail) - 1
    half = total * seam[0] // seam[1]
    assert 0 < half < total
    outgoing = defaultdict(list)
    incoming = defaultdict(list)
    for (u, v), stride in strides.items():
        outgoing[u].append((v, stride))
        incoming[v].append((u, stride))

    meeting = defaultdict(list)
    paths = [trail[0]]
    left_visits = 0

    def forward(older, v, p, used):
        nonlocal left_visits
        left_visits += 1
        if left_visits > support.NODE_CAP:
            raise support.Capped("split forward traversal node cap")
        if len(paths) == half + 1:
            meeting[v, used].append((older, p, tuple(paths)))
            return
        for w, stride in outgoing[v]:
            copies = target[v, w]
            if used // stride % (copies + 1) == copies:
                continue
            bias = (k + a * p + b * older + v * v) % radix
            # Explicitly test the admissible letters in forward order.
            for q in range(size):
                if charts[v][(q + bias) % radix] == w:
                    paths.append(w)
                    forward(v, w, q, used + stride)
                    paths.pop()
                    break

    forward(left_glyph, trail[0], first_plain, 0)
    if not meeting:
        return set(), (left_visits, 0)
    remaining = total - half
    result = set()
    paths = [end]
    inv = pow(a % radix, -1, radix)
    right_visits = 0

    def backward(v, w, q, used):
        nonlocal right_visits
        right_visits += 1
        if right_visits > support.NODE_CAP:
            raise support.Capped("split reverse traversal node cap")
        r = charts[v].index(w)
        bias = (r - k - v * v - q) % radix
        if len(paths) == remaining + 1:
            for older, p, leading in meeting.get((v, full - used), ()):
                if (bias - b * older) % radix == (a * p) % radix:
                    result.add(leading + tuple(reversed(paths[:-1])))
                    if len(result) > support.NODE_CAP:
                        raise support.Capped("split result cap")
            return
        for u, stride in incoming[v]:
            copies = target[u, v]
            if used // stride % (copies + 1) == copies:
                continue
            p = (inv * (bias - b * u)) % radix
            if p < size:
                paths.append(u)
                backward(u, v, p, used + stride)
                paths.pop()

    for v, stride in incoming[end]:
        paths.append(v)
        for q in range(size):
            backward(v, end, q, stride)
        paths.pop()
    return result, (left_visits, right_visits)


def group_body_trails(key_covers, parent):
    groups = []
    for i, body in enumerate(parent):
        masks = defaultdict(int)
        for key_id, covers in enumerate(key_covers):
            for trail in covers[i]:
                masks[trail] |= 1 << key_id
        counted = Counter((mask, hamming([body], [trail])) for trail, mask in masks.items())
        groups.append(counted)
    return groups


def union_via_keys(groups, key_count, threshold):
    partial = Counter({((1 << key_count) - 1, 0): 1})
    highwater = 1
    for body in sorted(groups, key=len):
        following = Counter()
        for (used, a), n in partial.items():
            for (chosen, b), m in body.items():
                both = used & chosen
                if both:
                    following[both, min(threshold, a + b)] += n * m
        if len(following) > TABLE_CAP:
            raise support.Capped("key-intersection table cap")
        highwater = max(highwater, len(following))
        partial = following
    return sum(weight for (_, distance), weight in partial.items() if distance == threshold), highwater


def histogram_in(mask, distances):
    counts = Counter()
    while mask:
        bit = mask & -mask
        mask ^= bit
        counts[distances[bit.bit_length() - 1]] += 1
    return counts


def qualified_product(histograms, threshold):
    table = Counter({0: 1})
    for counts in histograms:
        following = Counter()
        for x, n in table.items():
            for y, m in counts.items():
                following[min(threshold, x + y)] += n * m
        table = following
    return table[threshold]


def union_via_rectangles(key_covers, parent, threshold):
    all_trails = [sorted(set().union(*(row[i] for row in key_covers)))
                  for i in range(len(parent))]
    indices = [{trial: i for i, trial in enumerate(trails)} for trails in all_trails]
    distances = [[hamming([body], [trial]) for trial in trails]
                 for body, trails in zip(parent, all_trails)]
    rectangles = [tuple(sum(1 << idx[trail] for trail in covers)
                        for idx, covers in zip(indices, row))
                  for row in key_covers]
    terms = Counter()
    highwater = 0
    for shape in sorted(set(rectangles)):
        if not all(shape):
            continue
        additions = Counter({shape: 1})
        for prior, coefficient in terms.items():
            common = tuple(left & right for left, right in zip(shape, prior))
            if all(common):
                additions[common] -= coefficient
        terms.update(additions)
        terms = Counter({shape: coefficient for shape, coefficient in terms.items() if coefficient})
        if len(terms) > TABLE_CAP:
            raise support.Capped("rectangle inclusion-exclusion table cap")
        highwater = max(highwater, len(terms))
    count = 0
    for shape, coefficient in terms.items():
        by_body = [histogram_in(mask, grid) for mask, grid in zip(shape, distances)]
        count += coefficient * qualified_product(by_body, threshold)
    assert count >= 0
    return count, highwater


def miniature_union():
    # Three distinct binary two-cell suffixes; inputs with shared output
    # suffixes but no single shared key must never be counted.
    universe = [(0, 0), (0, 1), (1, 0)]
    subsets = [{trial for bit, trial in enumerate(universe) if mask & (1 << bit)}
               for mask in range(1, 8)]
    parent = [universe[0], universe[0]]
    tests = 0
    for first, second, third, fourth in product(subsets, repeat=4):
        covers = [[first, second], [third, fourth]]
        plain_union = set(product(first, second)) | set(product(third, fourth))
        for threshold in (0, 1, 2, 3):
            count = sum(hamming(parent, packet) >= threshold for packet in plain_union)
            assert union_via_keys(group_body_trails(covers, parent), len(covers), threshold)[0] == count
            assert union_via_rectangles(covers, parent, threshold)[0] == count
            tests += 1
    return tests


def miniature_seams(seam=(1, 2)):
    radix, size = 3, 2
    charts = replay.charts_for(radix)
    checked = 0
    for suffix in product(range(radix + 1), repeat=5):
        original = (2, *suffix)
        if any(u == v for u, v in zip(original, original[1:])):
            continue
        for k, a, b, p in product(range(radix), (1, -1), (1, 2), range(size)):
            key = (k, a, b, p)
            arguments = original, 1, p, key, charts, radix, size
            expected, _ = support.forward_paths(*arguments)
            reconstructed, _ = split_paths(*arguments, seam=seam)
            assert expected == reconstructed
            checked += 1
    return checked


def inspect_parent(label, wire, witness, baseline, seam=(1, 2)):
    charts = replay.charts_for(RADIX)
    suffixes = [body[PREFIX:] for body in wire]
    keys = support.locate_prefix_keys(wire)
    suffix_counts = {}
    cover = []
    nodes = Counter()
    weight = 0
    for key, decoded in sorted(keys.items()):
        for_body = []
        for body, prefix_text, suffix in zip(wire, decoded, suffixes):
            args = suffix, body[PREFIX - 1], prefix_text[-1], key, charts, RADIX, 29
            reference, visits = support.forward_paths(*args)
            alternative, (left, right) = split_paths(*args, seam=seam)
            assert alternative == reference
            for_body.append(alternative)
            for path in alternative:
                candidate = body[:PREFIX] + list(path)
                text = decode(decode_terms(candidate), key)
                assert [*replay.emit(text, key, charts=charts)] == candidate
                assert Counter(zip(path, path[1:])) == Counter(zip(suffix, suffix[1:]))
            nodes.update(original_forward=visits, split_left=left, split_right=right)
        cover.append(for_body)
        suffix_counts[key] = [len(paths) for paths in for_body]
        weight += qualified_product([support.distance_counts(suffix, trails)
                                     for suffix, trails in zip(suffixes, for_body)], DISTANCE)
    if baseline["status"] == "complete":
        assert weight == baseline["distance_qualified_key_packet_pairs"]
        for row in baseline["details"]:
            assert suffix_counts[tuple(row["key"])] == row["legal_suffix_counts"]
    counted, mask_cells = union_via_keys(group_body_trails(cover, suffixes), len(cover), DISTANCE)
    alternative, inclusion_cells = union_via_rectangles(cover, suffixes, DISTANCE)
    assert counted == alternative <= weight
    lower, cuts = support.continued_lower_bound(wire, witness)
    if baseline["status"] == "complete":
        assert lower == baseline["distance_acceptance_lower_count"]
    upper = min(0.0, log10(counted) - log10(lower - 1)) if counted and lower > 1 else None
    return {"label": label, "status": "complete", "prefix_keys": len(keys),
            "legal_key_packet_pairs": weight, "exact_legal_packets": counted,
            "distance_acceptance_lower_count": lower, "cuts": cuts,
            "log10_second_null_probability_upper": upper,
            "max_intersection_cells": mask_cells, "max_rectangle_terms": inclusion_cells,
            "nodes": dict(nodes)}


def main():
    before = process_time()
    baseline = {row["label"]: row for row in read(OUT / "euler_support.json")["parents"]}
    sources = []
    for i, plant in enumerate(read(BULK / "development.json"), 1):
        parent = plant["wire"]
        null = samples.null_wire(parent, [parent], ("support-count", i))["wire"]
        sources.append((f"development-{i}", parent, null))
    d_path = BULK / "closed_clause_control.json"
    if d_path.is_file():
        row = read(d_path)
        sources.append(("authored-clause-reorder", row["wire_plant"], row["wire_control"]))
    signal.signal(signal.SIGPROF, support.expire)
    signal.setitimer(signal.ITIMER_PROF, support.CPU_CAP)
    rows = []
    tiny = {}
    try:
        tiny["suffix_seams"] = miniature_seams()
        tiny["whole_packet_unions"] = miniature_union()
        for label, parent, null in sources:
            try:
                rows.append(inspect_parent(label, parent, null, baseline[label]))
            except support.Capped as exc:
                rows.append({"label": label, "status": "unknown", "error": str(exc)})
    except support.FamilyCap as exc:
        rows.append({"status": "unknown", "error": str(exc)})
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    write(OUT / "euler_union.json", {"utc": utc(), "cpu_seconds": process_time() - before,
                                    "tiny": tiny, "parents": rows})


if __name__ == "__main__":
    main()
