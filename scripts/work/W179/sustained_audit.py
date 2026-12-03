"""Recount the synthetic five-transition nominees directly from emitted glyphs."""

import json
from fractions import Fraction
from itertools import combinations, product
from time import perf_counter

from audit import AXES, GROUPS, first_splits, intervals, mask_from_values
from screen import LENGTHS, OUT, dump
from sustained import ARMS, LOW_ARMS, carrier_packet


def direct(packet, masks):
    bodies = [row[:n].tolist() for row, n in zip(packet, LENGTHS)]
    bits = mask_from_values(bodies)
    depths = first_splits(bodies)
    cuts = [max(value for pair, value in depths.items() if i in pair)
            for i in range(len(bodies))]
    result = []
    for (a, b), group in product(AXES, GROUPS):
        joint = [[bool(v & (1 << a) and v & (1 << b)) for v in row] for row in bits]
        residual, trials = Fraction(), 0
        for i in group:
            retained = [t for t in range(cuts[i] + 1, len(bits[i]))
                        if t not in masks[i] and t - 1 not in masks[i]]
            first = sum(bool(bits[i][t] & (1 << a)) for t in retained)
            second = sum(bool(bits[i][t] & (1 << b)) for t in retained)
            both = sum(joint[i][t] for t in retained)
            residual += both - Fraction(first * second, len(retained))
            trials += len(retained)
        details = []
        for k in range(1, 9):
            opportunity = []
            for i, j in combinations(group, 2):
                position = depths[i, j] + k
                needed = range(position - 2, position + 4)
                if all(t < min(len(bodies[i]), len(bodies[j]))
                       and t not in masks[i] and t not in masks[j] for t in needed):
                    opportunity.append((i, j, position))
            concordance = [sum(joint[i][position + offset] == joint[j][position + offset]
                               for i, j, position in opportunity) for offset in range(-1, 4)]
            details.append((concordance, len(opportunity)))
        result.append((residual / trials, details))
    return result[::2], result[1::2]


def contrast(counts, n):
    if not n:
        return Fraction(2)
    return Fraction(sum(counts[1:4]), 3 * n) - Fraction(counts[0] + counts[4], 2 * n)


def shape(counts):
    return all(center < flank for center in counts[1:4] for flank in (counts[0], counts[4]))


def independent_case(packet1, packet2, masks):
    train_and_held = [direct(packet, masks) for packet in (packet1, packet2)]
    train, first_held = train_and_held[0]
    later_held = train_and_held[1][1]
    p, k = min(product(range(3), range(8)), key=lambda index: contrast(*train[index[0]][1][index[1]]))
    train_counts, train_n = train[p][1][k]
    count1, n1 = first_held[p][1][k]
    count2, n2 = later_held[p][1][k]
    pooled = [a + b for a, b in zip(count1, count2)]
    held_contrast = contrast(pooled, n1 + n2)
    passed = (shape(train_counts) and contrast(train_counts, train_n) < 0 and train[p][0] > 0
              and shape(pooled) and held_contrast < 0 and first_held[p][0] + later_held[p][0] > 0)
    return [p, k + 1], passed, held_contrast


def main():
    start = perf_counter()
    masks = intervals()
    details = {}
    for filename, arms, low in (("sustained_batched.json", ARMS, False),
                                 ("sustained_low_rate.json", LOW_ARMS, True)):
        data = json.loads((OUT / filename).read_text())
        checked = 0
        for case, (pair, lag) in enumerate(product(AXES, range(1, 9))):
            for index, name in enumerate(arms):
                row = data["rows"][name][case]
                if row["cap"]:
                    continue
                packets = [carrier_packet(case, index, block, pair, lag, low)[0]
                           for block in (0, 1)]
                nominee, passed, statistic = independent_case(*packets, masks)
                assert nominee == row["pulse_nominee"]
                assert passed == row["pulse_pre_tail"]
                assert statistic == Fraction(row["pulse_held_contrast"])
                assert (AXES[nominee[0]] == pair and nominee[1] == lag) == row["pulse_exact"]
                assert (passed and max(row["pulse_p"]) <= .05) == row["pulse_full_pass"]
                checked += 1
        details[filename] = {"cohorts": checked, "carrier_packets": checked * 2}
    report = {"replay": details, "seconds": perf_counter() - start}
    dump("sustained_audit.json", report)
    print(json.dumps(report))


if __name__ == "__main__":
    main()
