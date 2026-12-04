"""Calibrate and score the fixed two-width comparison under both references."""

import argparse
import bisect
import json
import sys
from collections import Counter
from itertools import permutations
from pathlib import Path
from random import Random
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from work.W250.screen import Reference, bigrams
from work.W308.framing import OUT, WIDTHS, csv_panels, dump, evaluate, geometry, load_eye, timestamp
from work.W308.support import completion_count, emit


DRAWS = 399


def rng(arm, case=0):
    return Random(f"W308|{arm}|{case:02}")


def no_doubles(body):
    return all(a != b for a, b in zip(body, body[1:]))


def edge_signature(body):
    return sorted(128 * a + b for a, b in zip(body, body[1:]))


def orientation_signature(body, orientations):
    return sorted(zip(orientations, body))


class TrailReplay:
    """Verify every generated trail by sorting edges, independently of W250."""

    def __init__(self, bodies, masks, runs):
        self.bodies = bodies
        self.fixed = tuple(tuple((i, body[i]) for i in sorted(mask)) for body, mask in zip(bodies, masks))
        self.sections = tuple(
            tuple((lo, hi, body[lo], body[hi - 1], edge_signature(body[lo:hi])) for lo, hi in spans)
            for body, spans in zip(bodies, runs)
        )
        self.full_edges = tuple(map(edge_signature, bodies))

    def verify_fixed(self, packet):
        for body, sample, fixed in zip(self.bodies, packet, self.fixed):
            assert len(body) == len(sample) and no_doubles(sample)
            assert all(sample[i] == value for i, value in fixed)

    def verify(self, packet):
        self.verify_fixed(packet)
        for sample, sections, full_edges in zip(packet, self.sections, self.full_edges):
            assert edge_signature(sample) == full_edges
            for lo, hi, first, last, edges in sections:
                assert sample[lo] == first and sample[hi - 1] == last
                assert edge_signature(sample[lo:hi]) == edges


class HistogramReference:
    def __init__(self, bodies, orientations, masks):
        self.bodies = bodies
        self.orientations = orientations
        self.signature = tuple(map(orientation_signature, bodies, orientations))
        self.groups = tuple(
            tuple(tuple(i for i, value in enumerate(rails) if value == rail and i not in mask)
                  for rail in ("up", "down"))
            for rails, mask in zip(orientations, masks)
        )
        self.proposals = 0
        self.max_proposals = 0

    def draw(self, stream):
        packet = []
        for body, groups in zip(self.bodies, self.groups):
            for attempt in range(1, 10_001):
                sample = list(body)
                for cells in groups:
                    values = [body[i] for i in cells]
                    stream.shuffle(values)
                    for i, value in zip(cells, values):
                        sample[i] = value
                if no_doubles(sample):
                    self.proposals += attempt
                    self.max_proposals = max(attempt, self.max_proposals)
                    packet.append(tuple(sample))
                    break
            else:
                raise RuntimeError("10,000 orientation-histogram proposals exhausted")
        for sample, orientations, signature in zip(packet, self.orientations, self.signature):
            assert orientation_signature(sample, orientations) == signature
        return tuple(packet)


def options_by_panel(width, bounds, runs, starts):
    # The initial hub is one cell before the block, and final hub is six after its closing hub.
    return [
        tuple(pos for pos in starts[panel]
              if any(lo <= pos - 1 and pos + width + 6 < hi for lo, hi in bounds[panel])
              and any(lo <= pos - 1 and pos + width + 6 < hi for lo, hi in runs[panel]))
        for panel in range(len(bounds))
    ]


