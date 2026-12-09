"""Exact source-conditional exposure probabilities without fitting any role labels."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import accumulate, combinations, product
import json
import random
import time

from replay import BULK, MARKS, RESULTS, load, pair_sites, words_from_public_book


FROZEN_SPLIT = (6, 7, 8)
THRESHOLDS = (("ordinal_five", 0, 5), ("pairs_twelve", 0, 12), ("upper_hits_twelve", 1, 12))
BRANCHES = ((0, 7), (1, 1), (2, 1), (3, 1))


def eligible_words(lengths, opening):
    starts = list(accumulate((0, *lengths)))
    eligible = [start >= opening and 5 <= width <= 9 for start, width in zip(starts, lengths)]
    return starts, eligible


def integer_exposure(lengths, cap, opening=24):
    starts, eligible = eligible_words(lengths, opening)
    pending = sum(eligible)
    denominator = 10 ** pending
    active = Counter({(0, 0, -1000): 1})
    complete = Counter()
    for i, width in enumerate(lengths):
        if eligible[i]:
            decisions = BRANCHES
            pending -= 1
        else:
            decisions = ((0, 1),)
        following = Counter()
        for (marks, extra, prior), weight in active.items():
            for gap, chance in decisions:
                planted = int(gap != 0)
                emitted = starts[i + 1] + 4 * (marks + planted)
                if emitted > cap:
                    complete[marks, extra] += weight * chance * 10 ** pending
                    continue
                actual_distance = starts[i] + width - gap - prior + 1
                nearby = int(planted and 2 <= actual_distance <= 4)
                last = starts[i + 1] if planted else prior
                # A later candidate is at least two letters into its word.
                if starts[i + 1] - last > 1:
                    last = -1000
                following[marks + planted, extra + nearby, last] += weight * chance
        active = following
    for (marks, extra, _), weight in active.items():
        complete[marks, extra] += weight
    assert sum(complete.values()) == denominator
    return complete, denominator


def rational_exposure(lengths, cap, opening=24):
    ends = [0]
    for size in lengths:
        ends.append(ends[-1] + size)

    @lru_cache(maxsize=None)
    def remaining(index, count, previous):
        if index == len(lengths):
            return {(0, 0): Fraction(1)}
        word = lengths[index]
        start = ends[index]
        allow = start >= opening and word in range(5, 10)
        result = Counter()
        for selection in range(4 if allow else 1):
            probability = Fraction(7 if selection == 0 else 1, 10) if allow else Fraction(1)
            use = int(selection != 0)
            if ends[index + 1] + 4 * (count + use) > cap:
                result[0, 0] += probability
                continue
            if use:
                candidate_start = ends[index + 1] - selection
                can_hit = int(previous is not None and candidate_start + 1 - previous in range(2, 5))
                tail = remaining(index + 1, count + 1, ends[index + 1])
            else:
                can_hit = 0
                tail = remaining(index + 1, count, previous)
            for (marks, extra), weight in tail.items():
                result[marks + use, extra + can_hit] += probability * weight
        return dict(result)

    return remaining(0, 0, None)


def brute_exposure(lengths, cap, opening):
    starts, eligible = eligible_words(lengths, opening)
    e = sum(eligible)
    frequencies = Counter()
    for values in product(range(4), repeat=e):
        weight = 7 ** values.count(0)
        index = 0
        partners = []
        for word, allow in enumerate(eligible):
            if allow:
                gap = values[index]
                index += 1
            else:
                gap = 0
            before = len(partners)
            if starts[word + 1] + 4 * (before + bool(gap)) > cap:
                break
            if gap:
                partners.append((starts[word + 1] - gap, starts[word + 1]))
        reverse = sum(2 <= next_a + 1 - old_b <= 4
                      for (_, old_b), (next_a, _) in zip(partners, partners[1:]))
        frequencies[len(partners), reverse] += weight
    return frequencies, 10 ** e


def tiny_fixtures():
    draw = random.Random("20261209:W445:power:tiny")
    for number in range(100):
        lengths = [draw.randrange(1, 11) for _ in range(draw.randrange(1, 8))]
        cap = draw.randrange(sum(lengths) + 10)
        opening = draw.randrange(6)
        weights, denominator = integer_exposure(lengths, cap, opening)
        rational = rational_exposure(lengths, cap, opening)
        assert rational == {key: Fraction(n, denominator) for key, n in weights.items()}
        assert (weights, denominator) == brute_exposure(lengths, cap, opening)
    return 100


def scalar(distribution, include_possible):
    weights, denominator = distribution
    output = Counter()
    for (marks, extra), weight in weights.items():
        output[marks + (extra if include_possible else 0)] += weight
    return output, denominator


def combine(margins):
    combined = Counter({0: 1})
    denominator = 1
    for distribution, raw_total in margins:
        denominator *= raw_total
        advanced = Counter()
        for n, n_weight in combined.items():
            for m, m_weight in distribution.items():
                advanced[n + m] += n_weight * m_weight
        combined = advanced
    assert sum(combined.values()) == denominator
    return combined, denominator


def tail(weights, denominator, floor):
    return Fraction(sum(weight for n, weight in weights.items() if n >= floor), denominator)


def pass_count_tail(probabilities, cutoff):
    weights = [1]
    total = 1
    for prob in probabilities:
        new = [0] * (len(weights) + 1)
        for k, weight in enumerate(weights):
            new[k] += weight * (prob.denominator - prob.numerator)
            new[k + 1] += weight * prob.numerator
        total *= prob.denominator
        weights = new
    assert sum(weights) == total
    return Fraction(sum(weights[cutoff:]), total)


def full_visibility(serial):
    distribution, denominator = combine(serial)
    total = Fraction(0)
    for count, weight in distribution.items():
        if count < 3:
            continue
        single = Fraction(3 ** count - 3 * 2 ** count + 3, 3 ** count)
        total += Fraction(weight, denominator) * single ** 2
    return total


def layout_probabilities(packet_summaries, heldout):
    parts = {key: [] for key, _, _ in THRESHOLDS}
    for packet in packet_summaries:
        marked, mark_total = combine([packet[pos][0] for pos in heldout])
        upper, upper_total = combine([packet[pos][1] for pos in heldout])
        for key, index, cutoff in THRESHOLDS:
            weights, denominator = (upper, upper_total) if index else (marked, mark_total)
            parts[key].append(tail(weights, denominator, cutoff))
    return parts


def describe(probabilities, visibility=None):
    average = sum(probabilities, Fraction(0)) / len(probabilities)
    pass_prob = pass_count_tail(probabilities, 18)
    result = {
        "mean": float(average), "mean_exact": str(average),
        "chance_18_of_24": float(pass_prob), "chance_18_of_24_exact": str(pass_prob),
        "case_probabilities": [float(x) for x in probabilities],
    }
    if visibility is not None:
        result["joint_visibility"] = float(sum((a * b for a, b in zip(probabilities, visibility)), Fraction(0))
                                           / len(probabilities))
    return result


def source_cohort(stage):
    views = load(BULK / f"{stage}_tapes.json")
    truth = load(BULK / f"{stage}_truth.json")
    if stage == "main":
        return truth, views
    base = truth["base"]
    return base, {earlier: views[ticket] for ticket, (earlier, arm, _) in truth["lookup"].items() if arm != "cluster"}


def verify_realized(tape, plan, lengths, weights, roles):
    ends = [0, *accumulate(lengths)]
    events = [(ends[index + 1] - gap, ends[index + 1]) for index, gap, _, _ in plan["marks"]]
    prior_possible = sum(2 <= next_a + 1 - prior_b <= 4 for (_, prior_b), (next_a, _) in zip(events, events[1:]))
    f, r = pair_sites(tape, *roles)
    assert len(f) == len(events) and len(r) <= prior_possible
    assert (len(events), prior_possible) in weights


def main():
    start = time.monotonic()
    tiny = tiny_fixtures()
    outcomes = {}
    counts = Counter()
    for stage in ("main", "ordinal"):
        truth, views = source_cohort(stage)
        plant_keys = {(edition, packet): ticket for ticket, (edition, packet, arm) in truth["lookup"].items()
                      if arm == "plant"}
        for edition, packets in truth["editions"].items():
            words = words_from_public_book(edition)[0]
            for multiplier in ((4, 5, 6, 8) if stage == "main" else (4,)):
                summaries = []
                for i, packet in enumerate(packets):
                    chart = packet["naming"]
                    roles = ([chart[tag] for tag in MARKS[:3]], [chart[tag] for tag in MARKS[3:]])
                    plant = views[plant_keys[edition, i]]
                    result = []
                    for index, ((rune, lo, hi), nominal, plan) in enumerate(zip(packet["roots"], truth["caps"], packet["bodies"])):
                        cap = nominal * multiplier // 4
                        lengths = [len(word) for word in words[rune][lo:hi]]
                        weights, den = integer_exposure(lengths, cap)
                        if multiplier == 4 or index in (0, 3, 6):
                            rational = rational_exposure(lengths, cap)
                            assert rational == {key: Fraction(n, den) for key, n in weights.items()}
                            counts["rational_replays"] += 1
                        if multiplier == 4:
                            verify_realized(plant[index], plan, lengths, weights, roles)
                            counts["realized_tapes"] += 1
                        counts["body_distributions"] += 1
                        result.append((scalar((weights, den), False), scalar((weights, den), True)))
                    summaries.append(result)
                visibility = [full_visibility([packet[pos][0] for pos in range(9) if pos not in FROZEN_SPLIT])
                              for packet in summaries]
                prescribed = layout_probabilities(summaries, FROZEN_SPLIT)
                data = {"prescribed": {key: describe(values, visibility) for key, values in prescribed.items()}}
                if multiplier == 4:
                    menu = {}
                    exact = defaultdict(dict)
                    for heldout in combinations(range(9), 3):
                        probabilities = layout_probabilities(summaries, heldout)
                        row = {}
                        for key, values in probabilities.items():
                            average = sum(values, Fraction(0)) / 24
                            chance = pass_count_tail(values, 18)
                            row[key] = [float(average), float(chance)]
                            exact[key][heldout] = (chance, average)
                        menu[",".join(map(str, heldout))] = row
                    data["menu"] = menu
                    data["optimal"] = {}
                    for key, records in exact.items():
                        optimum = max(records.values())
                        winners = [heldout for heldout, value in records.items() if value == optimum]
                        data["optimal"][key] = {"splits": winners, "chance": float(optimum[0]),
                                                 "mean": float(optimum[1])}
                outcomes[f"{stage}:{edition}:{multiplier}/4"] = data
    with (RESULTS / "power.json").open("x", encoding="utf-8") as file:
        json.dump({"tiny_exhaustions": tiny, "counts": counts, "rows": outcomes}, file,
                  separators=(",", ":"), sort_keys=True)
        file.write("\n")
    print(f"{dict(counts)}, {tiny} tiny exhaustions in {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()
