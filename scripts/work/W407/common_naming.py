"""Necessary common-repertoire tests for all title orders and shared jump corrections."""

import itertools
import json
import time
from bisect import bisect_right
from collections import Counter
from dataclasses import replace
from functools import lru_cache

from bounds import SIZE, plaintext_ranks
from trial import (
    EXCEPTION, LENGTHS, NOTE, RESULT, SAMPLES, TITLES, eye_input, menu, replay, steps, total,
)

WIDTH = 66
CAP = 900
REPEAT_CUTS = (35, 70, 105)


def mask(labels):
    support = 0
    for label in labels:
        support |= 1 << label
    return support


def rotate(support, shift, size):
    shift %= size
    return ((support << shift) | (support >> (size - shift))) & ((1 << size) - 1)


try:
    cardinality = int.bit_count
except AttributeError:
    def cardinality(support):
        return bin(support).count("1")


@lru_cache(maxsize=16384)
def missing_rotations(support, size):
    full = (1 << size) - 1
    missing = full ^ support
    doubled = missing | (missing << size)
    return tuple((doubled >> start) & full for start in range(size))


def fits_pair(a, b, size, width):
    enough = size - width
    full = (1 << size) - 1
    left = full ^ a
    via_union = any(cardinality(a | rotate(b, shift, size)) <= width for shift in range(size))
    via_missing = any(cardinality(left & right) >= enough for right in missing_rotations(b, size))
    assert via_union == via_missing
    return via_union


def fits_triple(a, b, c, size, width):
    enough = size - width
    full = (1 << size) - 1
    left = full ^ a
    b_candidates = [
        covered for shift in range(size) for covered in (a | rotate(b, shift, size),)
        if cardinality(covered) <= width
    ]
    c_candidates = [
        covered for shift in range(size) for covered in (a | rotate(c, shift, size),)
        if cardinality(covered) <= width
    ]
    via_union = any(cardinality(ab | ac) <= width for ab in b_candidates for ac in c_candidates)
    ab_missing = [common for absent in missing_rotations(b, size) for common in (left & absent,)
                  if cardinality(common) >= enough]
    ac_missing = [common for absent in missing_rotations(c, size) for common in (left & absent,)
                  if cardinality(common) >= enough]
    via_missing = any(cardinality(ab & ac) >= enough for ab in ab_missing for ac in ac_missing)
    assert via_union == via_missing
    return via_union


def check(supports, size=SIZE, width=WIDTH):
    # Stable sort keeps residues in their original order when sizes tie.
    ordered = sorted(supports, key=cardinality, reverse=True)
    if cardinality(ordered[0]) > width:
        return "single"
    for a, b in itertools.combinations(ordered[:6], 2):
        if not fits_pair(a, b, size, width):
            return "pair"
    for a, b, c in itertools.combinations(ordered[:4], 3):
        if not fits_triple(a, b, c, size, width):
            return "triple"
    return "survives_bound"


