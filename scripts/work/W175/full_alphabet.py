"""Exact shared-alphabet occupancy bounds on the full nine-body packet."""

from itertools import product
import json
import random
import time

import alphabet_bound as smaller
import screen
import source
from euler_controls import draw

WIDTH = screen.WIDTH
TOTAL_CPU = 720
ROUTE_CPU = 120
STATE_CAP = 2_000_000
SEED = screen.SEED + 700
PRIMARY_ANCHOR = screen.PANELS.index("E3")
REPLAY_ANCHOR = screen.PANELS.index("W3")
ORDER = tuple(sorted(range(len(screen.LENGTHS)), key=screen.LENGTHS.__getitem__, reverse=True))


def states_of(masks, width):
    by_rank = [0] * width
    for i, mask in enumerate(sorted(masks)):
        for slot in smaller.indices(mask):
            by_rank[slot] |= 1 << i
    return by_rank, (1 << len(masks)) - 1


def contains_all(allowed, mask):
    supports, viable = allowed
    for slot in smaller.indices(mask):
        viable &= supports[slot]
        if not viable:
            return False
    return True


def subset_route(masks, rotated, width, anchor, target, deadline, order):
    """Choose one common absent-rank subset, pruning incompatible panel supports."""
    checks = [
        states_of(rotated[panel], width) for panel in order if panel != anchor
    ]
    supports = [sector for sector, _ in checks]
    initial = [available for _, available in checks]
    nodes = 0

    def visit(remaining, need, validity):
        nonlocal nodes
        nodes += 1
        if nodes > STATE_CAP or time.process_time() >= deadline:
            raise TimeoutError
        if need == 0:
            return True
        while smaller.count(remaining) >= need:
            bit = remaining & -remaining
            remaining ^= bit
            rank = bit.bit_length() - 1
            keep = []
            for sector, candidates in zip(supports, validity):
                still_available = sector[rank] & candidates
                if not still_available:
                    break
                keep.append(still_available)
            else:
                if visit(remaining, need - 1, keep):
                    return True
        return False

    try:
        for missing in sorted(masks[anchor], key=smaller.count, reverse=True):
            if visit(missing, target, initial):
                return True, nodes
    except TimeoutError:
        return None, min(nodes, STATE_CAP)
    return False, nodes


def maximal_masks(masks, target, deadline):
    from collections import defaultdict

    ranks = defaultdict(list)
    by_size = defaultdict(list)
    for mask in masks:
        by_size[smaller.count(mask)].append(mask)
    kept = set()
    for size, group in sorted(by_size.items(), reverse=True):
        smaller.deadline_check(deadline)
        growth = []
        for mask in group:
            places = list(smaller.indices(mask))
            if places:
                least_populated = min(places, key=lambda bit: len(ranks[bit]))
                if any(mask & superset == mask for superset in ranks[least_populated]):
                    continue
            growth.append(mask)
        kept.update(growth)
        if size > target:
            for mask in growth:
                for slot in smaller.indices(mask):
                    ranks[slot].append(mask)
    return kept


def intersection_route(masks, rotated, width, anchor, target, deadline, order):
    """Build the reachable missing-rank sets after each panel."""
    if target == 0:
        return True, 1
    frontier = {mask for mask in masks[anchor] if smaller.count(mask) >= target}
    states = len(frontier)
    try:
        for panel in order:
            if panel == anchor:
                continue
            if not frontier:
                return False, states
            viable = states_of(rotated[panel], width)
            grown = set()
            candidates = [m for m in rotated[panel] if smaller.count(m) >= target]
            for mask in frontier:
                smaller.deadline_check(deadline)
                if smaller.count(mask) == target:
                    # At this cardinality a retained intersection must be the same subset.
                    if contains_all(viable, mask):
                        grown.add(mask)
                else:
                    for current in candidates:
                        intersection = current & mask
                        if smaller.count(intersection) >= target:
                            grown.add(intersection)
            states += len(grown)
            if states > STATE_CAP:
                raise TimeoutError
            frontier = maximal_masks(grown, target, deadline)
    except TimeoutError:
        return None, min(states, STATE_CAP)
    return bool(frontier), states


def exact_bound(masks, width, upper, global_deadline, anchors, order):
    rotated = [smaller.all_rotations(values, width) for values in masks]
    largest_possible = upper
    checks = []
    remaining_cpu = [ROUTE_CPU, ROUTE_CPU]
    for k in range(upper, -1, -1):
        output = []
        for q, route in enumerate((subset_route, intersection_route)):
            started = time.process_time()
            deadline = min(global_deadline, started + remaining_cpu[q])
            evidence = route(masks, rotated, width, anchors[q], k, deadline, order)
            remaining_cpu[q] -= time.process_time() - started
            output.append(evidence)
        a, b = output
        checks.append({"target_absent_size": k, "subset": a, "intersection": b})
        if a[0] is not None and b[0] is not None:
            assert a[0] == b[0]
            if a[0]:
                return width - largest_possible, width - k, checks
            if largest_possible == k:
                largest_possible -= 1
        if time.process_time() >= global_deadline:
            break
        if max(remaining_cpu) <= 0:
            break
    return width - largest_possible, None, checks