def plant(case, bounds, runs, starts):
    stream = rng("plant", case)
    width = WIDTHS[case % 2]
    choices = options_by_panel(width, bounds, runs, starts[width])
    groups = stream.sample([i for i, options in enumerate(choices) if options], 4)
    labels = stream.sample(range(83), 2 * width + 20)
    background = [v for v in range(83) if v not in set(labels)]
    targets = (tuple(labels[:width]), tuple(labels[width:2 * width]))
    bodies = [[None] * spans[-1][1] for spans in bounds]
    nominations = []
    for role, panel in enumerate(groups):
        order = targets[role // 2]
        if role % 2:
            order = order[::-1]
        base = 2 * width + role * 5
        hub, a, b, c, d = labels[base:base + 5]
        pos = stream.choice(choices[panel])
        ears = (order + (hub,), (a, b, hub), (c, d, hub))
        gadget = (hub, *ears[0], *ears[1], *ears[2])
        low, high = pos - 1, pos - 1 + len(gadget)
        bodies[panel][low:high] = gadget
        nominations.append((panel, pos, hub, ears, low, high))
    for body in bodies:
        for pos, value in enumerate(body):
            if value is None:
                neighbours = body[max(0, pos - 1):pos] + body[pos + 1:pos + 2]
                body[pos] = stream.choice([v for v in background if v not in neighbours])
        assert no_doubles(body)
    return width, tuple(map(tuple, bodies)), nominations


def verify_plant_support(width, bodies, starts, runs, nominations):
    """Check all four planted legs, within-graph motion and disjointness before grading."""
    audit = []
    for panel, pos, hub, ears, low, high in nominations:
        body = bodies[panel]
        order = ears[0][:-1]
        assert body[pos:pos + width] == order
        lo, hi = next((lo, hi) for lo, hi in runs[panel] if lo <= low < high <= hi)
        prefix = body[lo:pos + 1]
        residual = bigrams(body[lo:hi])
        residual.subtract(bigrams(prefix))
        residual.subtract(bigrams(order))
        count = completion_count(residual, order[-1], body[hi - 1])
        assert count > 0
        suffix = emit(residual, order[-1], body[hi - 1])
        replay = (*prefix[:-1], *order, *suffix[1:])
        assert replay[pos - lo:pos + width - lo] == order
        assert edge_signature(replay) == edge_signature(body[lo:hi])
        legal = 0
        relocations = set()
        for order_of_ears in permutations(range(3)):
            gadget = (hub, *(v for i in order_of_ears for v in ears[i]))
            variant = (*body[:low], *gadget, *body[high:])
            assert edge_signature(variant) == edge_signature(body)
            assert bigrams(variant[lo:hi]) == bigrams(body[lo:hi])
            assert variant[lo] == body[lo] and variant[hi - 1] == body[hi - 1]
            where, = [j for j in range(low, high - width + 1) if variant[j:j + width] == order]
            relocations.add(where)
            legal += where in starts[panel]
        assert relocations == {pos, pos + 3, pos + 6} and legal == 2
        audit.append({"panel": panel, "order": order, "pos": pos, "completions_after_fixed_prefix": count,
                      "six_permutations": 6, "on_grid": legal, "locations": sorted(relocations)})
    assert len({leg["panel"] for leg in audit}) == 4
    for first, second in zip(audit[::2], audit[1::2]):
        assert sorted(first["order"]) == sorted(second["order"]) and first["order"] != second["order"]
    return audit


def draw_scores(bodies, orientations, masks, runs, starts, observed, arm, case, support=None):
    moving = set()
    both_widths = Counter()
    maxima = []
    replay = TrailReplay(bodies, masks, runs)
    is_euler = arm.endswith("-euler")
    reference = Reference(bodies, masks, runs) if is_euler else HistogramReference(bodies, orientations, masks)
    stream = rng(arm, case)
    identities = 0
    allowed = None
    if support is not None and is_euler and not any(row["unresolved"] for row in support.values()):
        allowed = {int(width): {(tuple(key), a, b) for key, a, b, _ in row["certified"]["witnesses"]}
                   for width, row in support.items()}
    for _ in range(DRAWS):
        packet = reference.draw(stream)
        if is_euler:
            replay.verify(packet)
        else:
            replay.verify_fixed(packet)
        identities += packet == bodies
        moving.add(packet)
        maximum, scores, witnesses, _ = evaluate(packet, starts)
        if allowed is not None:
            assert all(witnesses[width].keys() <= allowed[width] for width in WIDTHS)
        both_widths[tuple(scores[width] for width in WIDTHS)] += 1
        maxima.append(maximum)
    inclusive = sum(score >= observed for score in maxima)
    assert inclusive == DRAWS - bisect.bisect_left(sorted(maxima), observed)
    assert inclusive == sum(n for scores, n in both_widths.items() if max(scores) >= observed)
    record = {"samples": DRAWS, "upper_count": inclusive, "tail": (1 + inclusive) / (DRAWS + 1),
              "unique_packets": len(moving), "identities": identities,
              "joint_scores": [[scores, frequency] for scores, frequency in sorted(both_widths.items())],
              "max_varies_from_observed": any(score != observed for score in maxima)}
    if not is_euler:
        record.update(proposals=reference.proposals, max_proposals=reference.max_proposals)
    return record


def grade_packet(bodies, orientations, masks, runs, starts, arm, case, support=None):
    maximum, scores, witnesses, counts = evaluate(bodies, starts)
    directed = draw_scores(bodies, orientations, masks, runs, starts, maximum, f"{arm}-euler", case, support)
    hist = draw_scores(bodies, orientations, masks, runs, starts, maximum, f"{arm}-hist", case)
    return {
        "width_scores": scores, "max": maximum, "distinct_blocks": counts,
        "witnesses": {width: [[key, a, b, [(x, y, bodies[a][x:x + width], bodies[b][y:y + width])
                                          for x, y in positions]]
                              for (key, a, b), positions in sorted(matches.items())]
                      for width, matches in witnesses.items()},
        "euler": directed, "orientation_hist": hist,
        "detected": maximum[0] >= 2 and directed["tail"] <= .05,
        "hist_detected": maximum[0] >= 2 and hist["tail"] <= .05,
    }


def calibrate():
    rows = csv_panels()
    masks, runs, bounds, starts = geometry(rows)
    orientations = tuple(tuple(row["type"] for row in panel[1:]) for panel in rows)
    packets = []
    for case in range(24):
        width, body, nominations = plant(case, bounds, runs, starts)
        audit = verify_plant_support(width, body, starts[width], runs, nominations)
        matched = Reference(body, masks, runs).draw(rng("matched", case))
        TrailReplay(body, masks, runs).verify(matched)
        packets.append((case, width, body, matched, audit))
    support_checked_utc = timestamp()
    rows = []
    for case, width, positive, matched, audit in packets:
        row = {"case": case, "planted_width": width, "support": audit}
        for arm, packet in (("positive", positive), ("matched", matched)):
            row[arm] = grade_packet(packet, orientations, masks, runs, starts, arm, case)
        rows.append(row)
        print(case, width, *(f"{row[arm]['max']} {row[arm]['euler']['tail']:.4f}"
                             for arm in ("positive", "matched")), flush=True)
    detections = {arm: sum(row[arm]["detected"] for row in rows) for arm in ("positive", "matched")}
    return {"support_checked_utc": support_checked_utc, "cases": rows, "detections": detections,
            "calibration_passed": detections["positive"] >= 18 and detections["matched"] <= 2}


def score_eye():
    support = json.loads((OUT / "support_eye.json").read_text(encoding="utf-8"))["widths"]
    calibration = json.loads((OUT / "calibration.json").read_text(encoding="utf-8"))
    bodies, orientations, masks, runs, bounds, starts = load_eye()
    grade = grade_packet(bodies, orientations, masks, runs, starts, "eye", 0, support)
    if not any(row["unresolved"] for row in support.values()):
        allowed = {int(width): {(tuple(key), a, b) for key, a, b, _ in row["certified"]["witnesses"]}
                   for width, row in support.items()}
        for width, rows in grade["witnesses"].items():
            assert {(key, a, b) for key, a, b, _ in rows} <= allowed[width]
    return {"calibration_passed": calibration["calibration_passed"], "geometry": bounds, "starts": starts,
            "eligible_counts": {width: tuple(map(len, groups)) for width, groups in starts.items()}, **grade}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("calibration", "eye"))
    stage = parser.parse_args().stage
    start_utc, start = timestamp(), perf_counter()
    result = {"calibration": calibrate, "eye": score_eye}[stage]()
    result.update(start_utc=start_utc, end_utc=timestamp(), elapsed_seconds=perf_counter() - start)
    dump(stage, result)
    print(stage, result.get("detections", result.get("max")), result["elapsed_seconds"])


if __name__ == "__main__":
    main()
