"""Vary the mobility of two planted pairs and erase them at the same bigram tables."""

import itertools
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from work.W056 import screen as w056
from work.W250.exact import event_count, labelled_count
from work.W250.screen import (
    BODY_LABELS, FIXED_LABELS, NOMINATED, Reference, bigrams, disjoint_pairs, dump,
    grouped_and_replayed, maximal_runs, rng, run_starts, timestamp, within_panel_sets,
)
from work.W250.replay import physical_starts


LEVELS = (0, 1, 6, 10)


def background(case, masks, runs):
    draw = rng("dose", case)
    longest = tuple(max(spans, key=lambda span: span[1] - span[0]) for spans in runs)
    eligible = [i for i, (lo, hi) in enumerate(longest) if hi - lo >= 26]
    chosen = draw.sample(eligible, 4)
    opening = (66, *draw.sample(range(23), 23))
    carrier = []
    placements = []
    for panel, length in enumerate(w056.LENGTHS):
        body = [*opening, *([None] * (length - len(opening)))]
        detours = ()
        if panel in chosen:
            target, switched = divmod(chosen.index(panel), 2)
            lo, hi = longest[panel]
            start = draw.randrange(lo + 1, hi - 24)
            order = NOMINATED[target][::-1] if switched else NOMINATED[target]
            detours = tuple(draw.sample([v for v in range(24, 77) if v != 66], 20))
            a, b, c = order
            body[start:start + 24] = [a, b, c, b, *detours]
            placements.append({"panel": panel, "run": (lo, hi), "start": start, "order": order,
                               "target": target, "second_leg": bool(switched), "detours": detours})
        fixed = masks[panel] | {pos for lo, hi in runs[panel] for pos in (lo, hi - 1)}
        available = tuple(v for v in BODY_LABELS if v not in detours)
        for i in range(len(opening), length):
            if body[i] is None:
                pool = FIXED_LABELS if i in fixed else available
                following = body[i + 1] if i + 1 < length else None
                body[i] = draw.choice([v for v in pool if v not in (body[i - 1], following)])
        assert w056.no_doubles(body)
        carrier.append(tuple(body))
    return tuple(carrier), placements


def set_level(bodies, placements, level):
    packet = list(bodies)
    for row in placements:
        panel, start = row["panel"], row["start"]
        a, b, c = row["order"]
        slots = tuple(v for i, (d, e) in enumerate(zip(row["detours"][::2], row["detours"][1::2]))
                      for v in (d, b if i < level else e))
        packet[panel] = packet[panel][:start] + (a, b, c, b) + slots + packet[panel][start + 24:]
    return tuple(packet)


def erase(bodies, placements):
    output = list(bodies)
    for row in placements:
        if row["second_leg"]:
            panel, start = row["panel"], row["start"]
            trace = list(bodies[panel])
            trace[start + 2], trace[start + 4] = trace[start + 4], trace[start + 2]
            output[panel] = tuple(trace)
    return tuple(output)


def score(matches):
    return len(matches), bool(disjoint_pairs(matches))


def grade(value, bank):
    count, disjoint = value
    score_with_disjoint = count if disjoint else 0
    ge = sum(other >= count for other, _ in bank)
    ge_disjoint = sum((other if other_disjoint else 0) >= score_with_disjoint
                      for other, other_disjoint in bank)
    tail = (1 + ge) / (1 + len(bank))
    tail_disjoint = (1 + ge_disjoint) / (1 + len(bank))
    return {
        "score": count, "disjoint": disjoint, "primary_tail": tail,
        "compound_tail": tail_disjoint, "primary_detected": disjoint and tail <= .05,
        "compound_detected": disjoint and tail_disjoint <= .05,
    }


def main():
    started = timestamp()
    clock = perf_counter()
    masks, runs = maximal_runs()
    starts = run_starts(runs)
    direct_starts = physical_starts(w056.LENGTHS)
    receipt = []
    for case in range(24):
        carrier, placements = background(case, masks, runs)
        for level in LEVELS:
            bodies = set_level(carrier, placements, level)
            reference = Reference(bodies, masks, runs)
            reference.verify(bodies)
            for row in placements:
                lo, hi = row["run"]
                run = bodies[row["panel"]][lo:hi]
                edges = bigrams(run)
                count = event_count(edges, row["order"], run[0], run[-1])
                exact = labelled_count(edges, run[0], run[-1], verify=True)
                assert Fraction(count, exact) == Fraction(1, level + 1)

            actual = grouped_and_replayed(bodies, starts, direct_starts)
            assert disjoint_pairs(actual)
            observed = {"plant": score(actual)}
            for labels in NOMINATED:
                assert sum(key[0] == labels for key in actual) == 1
            if level > 0:
                erased = erase(bodies, placements)
                reference.verify(erased)
                present = [within_panel_sets(body, positions) for body, positions in zip(erased, starts)]
                assert all(sum(labels in sets for sets in present) == 1 for labels in NOMINATED)
                observed["erased"] = score(grouped_and_replayed(erased, starts, direct_starts))
            uniform = reference.draw(rng(f"dose-null-{level}", case))
            reference.verify(uniform)
            observed["uniform"] = score(grouped_and_replayed(uniform, starts, direct_starts))

            stream = rng(f"dose-reference-{level}", case)
            scores = []
            frequencies = Counter()
            repetitions = Counter()
            for sample_id in range(99):
                sample = reference.draw(stream)
                reference.verify(sample)
                matches = (grouped_and_replayed(sample, starts, direct_starts) if sample_id == 0
                           else w056.scan(sample, {3: starts})[0][3])
                scores.append(score(matches))
                repetitions[sum(any(labels == key[0] for key in matches) for labels in NOMINATED)] += 1
                frequencies[scores[-1]] += 1
            receipt.append({
                "case": case, "level": level, "placements": placements,
                "nominated_reference_frequency": sorted(repetitions.items()),
                "reference_histogram": [(count, disjoint, n) for (count, disjoint), n in
                                        sorted(frequencies.items())],
                "arms": {name: grade(value, scores) for name, value in observed.items()},
            })
    summaries = []
    for level, rule in itertools.product(LEVELS, ("primary", "compound")):
        cases = [row for row in receipt if row["level"] == level]
        detections = {}
        for arm in cases[0]["arms"]:
            detections[arm] = sum(row["arms"][arm][f"{rule}_detected"] for row in cases)
        qualifies = detections["plant"] >= 18 and all(n <= 2 for arm, n in detections.items()
                                                       if arm != "plant")
        summaries.append({
            "level": level, "rule": rule, "detections": detections, "qualifies": qualifies,
            "nominated_inclusive_tail": [1, (level + 1) ** 4],
            "banks_with_both_nominated": sum(dict(row["nominated_reference_frequency"]).get(2, 0)
                                             for row in cases),
        })
    robust = [row for row in summaries if row["level"] >= 6]
    gained = sum((1 if row["rule"] == "compound" else -1) * row["detections"]["plant"]
                 for row in robust)
    material = gained >= 6 and all(all(n <= 2 for arm, n in row["detections"].items() if arm != "plant")
                                   for row in robust if row["rule"] == "compound")
    result = {
        "started_utc": started, "finished_utc": timestamp(), "elapsed_seconds": perf_counter() - clock,
        "summary": summaries, "compound_additional_robust_detections": gained,
        "compound_material_gain": material, "cases": receipt,
    }
    dump("dose.json", result)
    for row in summaries:
        print(row)


if __name__ == "__main__":
    main()
