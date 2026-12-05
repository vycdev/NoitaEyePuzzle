"""Verify W405's exact static-order reference and score its frozen ranks."""

import csv
import json
from bisect import bisect_left
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import chain, groupby, permutations
from math import exp, fsum, log
from statistics import median

from diagnostic_report import coverage_data, log_average, log_metrics
from geometry import NAMES, PROTECTED, WORK
from replay import (ALL, LABELS, PACKET_SIZE, RESULTS, SUFFIX_LENGTHS, backward_scores, chart_of, midpoint,
                    rng_for, split_packet, ticket_tables, validate_packet, wilson)


COHORTS = ("fixed", "independent", "shared", "static")
METRICS = ("shared", "guarded")


def static_ticket(chart, j):
    weights = tuple(1 + (g + 2 * j) % 5 + (2 if group == j % 2 else 0) for g, group in zip(LABELS, chart))
    return tuple(tuple(g for g in LABELS if g != p for _ in range(weights[g])) for p in LABELS)


def replant(heads, arm, index, info, tickets):
    rng = rng_for(405120561, arm, 12, index)
    c = index % 3
    dynamic = ticket_tables(chart_of(LABELS, c))
    for attempts in range(1, 1025):
        common = rng.choose(2) if arm == 2 else 2
        panels, assignments = [], []
        for j, (head, width) in enumerate(zip(heads, SUFFIX_LENGTHS)):
            row = bytearray(head)
            if arm == 3:
                assignments.append(-1)
                for _ in range(width):
                    bag = tickets[c][j][row[-1]]
                    row.append(bag[rng.choose(len(bag))])
            else:
                law = rng.choose(2) if arm == 1 else common
                assignments.append(law)
                state = rng.choose(2)
                for i in range(width):
                    if i and rng.choose(200) < (2, 20, 11)[law]:
                        state = 1 - state
                    bag = dynamic[state][row[-1]]
                    row.append(bag[rng.choose(len(bag))])
            panels.append(bytes(row))
        if set(chain.from_iterable(row[1:] for row in panels)) == ALL:
            assert attempts == int(info["proposals"])
            assert "".join(str(i + 1) for i in assignments) == info["assignments"]
            return tuple(panels)
    raise AssertionError("Independent static generation capped")


def regenerate_order(parent, arm, index, draw):
    rng = rng_for(405120562, arm, 13, 200 * index + draw)
    result = []
    total = 0
    for row in parent:
        for attempt in range(1, 1025):
            available = list(row[PROTECTED:-1])
            selection = [0] * len(available)
            for i in range(len(selection) - 1, 0, -1):
                slot = rng.choose(i + 1)
                selection[i] = available[slot]
                available[slot] = available[-1]
                available.pop()
            selection[0] = available[0]
            check = bytes([row[PROTECTED - 1], *selection, row[-1]])
            if all(a != b for a, b in zip(check, check[1:])):
                result.append(row[:PROTECTED] + check[1:])
                total += attempt
                break
        else:
            raise AssertionError("Independent static conditional replay capped")
    return tuple(result), total


def compare_restrictions(parent, variant):
    moved = 0
    for target, null in zip(parent, variant):
        assert target[:PROTECTED] == null[:PROTECTED] and target[-1] == null[-1]
        assert Counter(target[PROTECTED:]) == Counter(null[PROTECTED:])
        assert all(a != b for a, b in zip(null[1:], null[2:]))
        moved += sum(a != b for a, b in zip(target[PROTECTED:], null[PROTECTED:]))
    return moved


def toy_fibers():
    examples = ((0, (1, 2, 0, 1), 2), (1, (0, 0, 2, 3, 3), 1), (2, (0, 1, 0, 3, 1), 0))
    weights = (1, 3, 5, 6)
    accepted = checked = 0
    for start, interior, final in examples:
        fiber = Counter()
        for p in permutations(range(len(interior))):
            word = (start, *(interior[i] for i in p), final)
            checked += 1
            if all(a != b for a, b in zip(word, word[1:])):
                fiber[word] += 1
        assert len(fiber) > 1 and len(set(fiber.values())) == 1
        products = set()
        for word in fiber:
            mass = Fraction(1)
            for a, b in zip(word, word[1:]):
                mass *= Fraction(weights[b], sum(weights) - weights[a])
            products.add(mass)
        assert len(products) == 1
        accepted += len(fiber)
    return {"labelled_permutations": checked, "distinct_legal_words": accepted}


def rescore(packet, coverage, equal):
    raw = [backward_scores(packet, chart_of(LABELS, c)) for c in range(3)]
    shared = [midpoint(*logp[:2]) - log((cover[0] + cover[1]) / 2) for logp, cover in zip(raw, coverage)]
    score = log_metrics(raw, coverage, equal, 0)[0][2]
    return log_average(shared), score


def ranks(reference, parent, pseudo):
    per_metric = []
    for m in METRICS:
        observed, control = float(parent[m]), float(pseudo[m])
        scores = [float(r[m]) for r in reference]
        ordered = sorted(scores)
        a, b = 1 + sum(s >= observed for s in scores), 1 + sum(s >= control for s in scores)
        assert a == 200 - bisect_left(ordered, observed) and b == 200 - bisect_left(ordered, control)
        per_metric.append((a, b, sum(s == observed for s in scores), sum(s == control for s in scores)))
    return tuple(per_metric)


