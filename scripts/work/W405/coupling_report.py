"""Verify W405 partial-rate controls and their exact power ceiling."""

import csv
import heapq
import json
from collections import defaultdict
from itertools import chain, product
from math import exp, fsum, log, log1p

from coverage_replay import chart_coverage, uniform_coverage
from diagnostic_report import columns, log_metrics
from geometry import NAMES, PROTECTED, WORK
from replay import (ALL, CHARTS, LABELS, PACKET_SIZE, RESULTS, SUFFIX_LENGTHS, backward_scores, chart_of,
                    midpoint, rng_for, split_packet, ticket_tables, validate_packet, wilson)


EPS = (.10, .25, .35, .40)
ARMS = (".10", ".25", ".35", ".40", "shared", "fixed_slow", "fixed_fast")


def mixture_log(a, b, q):
    a += log1p(-q)
    b += log(q)
    return max(a, b) + log1p(exp(-abs(a - b)))


def partial(panel, epsilon):
    lo = fsum(mixture_log(a, b, epsilon) for a, b in panel)
    hi = fsum(mixture_log(b, a, epsilon) for a, b in panel)
    return midpoint(lo, hi)


def partial_direct(panel, epsilon):
    relative = [(exp(a - max(a, b)), exp(b - max(a, b))) for a, b in panel]
    branch = [1., 1.]
    for a, b in relative:
        branch[0] *= (1 - epsilon) * a + epsilon * b
        branch[1] *= epsilon * a + (1 - epsilon) * b
    return fsum(max(a, b) for a, b in panel) + log(fsum(branch) / 2)


def enumerate_assignments(panel, e):
    terms = []
    count = len(panel)
    for assignment in product((0, 1), repeat=count):
        ones = sum(assignment)
        q = (e ** ones * (1 - e) ** (count - ones) + e ** (count - ones) * (1 - e) ** ones) / 2
        terms.append(fsum(row[a] for row, a in zip(panel, assignment)) + log(q))
    peak = max(terms)
    return peak + log(fsum(exp(v - peak) for v in terms))


def replant(heads, geometry):
    chart, arm, phase, index = (int(geometry[k]) for k in ("true_chart", "law", "phase", "index"))
    rng = rng_for(405120531, 7 * chart + arm, phase, index)
    choices = ticket_tables(chart_of(LABELS, chart))
    for attempt in range(1, 1025):
        parent = rng.choose(2) if arm < 5 else arm - 5
        assignments = []
        panels = []
        for head, width in zip(heads, SUFFIX_LENGTHS):
            rate = parent
            if arm < 4 and rng.choose(20) < (2, 5, 7, 8)[arm]:
                rate = 1 - rate
            assignments.append(rate)
            row = bytearray(head)
            state = rng.choose(2)
            for i in range(width):
                if i and rng.choose(200) < (2, 20)[rate]:
                    state = 1 - state
                ticket = choices[state][row[-1]]
                row.append(ticket[rng.choose(len(ticket))])
            panels.append(bytes(row))
        if set(chain.from_iterable(row[1:] for row in panels)) == ALL:
            assert attempt == int(geometry["attempts"]) and parent == int(geometry["parent"])
            assert "".join(map(str, assignments)) == geometry["assignments"]
            return tuple(panels)
    raise AssertionError("Independent replay capped")


def normalizers(heads):
    rows = (WORK / "coupling_coverage.tsv").read_text().splitlines()
    recorded = [tuple(map(float, s.split()[1:])) for s in rows]
    test = [chart_coverage(chart_of(LABELS, c), heads, SUFFIX_LENGTHS, EPS) for c in range(3)]
    err = max(abs(a - b) for x, y in zip(recorded, test) for a, b in zip(x, y))
    assert err <= 1e-10
    return recorded, err


def mass(eps):
    return (1 - eps) ** 9 + eps ** 9


def bounds(coverage):
    shared = [(row[0] + row[1]) / 2 for row in coverage]
    rows = [[mass(eps) * shared[c] / coverage[c][4 + k] for k, eps in enumerate(EPS)] for c in range(3)]
    low = 0.
    high = .5
    critical = .01 / (70 / 128)
    for _ in range(45):
        x = (low + high) / 2
        if min(shared) * mass(x) > critical:
            low = x
        else:
            high = x
    assert high - low <= 1e-12
    assert min(shared) * mass(low) > critical >= min(shared) * mass(high)
    return rows, (low, high)


def panel_likelihoods(record):
    return tuple((float(record[f"p{j}slow"]), float(record[f"p{j}fast"])) for j in range(len(NAMES)))


def on_backward(word, row):
    classes = [chart_of(LABELS, c) for c in range(3)]
    raw = columns(row)
    replay = [backward_scores(word, c) for c in classes]
    error = max(abs(a - b) for x, y in zip(raw, replay) for a, b in zip(x, y))
    exact_chart = classes[int(row["true_chart"])]
    tp = panel_likelihoods(row)
    backward_panel = [backward_scores((segment,), exact_chart)[:2] for segment in word]
    return max(error, *(abs(a - b) for x, y in zip(tp, backward_panel) for a, b in zip(x, y)))


