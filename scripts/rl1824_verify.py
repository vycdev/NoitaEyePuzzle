"""Check the seam counts and exact placement tails by a second calculation."""

import argparse
import csv
import itertools
import json
import time
from fractions import Fraction

from rl1824_layout import CSV, NAMES, RESULTS, ROOT, clock, dump


def receipt(name):
    return json.loads((RESULTS / f"{name}.json").read_text())


def exact_tail(histograms, observed):
    coefficients = [1]
    for counts in histograms:
        new = [0] * (len(coefficients) + len(counts) - 1)
        for b, count in enumerate(counts):
            for a, value in enumerate(coefficients):
                new[a + b] += count * value
        coefficients = new
    return Fraction(sum(coefficients[observed:]), sum(coefficients))


def check_copy(seams, bands, spans, lengths, cutoffs, result, merged):
    all_blocks = []
    for name, segments in spans.items():
        blocks = [[edge] for edge in segments]
        if merged:
            # Merge via pairwise interval intersections instead of a sorted sweep.
            while True:
                pair = next(((i, j) for i, j in itertools.combinations(range(len(blocks)), 2)
                             if any(max(a, c) <= min(b, d)
                                    for (a, b), (c, d) in itertools.product(
                                        blocks[i], blocks[j]))), None)
                if pair is None:
                    break
                i, j = pair
                blocks[i].extend(blocks.pop(j))
        all_blocks.extend((name, block) for block in blocks)
    for radius, hits in enumerate((seams, bands)):
        histogram_list = []
        for name, block in all_blocks:
            endpoints = list(itertools.chain.from_iterable(block))
            base = min(endpoints)
            offsets = [x - base for x in endpoints]
            histogram = [0] * (len(endpoints) + 1)
            for start in range(cutoffs[name], lengths[name] - max(offsets) + 1):
                score = sum(start + offset in hits[name] for offset in offsets)
                histogram[score] += 1
            histogram_list.append(histogram)
        observed = sum(x in hits[name] for name, items in spans.items()
                       for edge in items for x in edge)
        stored = result[str(radius)]
        assert observed == stored["observed"]
        assert exact_tail(histogram_list, observed) == Fraction(stored["exact_p_fraction"])
    return len(all_blocks)


def main(read_only):
    cpu = time.process_time()
    if not read_only:
        clock("verification_before")
    layout = receipt("LAYOUT")["messages"]
    boundaries = receipt("BOUNDARIES")
    result = receipt("STAGE1")
    seams = {name: set() for name in NAMES}
    lengths = dict.fromkeys(NAMES, 0)
    with (ROOT / CSV).open(newline="") as stream:
        for row in csv.DictReader(stream):
            name, index = row["message"], int(row["index"])
            if index:
                lengths[name] += 1
                if index % 26 == 0:
                    seams[name].add(index - 1)
    assert {name: sorted(seams[name]) for name in NAMES} == {
        name: layout[name]["body_seams"] for name in NAMES}
    assert lengths == {name: layout[name]["body_glyphs"] for name in NAMES}
    bands = {name: {x + d for x in cuts for d in (-1, 0, 1)} for name, cuts in seams.items()}
    spans = {name: [] for name in NAMES}
    for row in boundaries["copy"]:
        (left, s, ds), (left2, e, de), (right, t, dt), (right2, f, df) = row["bounds"]
        assert left == left2 and right == right2 and e - s == f - t == row["length"]
        for name, start, end in ((left, s, e), (right, t, f)):
            spans[name].append((start, end))
        for name, cut, distance in row["bounds"]:
            assert distance == min(abs(cut - seam) for seam in seams[name])
    assert check_copy(seams, bands, spans, lengths, result["message_cutoffs"],
                      result["copy"], merged=False) == result["copy_sides"]
    assert check_copy(seams, bands, spans, lengths, result["message_cutoffs"],
                      result["copy_overlap"], merged=True) == result["overlap_components"]
    depths = [row["index"] for row in boundaries["fork"]]
    for radius, residues in enumerate(({0}, {0, 1, 25})):
        counts = [sum((depth + phase + 1) % 26 in residues for depth in depths)
                  for phase in range(26)]
        stored = result["forks"][str(radius)]
        assert stored["observed"] == counts[0]
        assert Fraction(sum(value >= counts[0] for value in counts), len(counts)) == Fraction(
            stored["exact_p_fraction"])
    for group in ("copy", "copy_overlap", "forks"):
        for stat in result[group].values():
            hist = {int(score): count for score, count in stat["mc_histogram"].items()}
            assert sum(hist.values()) == 10_000
            tail = sum(count for score, count in hist.items() if score >= stat["observed"])
            assert tail == stat["mc_exceedances"]
            assert Fraction(stat["mc_p_ratio"]) == Fraction(tail + 1, 10_001)
    verification_cpu = time.process_time() - cpu
    summary = dict(passed=True, seams=34, copy_boundaries=72, opening_forks=5,
                   exact_tails=6, randomization_histograms=6, cpu_seconds=verification_cpu)
    if read_only:
        print(json.dumps(summary))
    else:
        dump("VERIFY.json", summary)
        clock("verification_checkpoint", cpu_seconds=verification_cpu)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--read-only", action="store_true", help="Replay the committed receipts.")
    main(parser.parse_args().read_only)
