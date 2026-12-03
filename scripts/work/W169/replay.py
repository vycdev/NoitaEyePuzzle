"""Independently replay geometry, supported charts, selector, and both nulls."""
import argparse
import itertools
import json
import random
import re
import subprocess
import sys
import time
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W169"
CATEGORIES = ("horizontal", "vertical", "center")
CHOICES = list(itertools.product(CATEGORIES, (1, -1)))
MISSING = Fraction(-2)
HELD = {"E4", "W4", "E5"}
sys.path.insert(0, str(ROOT / "scripts"))


@dataclass(frozen=True)
class Leg:
    body: str
    begin: int
    end: int


@dataclass(frozen=True)
class Site:
    row: str
    legs: tuple
    cuts: tuple
    split: str
    shifts: tuple

    @property
    def absolute(self):
        return tuple(leg.begin + cut for leg, cut in zip(self.legs, self.cuts))

    @property
    def key(self):
        return self.row, *self.cuts


def independent_inputs():
    from work.W086.replay import physical_panels

    raw = physical_panels()
    tapes, physical = {}, {}
    for name, cells in raw.items():
        key = name[0].upper() + name[-1]
        tapes[key] = tuple(cell[3] for cell in cells[1:])
        physical[key] = tuple(cell[0] for cell in cells[1:])
    atlas = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
    passages = {}
    for line in atlas.read_text().splitlines():
        if line.startswith("| P") and "[" in line:
            fields = line.split("|")
            legs = tuple(Leg(body, int(low), int(high))
                         for body, low, high in re.findall(r"([EW]\d) \[(\d+),(\d+)\)", fields[2]))
            if len(legs) == 2:
                passages[fields[1].strip()] = legs
    assert len(passages) == 18
    return tapes, physical, passages


def on_same_band(left, right):
    bounds = [(0, 23), (24, 47), (48, float("inf"))]
    return any(lo <= left <= hi and lo <= right <= hi for lo, hi in bounds)


def sites_at(physical, passages, width=6, tolerance=1, split_override=None):
    rows = []
    for row, legs in passages.items():
        seam_candidates = []
        for leg in legs:
            pairs = physical[leg.body]
            seam_candidates.append([
                i - leg.begin for i in range(leg.begin + width, leg.end - width + 1)
                if i and pairs[i] != pairs[i - 1]
            ])
        split = ("train", "crossed", "held")[sum(leg.body in HELD for leg in legs)]
        if split_override is not None:
            split = split_override[row]
        for x, y in itertools.product(*seam_candidates):
            if abs(x - y) > tolerance:
                continue
            eligible = []
            for leg, cut in zip(legs, (x, y)):
                pairs = physical[leg.body]
                i = leg.begin + cut
                eligible.append({
                    j - i for j in range(leg.begin + width, leg.end - width + 1)
                    if pairs[j] == pairs[i] and on_same_band(len(pairs) - i, len(pairs) - j)
                })
            rows.append(Site(row, legs, (x, y), split,
                             tuple(sorted(eligible[0] & eligible[1]))))
    return rows


def seam_components(sites):
    nodes = [set(zip((leg.body for leg in site.legs), site.absolute)) for site in sites]
    memberships = []
    unseen = set(range(len(sites)))
    while unseen:
        members = {min(unseen)}
        while True:
            neighbors = {j for j in unseen if any(nodes[j] & nodes[i] for i in members)}
            new = members | neighbors
            if members == new:
                break
            members = new
        unseen.difference_update(members)
        memberships.append(members)
    # The streaming reference appends the most recently encountered member's group.
    return [
        (tuple(sorted(members)), tuple(d for d in sites[min(members)].shifts
                                     if all(d in sites[i].shifts for i in members)))
        for members in sorted(memberships, key=max)
    ]


def window_context(tapes, site, width, offset=0):
    left, right = (tapes[leg.body][leg.begin:leg.end] for leg in site.legs)
    x, y = (cut + offset for cut in site.cuts)
    flank_ranges = (range(x - width, x), range(x, x + width),
                    range(y - width, y), range(y, y + width))
    masked = set(itertools.chain(*flank_ranges))
    outside = tuple((left[i], right[i]) for i in range(len(left)) if i not in masked)
    flanks = tuple(tuple(tape[i] for i in indices) for tape, indices in
                   zip((left, left, right, right), flank_ranges))
    return outside, flanks, left, right


