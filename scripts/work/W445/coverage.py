"""Audit fitted pair coverage and exact correlated holdout-only controls."""

from collections import Counter
from itertools import product
import json
from math import comb
import random
import time

from ordinal_replay import reservations
from replay import BULK, MARKS, RESULTS, exact_signed_tail, load, pair_sites, replay_sources


def earliest_finish(tape, a, b, opening=24):
    cursor = opening
    accepted = []
    for end, label in enumerate(tape):
        if label not in b:
            continue
        options = [start for start in range(max(cursor, end - 4), end - 1) if tape[start] in a]
        if options:
            accepted.append((options[0], end))
            cursor = end + 1
    assert all(2 <= j - i <= 4 for i, j in accepted)
    return accepted


def longest_chain(tape, a, b, opening=24):
    # dp[end] certifies all intervals finishing strictly before end.
    opt = [0] * (len(tape) + 1)
    for position in range(opening, len(tape)):
        score = opt[position]
        if tape[position] in b:
            score = max([score, *(opt[q] + 1 for q in range(max(opening, position - 4), position - 1)
                                  if tape[q] in a)])
        opt[position + 1] = score
    return opt[-1]


def defect(tapes, roles, opening=24):
    a, b = map(set, roles)
    receipts = []
    for tape in tapes:
        pairs = earliest_finish(tape, a, b, opening)
        assert len(pairs) == longest_chain(tape, a, b, opening)
        total = sum(tag in a or tag in b for tag in tape[opening:])
        receipts.append([total - 2 * len(pairs), len(pairs), total])
    return receipts


def brute_intervals(tape, a, b, opening):
    candidates = [(i, j) for i in range(opening, len(tape)) if tape[i] in a
                  for j in range(i + 2, min(len(tape), i + 5)) if tape[j] in b]

    def enumerate_chains(cursor):
        return max((1 + enumerate_chains(j + 1) for i, j in candidates if i >= cursor), default=0)

    return enumerate_chains(opening)


def tiny_coverage():
    draw = random.Random("20261209:W445:coverage:tiny")
    for _ in range(128):
        tape = [draw.randrange(7) for _ in range(draw.randrange(4, 17))]
        opening = draw.randrange(4)
        roles = ({0, 1, 2}, {3, 4, 5})
        assert defect([tape], roles, opening)[0][1] == brute_intervals(tape, *roles, opening)
    return 128


def fit_defects():
    source = load(BULK / "omission_tapes.json")
    truth = load(BULK / "omission_truth.json")
    result = load(RESULTS / "omission_replay.json")["rows"]
    output = {}
    for ticket, tape in source.items():
        row = result[ticket]
        edition, packet = row["edition"], row["packet"]
        naming = truth["base"]["editions"][edition][packet]["naming"]
        names = {code: name for name, code in naming.items()}
        a = [naming[tag] for tag in MARKS[:3]]
        b = [naming[tag] for tag in MARKS[3:]]
        actual = defect(tape[:6], (a, b))
        oracle = sum(x[0] for x in actual)
        if row["arm"] == "plant":
            assert oracle <= row["damage"][0]
        record = {"arm": row["arm"], "edition": edition, "packet": packet, "profile": row["profile"],
                  "actual_damage": row["damage"], "oracle": actual}
        for method in ("exact", "bounded"):
            fit = row[method]
            residual = defect(tape[:6], fit["roles"])
            record[method] = {"defects": residual, "roles": [[names[label] for label in role] for role in fit["roles"]],
                              "valid": sum(x[0] for x in residual) <= 2 and bool(fit["menu"]),
                              "call": fit["call"], "correct": fit["truth"]}
        output[ticket] = record
    return output


def actual_roles(chart):
    return [chart[tag] for tag in MARKS[:3]], [chart[tag] for tag in MARKS[3:]]


def ordinal_counts(tape, a, b):
    selected = a | b
    marks = [position for position in range(24, len(tape)) if tape[position] in selected]
    f = r = 0
    for i, j in zip(marks[::2], marks[1::2]):
        if 2 <= j - i <= 4:
            f += tape[i] in a and tape[j] in b
            r += tape[i] in b and tape[j] in a
    return f, r


def all_pair_counts(tape, a, b):
    f, r = pair_sites(tape, a, b)
    return len(f), len(r)


def body_call(values):
    numerator, denominator = exact_signed_tail(tuple(f - r for f, r in values))
    return sum(f + r for f, r in values) >= 12 and 20 * numerator <= denominator