def blocks(rows, cuts):
    block_count = len(cuts) + 1
    supports = [[0] * block_count for _ in range(14)]
    for row in rows:
        for cell, rank in enumerate(row):
            block = bisect_right(cuts, cell)
            cycles, residue = divmod(cell, 14)
            digit = (rank - 223 * cycles) % SIZE
            supports[residue][block] |= 1 << digit
    # Rebuild the same partition using slices for residues and half-open blocks.
    ends = (0, *cuts, max(map(len, rows)))
    alternate = [
        [mask((row[t] - 223 * (t // 14)) % SIZE
              for t in range(r, end, 14) if t >= start
              for row in rows if t < len(row))
         for start, end in zip(ends, ends[1:])]
        for r in range(14)
    ]
    assert supports == alternate
    return supports


def corrected(block_supports, corrections):
    merged = []
    for supports in block_supports:
        combined = 0
        for group, correction in zip(supports, corrections):
            combined |= rotate(group, -correction, SIZE)
        merged.append(combined)
    return merged


def literal_corrections(offer, cuts):
    moves = steps(offer.order)
    change = total(offer.title)
    output = [0]
    for cut in cuts:
        output.append((output[-1] + change - moves[(cut - 1) % 14]) % SIZE)
    return output


def supplied_rows(text, offer, cuts, corrections, start, renamed):
    ordinary = replay.phases(offer.order, offer.title, None, False, max(LENGTHS))
    return [
        tuple((((7 * rank + 19) if renamed else rank) + ordinary[t]
               + corrections[bisect_right(cuts, t)] + start) % SIZE
              for t, rank in enumerate(row))
        for row in text
    ]


def brute_compatible(supports, size, width):
    all_allowed = [mask(subset) for subset in itertools.combinations(range(size), width)]
    return any(all(any(rotate(support, shift, size) & allowed == rotate(support, shift, size)
                       for shift in range(size)) for support in supports)
               for allowed in all_allowed)


def controls():
    literal = 0
    alternate = 0
    fixed_cuts = {"regular": (), "one-shot": (35,), "early-33": (34,),
                  "late-35": (36,), "repeat-35": REPEAT_CUTS}
    for passage in SAMPLES.values():
        text = plaintext_ranks(passage)
        for offer in menu()[:5]:
            cuts = fixed_cuts[offer.name]
            plans = [(cuts, literal_corrections(offer, cuts), "literal")]
            if offer.name == "repeat-35":
                plans.extend((cuts, (0, a, a + b, 2 * a + b), "alternate")
                             for a, b in ((8, 41), (63, 1), (12, 8), (24, 24)))
            if offer.name == "one-shot":
                plans.extend(((cut,), (0, advance), "alternate")
                             for cut, advance in ((8, 21), (58, 1), (134, 73)))
            for order in (TITLES, TITLES[5:] + TITLES[:5]):
                current = replace(offer, order=order)
                for start, renamed in itertools.product((0, 17), (False, True)):
                    for cut_points, correction, tag in plans:
                        if tag == "literal":
                            correction = literal_corrections(current, cut_points)
                        rows = supplied_rows(text, current, cut_points, correction, start, renamed)
                        support = corrected(blocks(rows, cut_points), correction)
                        phase = replay.phases(order, offer.title, None, False, max(LENGTHS))
                        for residue, label_set in enumerate(support):
                            wanted = mask(((((7 * rank + 19) if renamed else rank) + start)
                                           + phase[residue]) % SIZE
                                          for row in text for rank in row[residue::14])
                            assert label_set == wanted
                        assert check(support) == "survives_bound"
                        if tag == "literal":
                            literal += 1
                        else:
                            alternate += 1

    assert check([mask(range(67))] + [0] * 13) == "single"
    full = (1 << SIZE) - 1
    pair = [full ^ mask(range(17)), full ^ mask([*range(16), 22])]
    assert check(pair + [0] * 12) == "pair"
    triplet = [mask((0, gap)) for gap in (1, 2, 4)]
    assert check(triplet + [0], 9, 3) == "triple"
    finite = 0
    for size, width in ((5, 3), (7, 4), (9, 3)):
        base = [mask((0, *pair))
                for pair in itertools.combinations(range(1, size), 2)]
        for a, b, c in itertools.combinations_with_replacement(base[:8], 3):
            assert fits_pair(a, b, size, width) == brute_compatible((a, b), size, width)
            assert fits_triple(a, b, c, size, width) == brute_compatible((a, b, c), size, width)
            finite += 1
    return {"literal_positive_packets": literal, "alternate_positive_packets": alternate,
            "negative_controls": 3, "tiny_pair_and_triple_cases": finite}


def run_menu(rows, start):
    cut_counts = {str(cut): Counter() for cut in range(1, max(map(len, rows)))}
    interrupted_literal = Counter()
    recurrent = Counter()
    recurrent_literal = Counter()
    regular = check(corrected(blocks(rows, ()), (0,)))
    normal_move = steps(TITLES)
    exception = total(EXCEPTION)
    literal_pairs = {((exception - a) % SIZE, (exception - b) % SIZE)
                     for i, a in enumerate(normal_move) for j, b in enumerate(normal_move) if i != j}
    literal_singles = {pair[0] for pair in literal_pairs}
    try:
        for cut_str, counts in cut_counts.items():
            cut = int(cut_str)
            grouped = blocks(rows, (cut,))
            for advance in range(SIZE):
                if time.process_time() - start >= CAP:
                    raise TimeoutError
                category = check(corrected(grouped, (0, advance)))
                counts[category] += 1
                if cut == 35 and advance in literal_singles:
                    interrupted_literal[category] += 1
        grouped = blocks(rows, REPEAT_CUTS)
        for a, b in itertools.product(range(SIZE), repeat=2):
            if time.process_time() - start >= CAP:
                raise TimeoutError
            category = check(corrected(grouped, (0, a, a + b, 2 * a + b)))
            recurrent[category] += 1
            if (a, b) in literal_pairs:
                recurrent_literal[category] += 1
    except TimeoutError:
        status = "capped"
    else:
        assert all(sum(counts.values()) == SIZE for counts in cut_counts.values())
        assert sum(recurrent.values()) == SIZE * SIZE
        assert sum(recurrent_literal.values()) == len(literal_pairs)
        assert sum(interrupted_literal.values()) == len(literal_singles)
        status = "exhausted"
    return {
        "status": status, "regular": regular, "single_by_cut": cut_counts,
        "single_literal_title_at_35": interrupted_literal, "repeated": recurrent,
        "repeated_literal_title": recurrent_literal,
    }


def main():
    started = time.monotonic()
    start_cpu = time.process_time()
    assert "Follow-up 3 as fixed before running" in NOTE.read_text(encoding="utf-8")
    positive = controls()
    pretarget = time.monotonic() - started
    wires, labels, _ = eye_input()
    ranks = {label: rank for rank, label in enumerate(labels)}
    rows = tuple(tuple(ranks[label] for label in wire[2:]) for wire in wires.values())
    report = run_menu(rows, start_cpu)
    summed_cuts = sum(report["single_by_cut"].values(), Counter())
    report.update({
        "single_all_cuts": summed_cuts, "positive_and_negative_controls": positive,
        "pretarget_seconds": pretarget, "seconds": time.monotonic() - started,
        "process_seconds": time.process_time() - start_cpu,
    })
    (RESULT / "common_naming.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in report.items() if key != "single_by_cut"}))


if __name__ == "__main__":
    main()