def edges_outside(outside, support=2):
    return {a: b for a, b in set(outside)
            if outside.count((a, b)) >= support
            and all((a == c) == (b == d) for c, d in outside)}


def role_of(label):
    first = divmod(label, 25)[0]
    return "center" if first == 0 else "horizontal" if first % 2 == 0 else "vertical"


def direct_roles(flanks, chart):
    reverse = dict(zip(chart.values(), chart))
    mapped = [[mapping[key] for key in values if key in mapping]
              for values, mapping in zip(flanks, (chart, chart, reverse, reverse))]
    if not all(mapped):
        return None, list(map(len, mapped))
    roles = [list(map(role_of, glyphs)) for glyphs in mapped]
    return tuple(sum(Fraction(values.count(category), len(values)) * (-1 if i % 2 == 0 else 1)
                     for i, values in enumerate(roles)) / 2 for category in CATEGORIES), list(map(len, mapped))


def row_contrasts(sites, scores, split):
    rows = {}
    for site, scores_here in zip(sites, scores):
        if site.split == split and scores_here is not None:
            rows.setdefault(site.row, []).append(scores_here)
    return {row: tuple(sum(items) / len(items) for items in zip(*settings))
            for row, settings in rows.items()}


def winner(rows):
    if not rows:
        return None, ()
    means = tuple(sum(col) / len(rows) for col in zip(*rows.values()))
    ranked = [(sign * means[CATEGORIES.index(category)], -i)
              for i, (category, sign) in enumerate(CHOICES)]
    return CHOICES[-max(ranked)[1]], means


def held_stat(rows, choice):
    if len(rows) < 2 or choice is None:
        return MISSING
    category, sign = choice
    values = [sign * scores[CATEGORIES.index(category)] for scores in rows.values()]
    values.remove(max(values))
    return max(values)


def refit(sites, scores):
    chosen, _ = winner(row_contrasts(sites, scores, "train"))
    return held_stat(row_contrasts(sites, scores, "held"), chosen)


def order_tables(sites, cached):
    domains = {site.legs[1].body: set() for site in sites}
    for site, (_, _, chart, _) in zip(sites, cached):
        domains[site.legs[1].body].update(chart.values())
    return {body: sorted(domains[body]) for body in sorted(domains)}


def arrow_contrasts(sites, cached, orderings):
    scores = []
    for site, (flanks, left, chart, _) in zip(sites, cached):
        q = orderings[site.legs[1].body]
        output = {}
        for count in set(left.count(source) for source in chart):
            members = sorted(source for source in chart if left.count(source) == count)
            images = {chart[source] for source in members}
            output.update(zip(members, (glyph for glyph in q if glyph in images)))
        scores.append(direct_roles(flanks, output)[0])
    return scores


def verify_null(scores, obs, receipt):
    tally = Counter(map(str, scores))
    tail = sum(score >= obs for score in scores)
    assert tally == receipt["histogram"]
    assert receipt["tail"] == [tail + 1, len(scores) + 1]