def cohort_summary(rows):
    return {"parents": len(rows), "median_movement_range": [min(r[0] for r in rows), max(r[0] for r in rows)],
            "movement_qualified": sum(r[0] >= 406 for r in rows),
            "parent_proposal_rejections": sum(r[1] - 1 for r in rows),
            "reference_proposal_range": [min(r[2] for r in rows), max(r[3] for r in rows)],
            **{metric: {"parent_calls": sum(r[4][k][0] <= 5 for r in rows),
                        "pseudo_calls": sum(r[4][k][1] <= 5 for r in rows),
                        "parent_ties": sum(r[4][k][2] for r in rows),
                        "pseudo_ties": sum(r[4][k][3] for r in rows),
                        "parent_wilson95": wilson(sum(r[4][k][0] <= 5 for r in rows), len(rows)),
                        "parent_by_component": {q: {"n": sum(r[5] == c for r in rows),
                                                    "calls": sum(r[5] == c and r[4][k][0] <= 5 for r in rows)}
                                                for q, c in ((".01", "1"), (".10", "2"))}}
               for k, metric in enumerate(METRICS)}}


def do_audit(heads, coverage, equal):
    results = defaultdict(list)
    scores_error = 0.
    objects = rechecked_ranks = 0
    static_options = tuple(tuple(static_ticket(chart_of(LABELS, c), j) for j in range(len(NAMES))) for c in range(3))
    with (WORK / "static_order.tsv").open(newline="") as handle, (WORK / "static_examples.bin").open("rb") as examples:
        rows = csv.DictReader(handle, delimiter="\t")
        for (arm, index), bunch in groupby(rows, key=lambda row: (int(row["arm"]), int(row["index"]))):
            rows_for_parent = list(bunch)
            p, *reference, pseudo = rows_for_parent
            assert [int(r["draw"]) for r in rows_for_parent] == list(range(-1, 200))
            assert index == len(results[arm])
            assert all(p["assignments"] == ref["assignments"] for ref in (*reference, pseudo))
            r = ranks(reference, p, pseudo)
            moves = [int(x["movement"]) for x in reference]
            proposals = [int(x["proposals"]) for x in reference]
            assert all(0 <= n <= sum(SUFFIX_LENGTHS) - len(NAMES) for n in moves)
            assert all(len(NAMES) <= n <= 1024 * len(NAMES) for n in proposals)
            results[arm].append((median(moves), int(p["proposals"]), min(proposals), max(proposals), r,
                                 p["assignments"][0]))
            parent = split_packet(examples.read(PACKET_SIZE))
            validate_packet(parent, heads)
            assert parent == replant(heads, arm, index, p, static_options)
            expected_rows = rows_for_parent if index < 4 else (p, pseudo)
            rebuilt = []
            for entry in expected_rows:
                draw = int(entry["draw"])
                if draw == -1:
                    packet = parent
                else:
                    packet = split_packet(examples.read(PACKET_SIZE))
                    assert compare_restrictions(parent, packet) == int(entry["movement"])
                    regrown, attempt_count = regenerate_order(parent, arm, index, draw)
                    assert packet == regrown and attempt_count == int(entry["proposals"])
                alternate = rescore(packet, coverage, equal)
                scores_error = max(scores_error, *(abs(v - float(entry[key])) for key, v in zip(METRICS, alternate)))
                rebuilt.append(dict(zip(METRICS, alternate)))
                objects += 1
            if index < 4:
                independently = ranks(rebuilt[1:-1], rebuilt[0], rebuilt[-1])
                assert independently == r, (arm, index, independently, r)
                rechecked_ranks += 1
        assert not examples.read(1)
    assert len(results) == 4 and all(len(r) == 256 for r in results.values()) and scores_error <= 1e-9
    return results, {"backward_packet_replay": objects, "ranks_replayed_backward_full_fibers": rechecked_ranks,
                     "max_backward_difference": scores_error, **toy_fibers()}


def main():
    heads = split_packet((WORK / "head.bin").read_bytes(), (PROTECTED,) * len(NAMES))
    coverage, equal, error = coverage_data(heads)
    results, audit = do_audit(heads, coverage, equal)
    summary = {k: cohort_summary(results[i]) for i, k in enumerate(COHORTS)}
    mobility = all(c["movement_qualified"] >= 230 for c in summary.values())
    stages = {}
    for m in METRICS:
        all_pseudo_specific = all(c[m]["pseudo_calls"] <= 16 for c in summary.values())
        order = summary["shared"][m]["parent_calls"] >= 140 and summary["static"][m]["parent_calls"] <= 16
        specific = all(summary[dynamic][m]["parent_calls"] <= 16 for dynamic in ("fixed", "independent"))
        stages[m] = {"order_power": order and all_pseudo_specific and mobility,
                     "shared_specificity": order and all_pseudo_specific and mobility and specific}
    audit["normalizers"] = error
    payload = {"counts": summary, "audit": audit, "mobility": mobility, "qualification": stages,
               "parents": 4 * 256, "references": 4 * 256 * 199, "pseudo_parents": 4 * 256}
    (RESULTS / "static_order.json").write_text(json.dumps(payload, indent=2) + "\n")
    by_arm = {n: {m: (row[m]["parent_calls"], row[m]["pseudo_calls"]) for m in METRICS} for n, row in summary.items()}
    print(json.dumps({"calls_parent_pseudo": by_arm, "qualifications": stages, "mobility": mobility, "audit": audit}, indent=2))


if __name__ == "__main__":
    main()
