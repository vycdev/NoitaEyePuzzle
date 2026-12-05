"""Grade and independently replay the supplied-topic indicators."""

import csv
import heapq
import json
from collections import defaultdict
from fractions import Fraction
from itertools import chain, product
from math import exp, fsum, log, log1p, prod

from diagnostic_report import coverage_data
from geometry import NAMES, PROTECTED, WORK
from replay import (ALL, CHARTS, LABELS, LIKELIHOODS, PACKET_SIZE, RATES, RESULTS, SUFFIX_LENGTHS, chart_of,
                    contrast, literal_emissions, midpoint, rng_for, split_packet, ticket_tables, validate_packet, wilson)


STRIDES = (0, 16, 4, 4, 1)
NAMES_OF_REVEALS = ("none", "true_16", "true_4", "noisy_4", "all")
ARMS = ("fixed", "independent", "shared")
EXAMPLES = WORK / "indicators_examples.bin"


def replant(heads, entry):
    phase, c, law, i = (int(entry[k]) for k in ("phase", "true_chart", "law", "index"))
    rng = rng_for(405120541, 3 * c + law, phase, i)
    noisy_rng = rng_for(405120542, 3 * c + law, phase, i)
    ticket = ticket_tables(chart_of(LABELS, c))
    for attempts in range(1, 1025):
        fixed = rng.choose(2) if law == 2 else 2
        panels, topics, assignments = [], [], []
        for head, width in zip(heads, SUFFIX_LENGTHS):
            which = rng.choose(2) if law == 1 else fixed
            assignments.append(which)
            row, states = bytearray(head), bytearray()
            state = rng.choose(2)
            for k in range(width):
                if k and rng.choose(200) < (2, 20, 11)[which]:
                    state ^= 1
                states.append(state)
                distribution = ticket[state][row[-1]]
                row.append(distribution[rng.choose(len(distribution))])
            panels.append(bytes(row))
            topics.append(bytes(states))
        if set(chain.from_iterable(panel[1:] for panel in panels)) == ALL:
            assert attempts == int(entry["attempts"]) and "".join(map(str, assignments)) == entry["assignment"]
            noisy = tuple(bytes(2 if k % 4 else s ^ (noisy_rng.choose(20) < 3) for k, s in enumerate(r)) for r in topics)
            return tuple(panels), tuple(topics), noisy
    raise AssertionError("Independent indicator generation capped")


def read_example(handle):
    packet = split_packet(handle.read(PACKET_SIZE))
    topics = split_packet(handle.read(sum(SUFFIX_LENGTHS)), SUFFIX_LENGTHS)
    noisy = split_packet(handle.read(sum(SUFFIX_LENGTHS)), SUFFIX_LENGTHS)
    return packet, topics, noisy


def backward(data, classes, profile):
    zero, one = literal_emissions(classes)
    panels, topic, noisy = data
    stride = STRIDES[profile]
    error = .15 if profile == 3 else 0.
    row_scores = []
    for j, panel in enumerate(panels):
        label = noisy[j] if profile == 3 else topic[j]
        e = []
        for i, (p, g) in enumerate(zip(panel[PROTECTED - 1:], panel[PROTECTED:])):
            a, b = zero[p][g], one[p][g]
            if stride and i % stride == 0:
                observed = label[i]
                a *= 1 - error if observed == 0 else error
                b *= 1 - error if observed == 1 else error
            e.append((a, b))
        per_rate = []
        for switch in RATES:
            a = b = 1.
            for wa, wb in reversed(e):
                a, b = wa * (a * (1 - switch) + b * switch), wb * (a * switch + b * (1 - switch))
            per_rate.append(log((a + b) / 2))
        row_scores.append((*per_rate, midpoint(*per_rate[:2])))
    return tuple(map(fsum, zip(*row_scores)))