def verify_case(tapes, physical, passages, report, seeds, split_override=None):
    all_sites = sites_at(physical, passages, split_override=split_override)
    sites = [s for s in all_sites if s.split != "crossed"]
    assert list(map(list, (s.key for s in all_sites if s.split == "crossed"))) == report["crossed_settings"]
    assert [s.key for s in sites] == [
        (item["row"], *item["cuts_local"]) for item in report["settings"]
    ]
    blocks = seam_components(sites)
    actual_blocks = [
        {"settings": sorted(list(sites[i].key) for i in group), "shifts": list(menu)}
        for group, menu in blocks
    ]
    assert actual_blocks == report["components"]
    cached = []
    for site, saved in zip(sites, report["settings"]):
        outside, flanks, left, _ = window_context(tapes, site, 6)
        chart = edges_outside(outside)
        score, counts = direct_roles(flanks, chart)
        assert tuple(saved["cuts_body"]) == site.absolute
        assert tuple(saved["individual_shifts"]) == site.shifts
        assert {int(a): b for a, b in saved["supported_arrows"].items()} == chart
        assert saved["scored_counts"] == counts
        assert saved["contrasts"] == (list(map(str, score)) if score is not None else None)
        cached.append((flanks, left, chart, score))
    observed = [score for _, _, _, score in cached]
    training = row_contrasts(sites, observed, "train")
    choice, means = winner(training)
    held = row_contrasts(sites, observed, "held")
    statistic = held_stat(held, choice)
    assert (list(choice) if choice is not None else None) == report["selection"]
    assert list(map(str, means)) == report["training_means"]
    assert str(statistic) == report["observed"]
    assert {row: list(map(str, values)) for row, values in training.items()} == report["training_rows"]
    assert {row: list(map(str, values)) for row, values in held.items()} == report["held_rows"]

    pool = {}
    for group, menu in blocks:
        for i in group:
            for d in menu:
                outside, flanks, _, _ = window_context(tapes, sites[i], 6, d)
                pool[i, d] = direct_roles(flanks, edges_outside(outside))[0]

    rng = random.Random(seeds[0])
    shifted = []
    for _ in range(399):
        scores = [None] * len(sites)
        for group, menu in blocks:
            shift = rng.choice(menu)
            for i in group:
                scores[i] = pool[i, shift]
        shifted.append(refit(sites, scores))
    verify_null(shifted, statistic, report["nulls"]["displacement"])

    rng = random.Random(seeds[1])
    targets = order_tables(sites, cached)
    randomized = []
    for _ in range(399):
        priorities = {body: labels.copy() for body, labels in targets.items()}
        for order in priorities.values():
            rng.shuffle(order)
        randomized.append(refit(sites, arrow_contrasts(sites, cached, priorities)))
    verify_null(randomized, statistic, report["nulls"]["arrows"])
    assert report["call"] == (statistic > 0
                              and sum(s >= statistic for s in shifted) <= 19
                              and sum(s >= statistic for s in randomized) <= 19)
    return len(sites)


def replay_eye():
    tapes, physical, passages = independent_inputs()
    report = json.loads((OUT / "eye.json").read_text())
    for name, pairs in physical.items():
        starts = [i for i in range(len(pairs)) if i == 0 or pairs[i - 1] != pairs[i]]
        intervals = list(zip(starts, starts[1:] + [len(pairs)]))
        assert report["physical"][name] == {"length": len(pairs), "seams": starts[1:],
                                            "pairs": [list(pair) for pair in intervals]}
    seal = json.loads((OUT / "training_seal.json").read_text())
    assert seal["selection"] == report["selection"] and seal["means"] == report["training_means"]
    assert seal["training_rows"] == report["training_rows"]
    count = verify_case(tapes, physical, passages, report, (20261203169201, 20261203169202))
    return {"bodies": len(tapes), "glyphs": sum(map(len, tapes.values())) + len(tapes),
            "eyes": 3 * (sum(map(len, tapes.values())) + len(tapes)),
            "seams": sum(len(item["seams"]) for item in report["physical"].values()),
            "settings": count, "null_draws": 798}


def replay_calibration():
    from seam_transfer import calibration_packets

    receipt = json.loads((OUT / "calibration.json").read_text())
    positive, false, count = 0, 0, 0
    for report, (expected, with_role, without_role, passages) in zip(receipt["cases"], calibration_packets()):
        i = report["case"]
        declared = {p.name: (Leg(p.left, p.a, p.a + p.length), Leg(p.right, p.b, p.b + p.length))
                    for p in passages}
        splits = {p.name: p.split for p in passages}
        physical = {k: tuple(pair for pair, (a, b) in enumerate(v.pairs) for _ in range(a, b))
                    for k, v in with_role.items()}
        positive += report["yes"]["call"] and report["yes"]["selection"] == [CATEGORIES[expected[0]], expected[1]]
        false += report["no"]["call"]
        for shift, (bodies, label) in enumerate(((with_role, "yes"), (without_role, "no"))):
            tapes = {name: v.labels for name, v in bodies.items()}
            base = 20261203169300 + 4 * i + 2 * shift
            count += verify_case(tapes, physical, declared, report[label], (base, base + 1), splits)
        assert all(Counter(with_role[k].labels) == Counter(without_role[k].labels) for k in with_role)
    assert (positive, false) == (receipt["positives"], receipt["false_calls"])
    return {"packets": 32, "settings": count, "null_draws": 32 * 798,
            "positive": positive, "false": false}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calibration", action="store_true")
    args = parser.parse_args()
    start = time.perf_counter()
    report = {"eye": replay_eye()}
    if args.calibration:
        report["calibration"] = replay_calibration()
    report["seconds"] = time.perf_counter() - start
    report["finished_utc"] = subprocess.check_output(
        ["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()
    (OUT / "replay.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report)


if __name__ == "__main__":
    main()
