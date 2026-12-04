"""Count alphabet capacity with no plaintext rank naming or choice of set."""

import json
import random
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

import replay
from trial import RESULTS, Panel, glyph_rows, identity, load_inputs, protocol_hash, toy_geometry
from walks import ARMS, SIGNS, Arm, observations, physical_plan, stream_plan, walks


SIZES = (30, 66, 75)


def build_forward_lookup(modulus):
    results = {}
    for shift in range(-24, 25):
        labels = [None] * modulus
        for plain in range(modulus):
            labels[(plain + shift) % modulus] = plain
        results[shift] = tuple(labels)
    return results


FORWARD = build_forward_lookup(83)


def hist_subtract(cells, words, signs, modulus=83):
    counts = [0] * modulus
    own, feedback = signs
    for lane, tick, past, c in cells:
        p = (c - own * words[lane][tick] - feedback * words[1 - lane][past]) % modulus
        counts[p] += 1
    return counts


def hist_forward(cells, words, signs):
    counts = [0] * 83
    own, feedback = signs
    for lane, tick, past, c in cells:
        shift = own * words[lane][tick] + feedback * words[1 - lane][past]
        counts[FORWARD[shift][c]] += 1
    return counts


def sorted_floors(counts, sizes):
    ordered = sorted(counts)
    return tuple(sum(ordered[:len(ordered) - size]) for size in sizes)


def level_floors(counts, sizes):
    """Count layers by their width without choosing any eligible ranks."""
    levels = Counter(counts)
    alive, low = len(counts) - levels.pop(0, 0), 0
    bounds = [0] * len(sizes)
    for high, leaving in sorted(levels.items()):
        gap = high - low
        for i, size in enumerate(sizes):
            bounds[i] += gap * max(alive - size, 0)
        alive -= leaving
        low = high
    assert alive == 0
    return tuple(bounds)


class Coverage:
    def __init__(self):
        self.minimum_used = 83
        self.maximum_used = 0
        self.minimum_exceptions = [10**9] * len(SIZES)
        self.whole_eligible = [0] * len(SIZES)

    def add(self, histogram):
        used = sum(c > 0 for c in histogram)
        self.minimum_used = min(used, self.minimum_used)
        self.maximum_used = max(used, self.maximum_used)
        bounds = sorted_floors(histogram, SIZES)
        assert bounds == level_floors(histogram, SIZES)
        for index, value in enumerate(bounds):
            self.minimum_exceptions[index] = min(self.minimum_exceptions[index], value)
            self.whole_eligible[index] += value == 0

    def receipt(self):
        return {"support": [self.minimum_used, self.maximum_used],
                "minimum_exceptions": self.minimum_exceptions, "whole_eligible": self.whole_eligible}


def controls():
    rng = random.Random(217005)
    for _ in range(96):
        histogram = [rng.randrange(10) for _ in range(rng.randrange(2, 11))]
        sizes = tuple(range(1, len(histogram) + 1))
        brute = tuple(min(sum(c for j, c in enumerate(histogram) if j not in chosen)
                          for chosen in combinations(range(len(histogram)), size)) for size in sizes)
        assert brute == sorted_floors(histogram, sizes) == level_floors(histogram, sizes)
    positive = []
    for arm, signs in ((Arm("short", False, "paired", False, "row", True), (1, -1)),
                       (Arm("full", True, "serial", True, "body", False), (-1, 1))):
        ranks = sorted(rng.sample(range(83), 30))
        variants = tuple(walks(word) for word in arm.words)
        words = tuple(rng.choice(options) for options in variants)
        total = [0] * 83
        for widths in ((3, 26, 19, 26, 37), (1, 26, 22, 27, 38), (5, 25, 26, 26, 35)):
            rows, coords = toy_geometry(widths)
            physical = replay.rebuild(rows, coords)
            sites = tuple(tri.site for tri in physical[1:])
            panel = Panel("plant", (), sites, physical)
            plan = stream_plan(panel, arm)
            assert plan == physical_plan(panel, arm)
            source = ranks + rng.choices(ranks, k=len(plan) - len(ranks))
            c = []
            for p, (lane, tick, driver, preceding) in zip(source, plan):
                feed_rank = 0 if preceding is None else c[preceding]
                own, other = words[lane], words[driver]
                shift = signs[0] * own[tick % len(own)] + signs[1] * other[feed_rank % len(other)]
                c.append((p + shift) % 83)
            chart = tuple(range(16, 99))
            chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
            frame = (117, 66) if arm.indicator else (117,)
            raw = (*frame, *(chart[rank] for rank in c))
            filled = replay.rebuild(glyph_rows(rows, coords, raw), coords)
            assert tuple(tri.value for tri in filled) == raw
            physical_steps = physical_plan(Panel("plant", raw, sites, filled), arm)
            from_rows = observations(raw, physical_steps, arm.words, arm.schedule.drop_raw, chart_rank)
            from_sites = observations(raw, plan, arm.words, arm.schedule.drop_raw, chart_rank)
            histogram = hist_forward(from_rows, words, signs)
            assert histogram == hist_subtract(from_sites, words, signs) == [source.count(i) for i in range(83)]
            total = [a + b for a, b in zip(total, histogram)]
        assert sorted_floors(total, (29, 30))[0] > 0
        assert sorted_floors(total, (29, 30))[1] == 0
        positive.append({"arm": arm.label, "signs": signs, "support": len(ranks), "body_count": 3})
    return positive


def main():
    start = perf_counter()
    positives = controls()
    panels, chart = load_inputs()
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    receipts = []
    checks = 0
    for arm in ARMS:
        drop = arm.schedule.drop_raw
        by_panel = []
        for panel in panels:
            geom = observations(panel.raw, physical_plan(panel, arm), arm.words, drop, chart_rank)
            csv = observations(panel.raw, stream_plan(panel, arm), arm.words, drop, chart_rank)
            assert geom == csv
            by_panel.append((geom, csv))
        variants = tuple(walks(word) for word in arm.words)
        for signs in SIGNS:
            whole = Coverage()
            local = [Coverage() for _ in panels]
            for words in product(*variants):
                packet = [0] * 83
                for tally, (geom, csv) in zip(local, by_panel):
                    reverse = hist_subtract(csv, words, signs)
                    forward = hist_forward(geom, words, signs)
                    assert reverse == forward
                    tally.add(forward)
                    packet = [a + b for a, b in zip(packet, forward)]
                    checks += 1
                whole.add(packet)
            receipts.append({"arm": arm.label, "signs": signs, "settings": len(variants[0]) * len(variants[1]),
                             "packet": whole.receipt(),
                             "bodies": {p.name: scope.receipt() for p, scope in zip(panels, local)}})
    payload = {"protocol_sha256": protocol_hash(
                   "### Follow-up 5 — Remove the prose inventory's rank assignments"),
               "files": [identity(Path(__file__))], "scope": receipts, "set_sizes": SIZES,
               "histogram_checks": checks, "synthetic_histograms": 96, "supplied_packets": positives}
    target = RESULTS / "palette.json"
    target.write_text(json.dumps(payload, separators=(",", ":")) + "\n")
    print(json.dumps({"wall_seconds": perf_counter() - start, "histogram_checks": checks,
                      "packet_minima": [min(row["packet"]["minimum_exceptions"][i] for row in receipts)
                                        for i in range(len(SIZES))]}))


if __name__ == "__main__":
    main()