def count_only(states):
    scores = []
    for row in states:
        switches = sum(a != b for a, b in zip(row, row[1:]))
        stays = len(row) - 1 - switches
        rate = [switches * log(q) + stays * log1p(-q) for q in RATES]
        scores.append((*rate, midpoint(*rate[:2])))
    return tuple(map(fsum, zip(*scores)))


def toy():
    classes = (0, 1, 1, 1)
    report_sites = (0, 2)
    epsilon = Fraction(3, 20)
    glyph = (1, 2, 0, 3)
    before = (3, *glyph[:-1])
    checks = 0
    for q in map(Fraction, (".01", ".10", ".055")):
        sum_joint = Fraction()
        marginal = Fraction()
        for states in product((0, 1), repeat=len(glyph)):
            likelihood = Fraction(1, 2)
            for state, prev, target in zip(states, before, glyph):
                w = tuple(3 if g == state else 1 for g in classes)
                likelihood *= Fraction(w[target], sum(w) - w[prev])
            likelihood *= prod(q if a != b else 1 - q for a, b in zip(states, states[1:]))
            marginal += likelihood
            for observed in product((0, 1), repeat=len(report_sites)):
                factors = prod((1 - epsilon) if states[k] == label else epsilon for k, label in zip(report_sites, observed))
                sum_joint += factors * likelihood
                checks += 1
        assert sum_joint == marginal
    return checks


def measure(row, data, normal):
    panels, states, noisy = data
    c = int(row["true_chart"])
    error_1 = error_2 = 0.
    n_noisy, n_flips = 0, 0
    for state, labels in zip(states, noisy):
        assert len(state) == len(labels) and set(state) <= {0, 1}
        for i, (state_value, label) in enumerate(zip(state, labels)):
            if i % 4 == 0:
                assert label in (0, 1)
                n_noisy += 1
                n_flips += int(label != state_value)
            else:
                assert label == 2
    for d in range(5):
        raw = ordered_values(row, d)
        independent = backward(data, chart_of(LABELS, c), d)
        error_1 = max(error_1, *(abs(a - b) for a, b in zip(raw, independent)))
        if d == 4:
            derived = count_only(states)
            exact = contrast(raw, normal)
            rebuilt = contrast(derived, normal)
            error_2 = max(abs(a - b) for a, b in zip(exact, rebuilt))
    assert max(error_1, error_2) <= 1e-9
    return error_1, error_2, n_noisy, n_flips


def ordered_values(row, profile):
    return tuple(float(row[f"{profile}_{key}"]) for key in LIKELIHOODS)


def comparison(raw, cover):
    a, b = contrast(raw, cover)
    peak = max(raw)
    x, y, fx, ind = (exp(p - peak) for p in raw)
    value = log((x + y) / (cover[0] + cover[1]) / max(fx / cover[2], ind / cover[3]))
    return min(a, b), value


def load(path, heads, normal):
    cohorts = defaultdict(list)
    err_ratio = e0 = e1 = 0.
    checked = noisy = flips = 0
    with path.open(newline="") as handle, EXAMPLES.open("rb") as examples:
        for ordinal, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            phase, c, law, i = (int(row[k]) for k in ("phase", "true_chart", "law", "index"))
            cell = cohorts[phase, c, law]
            assert i == len(cell)
            parts = [comparison(ordered_values(row, d), normal[c]) for d in range(5)]
            err_ratio = max(err_ratio, *(abs(a - b) for a, b in parts))
            cell.append((ordinal, tuple(a for a, _ in parts), tuple(b for _, b in parts), row["assignment"]))
            if i < 8 or int(row["attempts"]) > 1:
                data = read_example(examples)
                assert data == replant(heads, row)
                validate_packet(data[0], heads)
                a, b, j, k = measure(row, data, normal[c])
                e0, e1 = max(e0, a), max(e1, b)
                noisy += j
                flips += k
                checked += 1
        assert not examples.read(1)
    assert len(cohorts) == 15 and err_ratio <= 1e-9
    for (phase, _, _), cell in cohorts.items():
        assert len(cell) == (4096 if phase == 8 else 2048)
    return cohorts, {"backward": e0, "full_indicator_switch_count": e1, "replayed": checked,
                     "observed_noisy_indicators_on_replayed_parents": noisy, "indicator_flips_on_replayed_parents": flips,
                     "max_alternate_ratio_difference": err_ratio, "exact_toy_terms": toy()}