def tiny_exhaustive(deadline):
    rng = random.Random(SEED)
    for i in range(96):
        width = 4 + i % 4
        count = 3 + (i % 7 == 0)
        masks = [
            {smaller.as_mask(rng.sample(range(width), rng.randrange(width + 1)))
             for _ in range(1 + i % 3)}
            for _ in range(count)
        ]
        all_sets = [masks[0], *(smaller.all_rotations(m, width) for m in masks[1:])]
        best = 0
        for combination in product(*all_sets):
            intersection = (1 << width) - 1
            for mask in combination:
                intersection &= mask
            best = max(best, smaller.count(intersection))
        lower, upper, _ = exact_bound(masks, width, width, deadline, (0, 1), tuple(range(count)))
        assert (lower, upper) == (width - best, width - best)
    return 96


def all_missing(raw, glyphs, schedule, sign, weights):
    full = (1 << WIDTH) - 1
    histograms = smaller.rank_histograms(raw, glyphs, schedule, sign, weights)
    return [{full ^ smaller.as_mask(hist) for hist in phases} for phases in histograms]


def positives(menu):
    rng = random.Random(SEED + 1)
    glyphs = screen.SYNTHETIC_GLYPHS
    plain, display = screen.charts(glyphs)
    source_palette = set(screen.precedent.HEAD)
    absent = smaller.as_mask(i for i, char in enumerate(plain) if char not in source_palette)
    assert smaller.count(absent) == WIDTH - 30
    proofs = 0
    for _, steps, sign, weights in menu:
        frames = rng.sample(glyphs, len(screen.PANELS))
        texts = ["".join(rng.choices(screen.precedent.HEAD, k=n)) for n in screen.LENGTHS]
        setting = ("frame", sign, "after")
        raw = [screen.wheel_replay.encode(
            body, frame, setting, glyphs, screen.COMPONENTS, screen.SCREWS, weights, align_to="I"
        ) for body, frame in zip(texts, frames)]
        actual, _ = screen.evaluate(raw, setting, glyphs, steps, weights, align_to="I")
        assert [x.text for x in actual] == texts
        missing = all_missing(raw, glyphs, steps, sign, weights)
        for anchor in (PRIMARY_ANCHOR, REPLAY_ANCHOR):
            initial = display.index(frames[anchor]) - plain.index("I")
            common = smaller.rotated(absent, initial % WIDTH, WIDTH)
            for i, options in enumerate(missing):
                candidates = options if i == anchor else smaller.all_rotations(options, WIDTH)
                assert any(mask & common == common for mask in candidates)
                assert contains_all(states_of(candidates, WIDTH), common)
            proofs += 1
    return {"known_packet_count": 4, "independent_anchor_replays": proofs, "palette_size": 30}


def run():
    start, tick = screen.START(), screen.STOP()
    deadline = time.process_time() + TOTAL_CPU
    note = screen.NOTE.read_bytes().split(b"### Follow-up 10 protocol", 1)[1]
    protocol = note.split(b"\n### ", 1)[0].split(b"\n## ", 1)[0].strip()
    literal = json.loads((screen.RESULTS / "literal.json").read_bytes())
    weighted = json.loads((screen.RESULTS / "weighted_eye.json").read_bytes())
    smaller_receipt = (screen.RESULTS / "alphabet_bound.json").read_bytes()
    triple = json.loads(smaller_receipt)["results"]
    schedule = tuple(weighted["schedule"])
    menu = [(name, tuple(values), sign, weights)
            for name, values, weights in (("notches", literal["gaps"], None),
                                          ("teeth", schedule, source.fine_weights(schedule)))
            for sign in (1, -1)]
    tiny = tiny_exhaustive(deadline)
    planted = positives(menu)
    eyes, _, glyphs, _, inputs = screen.read_inputs()
    histogram_seed, bigram_seed = literal["null_seeds"][0], weighted["null_seeds"][0]
    packets = (
        ("eyes", eyes, None),
        ("histogram", screen.precedent.shuffle_packet(eyes, histogram_seed)[0], histogram_seed),
        ("bigram", draw(eyes, bigram_seed), bigram_seed),
    )
    replays = []
    for kind, raw, seed in packets:
        for name, steps, sign, weights in menu:
            key = {"packet": kind, "schedule": name, "sign": sign, "seed": seed}
            if time.process_time() >= deadline:
                replays.append({**key, "status": "UNKNOWN at total cap"})
                continue
            upper = WIDTH - next(r["longest_triple_minimum"] for r in triple
                                 if (r["packet"], r["replicate"], r["schedule"], r["sign"])
                                 == (kind, 1, name, sign))
            masks = all_missing(raw, glyphs, steps, sign, weights)
            lower, attainable, checks = exact_bound(
                masks, WIDTH, upper, deadline, (PRIMARY_ANCHOR, REPLAY_ANCHOR), ORDER)
            replays.append({**key, "minimum_proved_at_least": lower,
                            "minimum_proved_at_most": attainable, "rows": checks,
                            "status": "exact" if lower == attainable else "UNKNOWN at route cap"})
    record = {
        "command": "python3 -B scripts/work/W175/full_alphabet.py",
        "start": start, "end": screen.START(), "elapsed_seconds": screen.STOP() - tick,
        "protocol": screen.precedent.pin(protocol), "triple_receipt": screen.precedent.pin(smaller_receipt),
        "inputs": inputs, "controls": {"tiny": tiny, **planted},
        "anchors": [screen.PANELS[i] for i in (PRIMARY_ANCHOR, REPLAY_ANCHOR)],
        "caps": {"route_cpu": ROUTE_CPU, "total_cpu": TOTAL_CPU, "route_states": STATE_CAP},
        "results": replays,
    }
    print(json.dumps(screen.precedent.write_json(screen.RESULTS / "full_alphabet.json", record)))


if __name__ == "__main__":
    run()