def ordinal_call(values):
    successes = sum(f for f, _ in values)
    attempts = sum(f + r for f, r in values)
    tail = sum(comb(attempts, value) for value in range(successes, attempts + 1))
    return attempts >= 5 and 20 * tail <= 2 ** attempts


def group_rates(held, selected, true_roles, sites):
    a, b = map(set, selected)
    truth_union = set(true_roles[0]) | set(true_roles[1])
    fit_union = a | b
    tiles = []
    for source, geom in zip(held, sites):
        second = source[:]
        for first, last, _ in geom:
            second[first], second[last] = source[last], source[first]
        assert Counter(second) == Counter(source) and second[:24] == source[:24]
        pair_values = [all_pair_counts(tape, a, b) for tape in (source, second)]
        ordinal_values = [ordinal_counts(tape, a, b) for tape in (source, second)]
        if fit_union == truth_union:
            assert ordinal_values[0] == ordinal_values[1][::-1]
            # With the true union, ordinal directions only count true partner sites.
            direct_f = sum(source[i] in a and source[j] in b for i, j, _ in geom)
            direct_r = sum(source[i] in b and source[j] in a for i, j, _ in geom)
            assert ordinal_values[0] == (direct_f, direct_r)
        tiles.append([pair_values, ordinal_values])
    results = {}
    for width in (1, 2):
        groups = (len(held) + width - 1) // width
        rules = Counter()
        observed = []
        for flags in product((0, 1), repeat=groups):
            all_pairs = [pair_value[flags[i // width]] for i, (pair_value, _) in enumerate(tiles)]
            ordinal_pairs = [ordinal_value[flags[i // width]] for i, (_, ordinal_value) in enumerate(tiles)]
            one = body_call(all_pairs)
            two = ordinal_call(ordinal_pairs)
            rules["body"] += one
            rules["ordinal"] += two
            observed.append([int(one), int(two)])
        results[width] = {"denominator": 2 ** groups, "calls": rules, "states": observed}
    return results


def paired_holdouts():
    out = {}
    expo_views = load(BULK / "exposure_tapes.json")
    expo = load(BULK / "exposure_truth.json")
    main = load(BULK / "main_truth.json")["editions"]
    reserve = {edition: [root for packet in packets for root in packet["roots"]]
               for edition, packets in main.items()}
    wide = {base: expo_views[ticket] for ticket, (base, profile) in expo["lookup"].items() if profile == "wide"}
    audit = replay_sources(wide, expo["wide"], extra=reserve)
    for ticket, result in load(RESULTS / "exposure_balanced.json")["rows"].items():
        if result["profile"] != "wide" or result["arm"] != "plant":
            continue
        edition, packet = result["edition"], result["packet"]
        chart = expo["wide"]["editions"][edition][packet]["naming"]
        sites = [body["arms"]["plant"]["partner"] for body in audit[edition][packet][6:]]
        arms = group_rates(expo_views[ticket][6:], result["roles"], actual_roles(chart), sites)
        out[ticket] = {"mode": "wide", "edition": edition, "packet": packet, "control": arms}
    ordinal_views = load(BULK / "ordinal_tapes.json")
    ordinal = load(BULK / "ordinal_truth.json")
    plain = {base: ordinal_views[ticket] for ticket, (base, arm, _) in ordinal["lookup"].items() if arm != "cluster"}
    audit = replay_sources(plain, ordinal["base"], extra=reservations())
    for ticket, result in load(RESULTS / "ordinal_replay.json")["rows"].items():
        if result["arm"] != "plant":
            continue
        edition, packet = result["edition"], result["packet"]
        chart = ordinal["base"]["editions"][edition][packet]["naming"]
        sites = [body["arms"]["plant"]["partner"] for body in audit[edition][packet][6:]]
        arms = group_rates(ordinal_views[ticket][6:], result["roles"], actual_roles(chart), sites)
        out[ticket] = {"mode": "nominal", "edition": edition, "packet": packet, "control": arms}
    return out


def main():
    start = time.monotonic()
    tiny = tiny_coverage()
    defects = fit_defects()
    tests = paired_holdouts()
    with (RESULTS / "coverage.json").open("x", encoding="utf-8") as file:
        json.dump({"tiny_cases": tiny, "defects": defects, "dependence": tests}, file,
                  separators=(",", ":"), sort_keys=True)
        file.write("\n")
    print(f"{len(defects)} twin-fit audits, {len(tests)} conditional families, {tiny} tiny checks "
          f"in {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()