def grade(cohorts):
    thresholds, owners, fresh = {}, set(), {}
    for c in range(3):
        for d in range(5):
            per_null = []
            check = []
            for law in range(2):
                cell = cohorts[8, c, law]
                cutoff, own = sorted((rec[1][d], rec[0]) for rec in cell)[4055]
                second = heapq.nlargest(41, (rec[2][d] for rec in cell))[-1]
                assert abs(cutoff - second) <= 1e-9
                owners.add(own)
                per_null.append(cutoff)
                check.append(second)
            thresholds[CHARTS[c], NAMES_OF_REVEALS[d]] = max(per_null)
            for arm, name in enumerate(ARMS):
                cell = cohorts[9, c, arm]
                calls = [r[1][d] > max(per_null) for r in cell]
                assert calls == [r[2][d] > max(check) for r in cell]
                hits = sum(calls)
                fresh[CHARTS[c], name, NAMES_OF_REVEALS[d]] = {"calls": hits, "n": len(cell), "wilson95": wilson(hits, len(cell))}
    qualifies = {name: all(fresh[c, "shared", name]["calls"] >= 1120
                           and all(fresh[c, law, name]["calls"] <= 40 for law in ARMS[:2]) for c in CHARTS)
                 for name in NAMES_OF_REVEALS}
    missing_cost = qualifies["all"] and all(fresh[c, "shared", "all"]["calls"] - fresh[c, "shared", "none"]["calls"] >= 410
                                            for c in CHARTS)
    noise_retains = qualifies["noisy_4"] and all(abs(fresh[c, "shared", "noisy_4"]["calls"]
                                                    - fresh[c, "shared", "true_4"]["calls"]) <= 204 for c in CHARTS)
    return thresholds, owners, fresh, qualifies, missing_cost, noise_retains


def main():
    heads = split_packet((WORK / "head.bin").read_bytes(), (PROTECTED,) * len(NAMES))
    normal, _, coverage_error = coverage_data(heads)
    path = WORK / "indicators.tsv"
    cohorts, audit = load(path, heads, normal)
    thresholds, owners, fresh, qualifies, heavy_loss, noise = grade(cohorts)
    with path.open(newline="") as handle:
        for ordinal, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            if ordinal in owners:
                again = replant(heads, row)
                validate_packet(again[0], heads)
                a, b, _, _ = measure(row, again, normal[int(row["true_chart"])])
                audit["backward"] = max(audit["backward"], a)
                audit["full_indicator_switch_count"] = max(audit["full_indicator_switch_count"], b)
    audit.update({"coverage_error": coverage_error, "cutoff_replays": len(owners)})
    chart_result = {"_".join(k): v for k, v in fresh.items()}
    report = {"thresholds": {"_".join(k): v for k, v in thresholds.items()}, "fresh": chart_result,
              "qualifies": qualifies, "meaningful_cost_missing_indicators": heavy_loss, "noisy_retention": noise,
              "revealed_per_packet": {name: sum((n + d - 1) // d for n in SUFFIX_LENGTHS) if d else 0
                                      for name, d in zip(NAMES_OF_REVEALS, STRIDES)},
              "audit": audit, "generated_packets": sum(map(len, cohorts.values()))}
    (RESULTS / "indicators.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"qualifies": qualifies, "missing_cost": heavy_loss, "noise_retains": noise,
                      "shared_calls": {k: v["calls"] for k, v in chart_result.items() if "_shared_" in k}, "audit": audit}, indent=2))


if __name__ == "__main__":
    main()
