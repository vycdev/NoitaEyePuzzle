"""Independent follow-up check in Python, using backward messages and slices."""

from collections import Counter, defaultdict
from itertools import product
import json
import math
from pathlib import Path
import sys

from primary_report import read_table

LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
PREFIX = bytes([66] + [v for k in range(12) for v in (k, 41 + k)])
PALETTE = set(range(83))


def packet(stream):
    panels = [stream.read(n) for n in LENGTHS]
    assert all(len(panel) == n for panel, n in zip(panels, LENGTHS))
    assert all(panel[:25] == PREFIX for panel in panels)
    assert all(not any(a == b for a, b in zip(panel, panel[1:])) for panel in panels)
    assert set().union(*(set(panel[1:]) for panel in panels)) == PALETTE
    return panels


def ordinal_repeats(panels):
    suffixes = [panel[25:] for panel in panels]
    longest, abundance = 0, 0
    for width in range(1, max(map(len, suffixes)) // 2 + 1):
        repeat_pairs = 0
        for suffix in suffixes:
            starts = defaultdict(list)
            for start in range(len(suffix) - width + 1):
                word = suffix[start:start + width]
                repeat_pairs += sum(start - prior >= width for prior in starts[word])
                starts[word].append(start)
        if repeat_pairs == 0:
            break
        longest = width
        if 2 <= width <= 4:
            abundance += repeat_pairs
    return longest, abundance


def build_emissions():
    lookup = {}
    for state, previous, observed in product((0, 1), repeat=3):
        mass = {glyph: 1 + 2 * ((glyph >= 41) == state) for glyph in range(83)}
        exemplar = {0: 0, 1: 82}
        excluded = exemplar[previous]
        lookup[state, previous, observed] = (1 + 2 * (observed == state)) / (sum(mass.values()) - mass[excluded])
    return lookup


EMISSION = build_emissions()
RATES = (0.01, 0.1, 0.055)


def panel_log_probabilities(panel):
    word = [int(glyph >= 41) for glyph in panel[24:]]
    backwards = list(zip(word[-2::-1], word[:0:-1]))
    for rate in RATES:
        p0 = p1 = 1.0
        keep = 1 - rate
        for previous, observed in backwards:
            p0, p1 = (
                EMISSION[0, previous, observed] * (keep * p0 + rate * p1),
                EMISSION[1, previous, observed] * (keep * p1 + rate * p0),
            )
        yield math.log((p0 + p1) / 2)


def backward(panels):
    lo, hi, fixed = map(sum, zip(*(panel_log_probabilities(panel) for panel in panels)))
    return max(lo, hi) - fixed + math.log((1 + math.exp(-abs(lo - hi))) / 2)


def rank_round(score):
    return int(math.copysign(math.floor(abs(score) * 1e9 + 0.5), score))


def stored_rank(row, source, tag):
    return tuple(int(row[f"{source}_{tag}_{x}"]) for x in ("greater", "equal", "rank"))


def audit_rank(row, source, metric, actual, controls):
    greater, equal, chosen = stored_rank(row, source, metric)
    assert greater == sum(value > actual for value in controls), (row["arm"], row["index"], source, metric)
    assert equal == sum(value == actual for value in controls)
    assert greater + 1 <= chosen <= greater + equal + 1


def main():
    scores, parents, refs, output = sys.argv[1:]
    rows = read_table(scores)
    parent_counts = 0
    sampled_references = 0
    worst = 0.0
    invariant_width_two = 0
    with open(parents, "rb") as all_parents, open(refs, "rb") as selected:
        for record in rows:
            panels = packet(all_parents)
            score = backward(panels)
            worst = max(worst, abs(score - float(record["forward"])))
            assert rank_round(score) == int(record["rounded"]) or (
                abs(abs(score * 1e9 - int(record["rounded"])) - 0.5) <= 0.01
            )
            pairs = [Counter(zip(panel, panel[1:])) for panel in panels]
            # In any ordering, an edge with a non-anchor source cannot move to
            # the removed head boundary, and any three copies leave at least two.
            guaranteed = False
            for panel in panels:
                anchor = panel[24]
                euler_edges = Counter(zip(panel[24:], panel[25:]))
                guaranteed |= any(count >= (3 if left == anchor else 2) for (left, _), count in euler_edges.items())
            invariant_width_two += guaranteed
            longest, abundance = ordinal_repeats(panels)
            assert (longest, abundance) == (int(record["longest"]), int(record["abundance"]))
            parent_counts += 1
            if int(record["index"]) >= 4:
                continue
            pseudo = record["phase"] == "1" and record["arm"] == "1"
            vectors = []
            for _ in range(199 + pseudo):
                shuffled = packet(selected)
                for before, after, histogram in zip(panels, shuffled, pairs):
                    assert after[-1] == before[-1] and Counter(zip(after, after[1:])) == histogram
                vectors.append((rank_round(backward(shuffled)), *ordinal_repeats(shuffled)))
                sampled_references += 1
            observed = (int(record["rounded"]), longest, abundance)
            for k, metric in enumerate(("in_fiber", "longest", "abundance")):
                references = [row[k] for row in vectors[pseudo:]]
                audit_rank(record, "parent", metric, observed[k], references)
                if pseudo:
                    audit_rank(record, "pseudo", metric, vectors[0][k], references)
        assert not all_parents.read(1) and not selected.read(1)
    assert parent_counts == 2560 and sampled_references == 3188
    assert worst < 1e-10
    info = {
        "parents": parent_counts,
        "saved_surrogates_and_pseudo_parents": sampled_references,
        "independently_verified_frames": 9 * (parent_counts + sampled_references),
        "log_ratio_max_difference": worst,
        "fibers_with_certified_minimum_repeat_width_2": invariant_width_two,
    }
    Path(output).write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    main()
