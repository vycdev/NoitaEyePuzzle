"""Certify the historical W114 subtraction for every subset of newly observed cells."""

import argparse
import json
import time
from collections import Counter, defaultdict
from itertools import product

from extend import (
    EXTENDED, HISTORICAL, NEW_POSITIONS, OVERLAP, RESULTS, ROOT, W012, WINDOWS,
    CleanCarriers, direct_types, full_body, induced_bijection, inventory,
    receipt_pair, verse_menu,
)
from independent import DirectCarriers, equal_pairs, no_double


MASKS = range(16)
WIDTHS = tuple(bin(i).count("1") for i in range(256))
POSITIONS = tuple(tuple(range(span.start, span.stop)) for span in EXTENDED)


def exact_old_placement_pools(placements, observed):
    wanted = tuple(defaultdict(list) for _ in WINDOWS)
    for packet in observed:
        for side, window in enumerate(packet[:2]):
            wanted[side].setdefault(equal_pairs(window), [])
    for row in placements:
        stream = direct_types(row.text)
        for pool, span in zip(wanted, WINDOWS):
            key = equal_pairs(stream[span])
            if key in pool:
                pool[key].append(row)
    return wanted


def forbidden_subsets(locations, blocks, types, observed):
    """Different equality bits constrain either one new cell or one pair of new cells."""
    minimal = set()
    for j, pos in enumerate(locations):
        for i in range(j):
            earlier = locations[i]
            if (types[pos] == types[earlier]) != (observed[i] == observed[j]):
                bad = blocks.get(pos, 0) | blocks.get(earlier, 0)
                assert bad  # Existing cells already matched in the independent old scan.
                minimal.add(bad)
    return tuple(sorted(minimal))


def role_masks(row, observed, side):
    stream = direct_types(row.text)
    locations = POSITIONS[side]
    blocks = {pos: 1 << i for i, pos in enumerate(NEW_POSITIONS[side])}
    forbidden = forbidden_subsets(locations, blocks, stream, observed)
    accepted = []
    for subset in MASKS:
        offset = tuple(i for i, pos in enumerate(locations) if blocks.get(pos, 0) & ~subset == 0)
        compatible = induced_bijection(tuple(stream[locations[i]] for i in offset),
                                       tuple(observed[i] for i in offset)) is not None
        assert compatible == all(subset & bad != bad for bad in forbidden)
        if compatible:
            accepted.append(subset)
    return accepted, forbidden


def rebuilt(row, host, span, expected, slots):
    stream = direct_types(full_body(row, host))
    partial = induced_bijection(stream[16 + span.start:16 + span.stop], expected)
    assert partial is not None
    unused = iter(sorted(set(range(len(slots))) - set(partial.values())))
    names = {item: partial[item] if item in partial else next(unused) for item in slots}
    assert len(set(names.values())) == len(slots)
    glyphs = tuple(names[item] for item in stream)
    assert no_double(glyphs) and glyphs[16 + span.start:16 + span.stop] == expected
    return dict(body=full_body(row, host), chart=list(names.values()), glyphs=glyphs)


def census_case(original, fixed, pools, support, direct, alphabet):
    rows, cue = receipt_pair(original["witness"]["copy"], inventory(alphabet))
    assert tuple(map(tuple, fixed["observations"])) == cue
    truth = rows[0].text
    assert truth == fixed["source"]["text"] and direct.feasible(*rows)
    for side, row in enumerate(rows):
        assert len(role_masks(row, cue[2 + side], side)[0]) == len(MASKS)
    choices = tuple([row for row in pool[equal_pairs(glyphs)] if row.text != truth]
                    for pool, glyphs in zip(pools, cue))
    before = 0
    tensor = [0] * 256
    role = ({}, {})
    defects = Counter()
    residual = []
    for left, right in product(*choices):
        if left.text[OVERLAP] == right.text[OVERLAP] or left.overlaps(right):
            continue
        before += 1
        a, b = rows = left, right
        agree = direct.feasible(*rows)
        # The second carrier method also supplies host names for residual certificates.
        hosts = support.pair(a.text, b.text)
        assert agree == (hosts is not None)
        if not agree:
            continue
        for side, row in enumerate(rows):
            if row.text not in role[side]:
                role[side][row.text] = role_masks(row, cue[2 + side], side)
                defects.update((side, WIDTHS[bad]) for bad in role[side][row.text][1])
        a_set, b_set = (by_text[row.text][0] for by_text, row in zip(role, rows))
        for i, j in product(a_set, b_set):
            tensor[i + 16 * j] += 1
        if 15 in a_set and 15 in b_set:
            slots = inventory(alphabet)
            certified = [rebuilt(row, host.text, span, expected, slots) for row, host, span, expected in
                         zip(rows, hosts, EXTENDED, cue[2:])]
            residual.append({"positions": [row.__dict__ for row in rows], "bodies": certified,
                             "different_aligned_letters": [sum(a != b for a, b in zip(left.text[s], right.text[s]))
                                                           for s in (OVERLAP, EXTENDED[1])]})
    assert before == fixed["old_different_core_pairs"]
    assert [tensor[i] for i in (0, 15, 240, 255)] == [fixed["legal_survivors"][name] for name in
                                                      ("old", "left", "right", "both")]
    return {"truth": fixed["source"], "survivors": tensor, "joint_survivor_certificates": residual,
            "independent_role_queries": sum(map(len, role)),
            "contradictory_role_constraints": {f"{side}/{width}": n for (side, width), n in defects.items()}}


def tally(rows):
    total = [sum(row["survivors"][i] for row in rows) for i in range(256)]
    remaining = [sum(row["survivors"][i] > 0 for row in rows) for i in range(256)]
    targets = {}
    for threshold in (75, 95, 99):
        qualifying = [i for i, count in enumerate(total) if count * 100 <= total[0] * (100 - threshold)]
        small = min((WIDTHS[i] for i in qualifying), default=None)
        targets[threshold] = {"minimum_cells": small, "masks": [i for i in qualifying if WIDTHS[i] == small]}
    return {"pooled_survivors": total, "cases_with_survivor": remaining, "targets": targets,
            "independent_subset_role_queries": 16 * sum(row["independent_role_queries"] for row in rows)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    args = parser.parse_args()
    began, clock = W012.utc(), time.perf_counter()
    inputs = {}
    path = HISTORICAL / "clean_false_copies.json"
    historical = json.loads(W012.read_input(path.relative_to(ROOT).as_posix(), inputs))["editions"][args.language]
    fixed_path = RESULTS / f"extension_{args.language}.json"
    fixed = json.loads(W012.read_input(fixed_path.relative_to(ROOT).as_posix(), inputs))["historical"]["cases"]
    placements, alphabet = verse_menu(args.language, W012.CORPORA[args.language], inputs)
    early = [row for row in placements if row.rune <= 25]
    support, direct = CleanCarriers(early), DirectCarriers(early)
    pools = exact_old_placement_pools(placements, [row["observations"] for row in fixed])
    assert len(historical["cases"]) == len(fixed)
    rows = [census_case(prior, result, pools, support, direct, alphabet)
            for prior, result in zip(historical["cases"], fixed)]
    totals = tally(rows)
    report = {"start": began, "finish": W012.utc(), "seconds": time.perf_counter() - clock,
              "inputs": inputs, "new_positions": NEW_POSITIONS, "summary": totals,
              "direct_carrier_checks": dict(direct.scans), "cases": rows}
    result = RESULTS / f"ablation_{args.language}.json"
    result.write_text(json.dumps(report, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(args.language, totals["targets"], direct.scans, report["seconds"], flush=True)


if __name__ == "__main__":
    main()
