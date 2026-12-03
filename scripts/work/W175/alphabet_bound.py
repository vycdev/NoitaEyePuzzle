"""Exact occupancy bounds for uninterrupted clocks with a fixed display chart."""

from collections import Counter
from itertools import combinations, product
import json
import random
import time

import screen
import source
from euler_controls import draw

WIDTH = screen.WIDTH
CAP = 420
SEED = screen.SEED + 600
PALETTES = (30, 54, 70)
LONGEST = tuple(sorted(range(len(screen.LENGTHS)), key=screen.LENGTHS.__getitem__, reverse=True)[:3])


def count(bits):
    return bin(bits).count("1")


def as_mask(values):
    result = 0
    for value in values:
        result |= 1 << value
    return result


def indices(mask):
    while mask:
        value = mask & -mask
        yield value.bit_length() - 1
        mask ^= value


def rotated(bits, offset, width):
    rank_mask = (1 << width) - 1
    return ((bits << offset) | (bits >> (width - offset))) & rank_mask


def all_rotations(patterns, width):
    return {rotated(mask, k, width) for mask in patterns for k in range(width)}


def deadline_check(deadline):
    if time.process_time() >= deadline:
        raise TimeoutError("Alphabet support census exceeded its frozen CPU cap")


def min_union(a, b_rot, width, deadline, c_rot=None):
    if c_rot is None:
        best = width
        for fixed in a:
            deadline_check(deadline)
            best = min(best, min(count(fixed | translated) for translated in b_rot))
        return best
    joint = set()
    for fixed in a:
        deadline_check(deadline)
        joint.update(fixed | translated for translated in b_rot)
    best = width
    for size, fixed in sorted((count(k), k) for k in joint):
        if size >= best:
            break
        deadline_check(deadline)
        best = min(best, min(count(fixed | translated) for translated in c_rot))
    return best


def max_overlap(left, right, width):
    bins = [0] * width
    for a in left:
        for b in right:
            bins[(a - b) % width] += 1
    return max(bins)


def complement_max(a, b, width, deadline, c=None):
    complete = (1 << width) - 1
    holes_a, holes_b = [{mask ^ complete for mask in values} for values in (a, b)]
    best = 0
    if c is None:
        sets_b = [list(indices(p)) for p in holes_b]
        for x in holes_a:
            deadline_check(deadline)
            points = list(indices(x))
            for y in sets_b:
                if min(len(points), len(y)) > best:
                    best = max(best, max_overlap(points, y, width))
        return width - best
    # Anchor body B here. The occupied-rank route anchors body A.
    holes_c = all_rotations({mask ^ complete for mask in c}, width)
    pairs = set()
    for holes in holes_b:
        deadline_check(deadline)
        pairs.update(holes & c_rot for c_rot in holes_c)
    sets_a = [list(indices(p)) for p in holes_a]
    for size, pair in sorted(((count(k), k) for k in pairs), reverse=True):
        if size <= best:
            break
        deadline_check(deadline)
        points = list(indices(pair))
        for x in sets_a:
            if min(size, len(x)) > best:
                best = max(best, max_overlap(points, x, width))
    return width - best


def refine_panel(body, mixed, independently_mixed, shift, physical, width):
    variants = []
    for path, replay in zip(shift, physical):
        ranks = [(c - d) % width for c, d in zip(mixed, path)]
        independent = [(independently_mixed[g] - d) % width for g, d in zip(body, replay)]
        assert ranks == independent
        variants.append(Counter(ranks))
    return variants


def rank_histograms(packet, glyphs, schedule, sign, weights):
    plain, ordered = screen.charts(glyphs)
    independent_plain, physical_display = screen.wheel_replay.components(glyphs, screen.COMPONENTS)
    assert "".join(independent_plain) == plain
    display_rank = {value: i for i, value in enumerate(ordered)}
    replay_rank = {value: i for i, value in enumerate(physical_display)}
    maximum = max(screen.LENGTHS)
    shift = [list(screen.displacements(maximum, p, sign, "after", schedule))
             for p in range(len(schedule))]
    physical = [[r for _, r in screen.wheel_replay.trace(maximum, pos, sign, "after", screen.SCREWS,
                                                        notch_weights=weights)]
                for pos in screen.SCREWS]
    return [
        refine_panel(body, [display_rank[g] for g in body], replay_rank, shift, physical, WIDTH)
        for _, *body in packet
    ]


def measure(packet, glyphs, schedule, sign, weights, deadline):
    histograms = rank_histograms(packet, glyphs, schedule, sign, weights)
    support_sets = [{as_mask(hist) for hist in phases} for phases in histograms]
    rotations = [all_rotations(values, WIDTH) for values in support_sets]
    per_body = [min(len(hist) for hist in phases) for phases in histograms]
    outside = {
        str(k): [min(
            sum(v for v in hist.values()) - sum(sorted(hist.values(), reverse=True)[:k])
            for hist in phases) for phases in histograms] for k in PALETTES
    }
    per_pair = []
    for a, b in combinations(range(len(packet)), 2):
        primary = min_union(support_sets[a], rotations[b], WIDTH, deadline)
        replay = complement_max(support_sets[a], support_sets[b], WIDTH, deadline)
        assert replay == primary
        per_pair.append({"panels": [screen.PANELS[a], screen.PANELS[b]], "minimum": primary})
    a, b, c = LONGEST
    primary = min_union(support_sets[a], rotations[b], WIDTH, deadline, rotations[c])
    replay = complement_max(support_sets[a], support_sets[b], WIDTH, deadline, support_sets[c])
    assert primary == replay
    return {"body_minima": per_body, "minimum_cells_outside_palette": outside, "pairs": per_pair,
            "longest_triple_minimum": primary,
            "strongest_certified_lower_bound": max(primary, max(row["minimum"] for row in per_pair))}