def collect(path, heads, normal, embedding, initial_threshold):
    results = defaultdict(list)
    checks = tested = 0
    max_backward = max_mixture = max_enumeration = float("0")
    shapes = [row[:4] for row in normal]
    equal = -sum(SUFFIX_LENGTHS) * log(82) - log(uniform_coverage(heads, SUFFIX_LENGTHS))
    with path.open(newline="") as handle, (WORK / "coupling_examples.bin").open("rb") as examples:
        for ordinal, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            phase, chart, law, index = (int(row[k]) for k in ("phase", "true_chart", "law", "index"))
            bank = results[phase, chart, law]
            assert len(bank) == index
            panel = panel_likelihoods(row)
            raw = columns(row)
            base, _ = log_metrics(raw, shapes, equal, chart)
            original_call = base[2] > initial_threshold
            p_shared = (normal[chart][0] + normal[chart][1]) / 2
            shared = midpoint(*raw[chart][:2]) - log(p_shared)
            oracle = []
            other = []
            for k, epsilon in enumerate(EPS):
                q = partial(panel, epsilon)
                q_alt = partial_direct(panel, epsilon)
                score = shared - q + log(normal[chart][4 + k])
                other.append(shared - q_alt + log(normal[chart][4 + k]))
                oracle.append(score)
                assert score <= -log(embedding[chart][k]) + 1e-9
                max_mixture = max(max_mixture, abs(q - q_alt))
                if phase == 7 and law == 4 and index == 0:
                    max_enumeration = max(max_enumeration, abs(q - enumerate_assignments(panel, epsilon)))
                    tested += 512
            if index < 8:
                observed = split_packet(examples.read(PACKET_SIZE))
                assert observed == replant(heads, row)
                validate_packet(observed, heads)
                max_backward = max(max_backward, on_backward(observed, row))
                checks += 1
            bank.append((ordinal, tuple(oracle), tuple(other), original_call, row["assignments"], int(row["attempts"])))
        assert not examples.read(1)
    assert max(max_backward, max_mixture, max_enumeration) <= 1e-9 and tested == 512 * 4 * 3
    assert len(results) == 33
    for (phase, _, _), r in results.items():
        assert len(r) == (4096 if phase == 6 else 2048)
    return results, {"examples_seed_replayed": checks, "max_backward_difference": max_backward,
                     "max_partial_likelihood_difference": max_mixture,
                     "explicit_assignment_paths": tested, "max_explicit_path_difference": max_enumeration}


def grade(results):
    cutoffs, independent_cutoffs = {}, {}
    owners = set()
    summary = {}
    for chart in range(3):
        for k, eps in enumerate(EPS):
            cell = results[6, chart, k]
            cutoff, owner = sorted((r[1][k], r[0]) for r in cell)[4055]
            other_cutoff = heapq.nlargest(41, (r[2][k] for r in cell))[-1]
            assert abs(cutoff - other_cutoff) <= 1e-9
            cutoffs[chart, k] = cutoff
            independent_cutoffs[chart, k] = other_cutoff
            owners.add(owner)
    for chart in range(3):
        for law, name in enumerate(ARMS):
            cell = results[7, chart, law]
            transfers = sum(rec[3] for rec in cell)
            record = {"n": len(cell), "transfers": transfers, "transfer_stress_failure": transfers > 40 and law != 4,
                      "transfer_wilson95": wilson(transfers, len(cell)),
                      "accepted_all_equal_rate_assignments": sum(len(set(rec[4])) == 1 for rec in cell),
                      "rejected_proposals": sum(rec[-1] - 1 for rec in cell)}
            outcome = {}
            for k in range(4):
                main = [rec[1][k] > cutoffs[chart, k] for rec in cell]
                assert main == [rec[2][k] > independent_cutoffs[chart, k] for rec in cell]
                calls = sum(main)
                outcome[ARMS[k]] = {"calls": calls, "wilson95": wilson(calls, len(cell))}
            record["supplied_oracle"] = outcome
            summary[f"{CHARTS[chart]}_{name}"] = record
    threshold = {f"{CHARTS[c]}_{ARMS[k]}": t for (c, k), t in cutoffs.items()}
    qualification = {k: all(summary[f"{c}_shared"]["supplied_oracle"][k]["calls"] >= 1120
                            and summary[f"{c}_{k}"]["supplied_oracle"][k]["calls"] <= 40 for c in CHARTS) for k in ARMS[:4]}
    return summary, threshold, owners, qualification


def main():
    heads = split_packet((WORK / "head.bin").read_bytes(), (PROTECTED,) * len(NAMES))
    norm, err = normalizers(heads)
    embed, root = bounds(norm)
    path = WORK / "coupling.tsv"
    prior = json.loads((RESULTS / "diagnostic.json").read_text())
    initial_threshold = prior["cutoffs"]["averaged_chart"]["0"]
    results, audit = collect(path, heads, norm, embed, initial_threshold)
    rates, thresholds, owners, qualified = grade(results)
    rechecked = 0
    with path.open(newline="") as handle:
        for ordinal, row in enumerate(csv.DictReader(handle, delimiter="\t")):
            if ordinal in owners:
                recreated = replant(heads, row)
                validate_packet(recreated, heads)
                audit["max_backward_difference"] = max(audit["max_backward_difference"], on_backward(recreated, row))
                rechecked += 1
    assert rechecked == len(owners) and audit["max_backward_difference"] <= 1e-9
    audit.update({"normalizers_error": err, "cutoff_added_seed_replays": rechecked})
    theoretical = {CHARTS[i]: {ARMS[k]: {"common_mass": w, "max_power_at_size_point01": min(1., .01 / w)}
                              for k, w in enumerate(row)} for i, row in enumerate(embed)}
    report = {"counts": rates, "sampled_packets": sum(map(len, results.values())), "cutoffs": thresholds,
              "averaged_chart_transfer_cutoff": initial_threshold, "qualified": qualified,
              "embed_bound": theoretical, "conservative_impossible_radius_bracket": root, "audit": audit}
    (RESULTS / "coupling.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"transfer_calls": {k: v["transfers"] for k, v in rates.items()},
                      "qualified": qualified, "theoretical": theoretical, "radius": root, "audit": audit}, indent=2))


if __name__ == "__main__":
    main()