def small_cases(deadline):
    rng = random.Random(SEED)
    for i in range(72):
        width = 4 + i % 5
        choices = [
            [set(rng.sample(range(width), rng.randrange(width + 1))) for _ in range(1 + i % 3)]
            for _ in range(3)
        ]
        a, b, c = [{as_mask(values) for values in rows} for rows in choices]
        pair = min(
            len(x | {(y + offset) % width for y in yy})
            for x, yy, offset in product(*choices[:2], range(width)))
        triple = min(
            len(x | {(y + j) % width for y in yy} | {(z + k) % width for z in zz})
            for x, yy, zz, j, k in product(*choices, range(width), range(width)))
        a_rot, b_rot, c_rot = [all_rotations(v, width) for v in (a, b, c)]
        assert a_rot
        assert pair == min_union(a, b_rot, width, deadline) == complement_max(a, b, width, deadline)
        assert triple == min_union(a, b_rot, width, deadline, c_rot) == complement_max(a, b, width, deadline, c)
    return 72


def planted_samples(menu, deadline):
    rng = random.Random(SEED + 1)
    glyphs = screen.SYNTHETIC_GLYPHS
    receipts = []
    for name, schedule, sign, weights in menu:
        for rep in range(2):
            texts = ["".join(rng.choices(screen.precedent.HEAD, k=length)) for length in screen.LENGTHS]
            frames = rng.sample(glyphs, len(texts))
            setting = ("frame", sign, "before" if rep else "after")
            packet = [screen.wheel_replay.encode(
                text, frame, setting, glyphs, screen.COMPONENTS, screen.SCREWS, weights, align_to="I"
            ) for text, frame in zip(texts, frames)]
            evaluated, _ = screen.evaluate(packet, setting, glyphs, schedule, weights, align_to="I")
            assert [row.text for row in evaluated] == texts
            measured = measure(packet, glyphs, schedule, sign, weights, deadline)
            assert all(len(set(text)) >= v for text, v in zip(texts, measured["body_minima"]))
            assert measured["strongest_certified_lower_bound"] <= 30
            assert not any(measured["minimum_cells_outside_palette"]["30"])
            receipts.append({"schedule": name, "sign": sign, "maximum_proved_lower_bound":
                             measured["strongest_certified_lower_bound"]})
    return receipts


def run():
    start, tick = screen.START(), screen.STOP()
    deadline = time.process_time() + CAP
    note = screen.NOTE.read_bytes().split(b"### Follow-up 8 protocol", 1)[1]
    protocol = note.split(b"\n### ", 1)[0].split(b"\n## ", 1)[0].strip()
    literal = json.loads((screen.RESULTS / "literal.json").read_bytes())
    weighted = json.loads((screen.RESULTS / "weighted_eye.json").read_bytes())
    schedule = tuple(weighted["schedule"])
    menu = [(name, tuple(values), sign, weights)
            for name, values, weights in (("notches", literal["gaps"], None),
                                          ("teeth", schedule, source.fine_weights(schedule)))
            for sign in (1, -1)]
    tiny = small_cases(deadline)
    positives = planted_samples(menu, deadline)
    eyes, panels, glyphs, _, inputs = screen.read_inputs()
    physical = [screen.extract_geometry(screen.precedent.replay.rendered_rows(panel)) for panel in panels]
    assert physical == eyes
    packets = [("eyes", 1, eyes, None)]
    for name, seeds, builder in (
        ("histogram", literal["null_seeds"][:3], lambda packet, seed: screen.precedent.shuffle_packet(packet, seed)[0]),
        ("bigram", weighted["null_seeds"][:3], draw),
    ):
        for index, seed in enumerate(seeds, 1):
            packets.append((name, index, builder(eyes, seed), seed))
    analyses = []
    for kind, replicate, packet, seed in packets:
        for name, values, sign, weights in menu:
            key = {"packet": kind, "replicate": replicate, "seed": seed, "schedule": name, "sign": sign}
            try:
                entry = measure(packet, glyphs, values, sign, weights, deadline)
            except TimeoutError:
                entry = {"status": "UNKNOWN at cap"}
            analyses.append({**key, **entry})
    record = {
        "command": "python3 -B scripts/work/W175/alphabet_bound.py",
        "start": start, "end": screen.START(), "elapsed_seconds": screen.STOP() - tick,
        "protocol": screen.precedent.pin(protocol), "inputs": inputs,
        "cap": CAP, "tiny_exact_control_cases": tiny, "positive_packets": positives,
        "body_pair_menu_size_per_arm": 26 ** 2 * WIDTH, "body_triple_menu_size_per_arm": 26 ** 3 * WIDTH ** 2,
        "body_triple": [screen.PANELS[i] for i in LONGEST], "panels": screen.PANELS, "results": analyses,
    }
    print(json.dumps(screen.precedent.write_json(screen.RESULTS / "alphabet_bound.json", record)))


if __name__ == "__main__":
    run()
