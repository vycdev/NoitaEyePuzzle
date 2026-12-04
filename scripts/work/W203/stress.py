"""Measure primary-rule exposure with fixed ABA locations and matched controls."""

import itertools
from collections import Counter
import json
from fractions import Fraction
from random import Random
from time import perf_counter

from replay import literal_edges, profile_trace, read, verify_result
from screen import GENERATED, RESULTS, run_graph, w049, write_json

TWO_ROUNDS = [
    [0, 1, 0, 2, 3, 4, 1, 5, 1],
    [2, 3, 2],
    [3, 4, 3],
    [2, 6, 2, 7, 8, 9, 4, 5, 4],
    [7, 8, 7],
    [8, 9, 8],
    [7, 9, 7],
]


def exposures(classes, phase, sizes):
    starts = range(24 + phase, len(classes) - 2, 3)
    triples = [classes[start:start+3] for start in starts]
    flags = [triple[0] == triple[2] != triple[1] for triple in triples]
    odds = [Fraction(int(flag), sizes[t[0]]) for flag, t in zip(flags, triples)]
    adjacent, gap = set(), set()
    for i, t in enumerate(triples):
        if not flags[i]:
            continue
        missing = 3 - t[0] - t[1]
        if i + 1 < len(triples) and flags[i + 1] and triples[i + 1][0] != missing:
            adjacent.add((i, i + 1))
        if (i + 2 < len(triples) and flags[i + 2] and len(set(triples[i + 1])) == 3
                and triples[i + 2][0] != missing):
            gap.add((i, i + 2))
    return odds, adjacent, gap


def recursion(odds, links):
    safe = {(0, 0): Fraction(1)}
    for index, probability in enumerate(odds):
        updated = Counter()
        for (old, prev), weight in safe.items():
            updated[prev, 0] += weight * (1 - probability)
            if not ((prev and (index - 1, index) in links) or (old and (index - 2, index) in links)):
                updated[prev, 1] += weight * probability
        safe = updated
    return sum(safe.values())


def component_count(odds, links):
    vertices = {v for pair in links for v in pair}
    parts = {v: {v} for v in vertices}
    for a, b in links:
        union = parts[a] | parts[b]
        for v in union:
            parts[v] = union
    total = Fraction(1)
    for part in sorted({tuple(sorted(group)) for group in parts.values()}):
        marginal = Fraction(0)
        local_links = [(a, b) for a, b in links if a in part]
        for bits in itertools.product((0, 1), repeat=len(part)):
            active = {v for bit, v in zip(bits, part) if bit}
            if any(a in active and b in active for a, b in local_links):
                continue
            weight = Fraction(1)
            for v in part:
                weight *= odds[v] if v in active else 1 - odds[v]
            marginal += weight
        total *= marginal
    return total


def exposure_bounds():
    rows = []
    for packet in read(GENERATED / "primary_packets.json"):
        sizes = Counter(packet["chart"])
        tails = [Fraction(1) for _ in range(3)]
        counts = [0, 0]
        for classes in packet["null"]["classes"]:
            odds, adjacent, gap = exposures(classes, packet["phase"], sizes)
            counts[0] += len(adjacent)
            counts[1] += len(gap)
            for i, links in enumerate((adjacent, gap, adjacent | gap)):
                answer = recursion(odds, links)
                if component_count(odds, links) != answer:
                    raise ValueError(f"exposure replay mismatch at packet {packet['index']}")
                tails[i] *= answer
        rows.append({"index": packet["index"], "eligible_wrong_class_links": counts,
                     "upper_bounds": [float(1 - value) for value in tails]})
    return rows


def forced_emit(classes, phase, palette, rng):
    labels = []
    for i, cls in enumerate(classes):
        is_aba_end = (i >= phase + 2 and (i - phase) % 3 == 2 and classes[i] == classes[i - 2]
                      and classes[i] != classes[i - 1])
        if is_aba_end:
            labels.append(labels[-2])
        else:
            labels.append(rng.choice([g for g in palette[cls] if not labels or g != labels[-1]]))
    return labels


def aba_locations(labels, phase):
    return [i for i in range(phase, len(labels) - 2, 3) if labels[i] == labels[i+2] != labels[i+1]]


def relabel_bodies(bodies, active, rng):
    transformed = []
    inverses = []
    for labels in bodies:
        permuted = list(active)
        rng.shuffle(permuted)
        permutation = dict(zip(active, permuted))
        inverse = dict(zip(permuted, active))
        transformed.append([permutation[g] for g in labels])
        inverses.append(inverse)
    return transformed, inverses


def inspect(bodies, true_phase):
    decisions = {}
    evidence = {}
    audits = Counter()
    for extended in (False, True):
        for phase in range(3):
            row = run_graph(bodies, phase, extended)
            counts = verify_result(bodies, row)
            arm = row["arm"]
            decisions.setdefault(arm, []).append(row["status"])
            audits.update(dict(zip(("edges", "origins", "proof_nodes"), counts)), graphs=1)
            if phase == true_phase:
                evidence[arm] = row
    return decisions, evidence, audits


def main():
    start = perf_counter()
    generator = w049()
    summary = {}
    witness = {}
    audits = Counter()
    recent = []
    for i in range(48):
        packet = generator.generate_pair(203100 + i)
        phase, chart = packet["phase"], packet["chart"]
        original = [[g for g, color in enumerate(chart) if color == c] for c in range(3)]
        rendered = {"index": packet["index"], "true_phase": phase, "cells": {}}
        phases = []
        for cell, count in enumerate((28, 6)):
            full = count == 28
            palette = [members[:count] for members in original]
            emitted = {}
            for arm_i, arm in enumerate(("plant", "null")):
                rng = Random(203200000 + 4*i + 2*cell + arm_i)
                traces = packet[arm]["classes"]
                emitted[arm] = [forced_emit(trace, phase, palette, rng) for trace in traces]
                for body, trace in zip(emitted[arm], traces):
                    if [chart[g] for g in body] != trace or any(a == b for a, b in zip(body, body[1:])):
                        raise ValueError("emission replay failed")
                    if aba_locations(body, phase) != aba_locations(trace, phase):
                        raise ValueError("forced ABA locations changed")
                    _, breaks = profile_trace(trace, phase)
                    if breaks is None or (arm == "plant" and breaks != 0):
                        raise ValueError("illegal class trace")
                phases.append((arm, [aba_locations(body, phase) for body in emitted[arm]]))
            if phases[-2][1] != phases[-1][1]:
                raise ValueError("the two aligned ABA masks differ")
            if not full:
                active = sorted(itertools.chain.from_iterable(palette))
                relabeled, inverses = relabel_bodies(emitted["plant"], active, Random(203300000+i))
                emitted["row_relabel"] = relabeled
                for body, before, inverse in zip(relabeled, emitted["plant"], inverses):
                    if [inverse[g] for g in body] != before:
                        raise ValueError("row relabel is not bijective")
                    triage = [chart[inverse[g]] for g in body]
                    if profile_trace(triage, phase)[1] != 0:
                        raise ValueError("relabeled body violates its own chart")
                for extended in (False, True):
                    pooled, *_ = literal_edges(relabeled, phase, extended)
                    per_body = set().union(*(literal_edges([body], phase, extended)[0] for body in relabeled))
                    audits.update(row_union_checks=1, row_pooled_gap_edges=len(pooled - per_body))
                    if not per_body <= pooled:
                        raise ValueError("pooled graph lost an independently justified edge")
            for arm, bodies in emitted.items():
                key = f"{count}/{arm}"
                decisions, evidence, checks = inspect(bodies, phase)
                audits.update(checks)
                stats = summary.setdefault(key, Counter())
                for method, statuses in decisions.items():
                    truth = statuses[phase]
                    row = evidence[method]
                    stats.update({f"{method}_true_{truth}": 1,
                                  f"{method}_all_phase_UNSAT": int(statuses == ["UNSAT"] * 3),
                                  f"{method}_true_aba": row["aba"],
                                  f"{method}_true_adjacent_links": row["origins"]["adjacent"],
                                  f"{method}_true_gap_links": row["origins"]["one_perfect"]})
                    if truth == "UNSAT":
                        witness.setdefault(f"{key}/{method}", {"index": packet["index"],
                                                               "row": row, "bodies": bodies})
                    if arm == "plant" and truth != "SAT":
                        raise ValueError("generating stress phase did not survive")
                rendered["cells"][key] = decisions
        recent.append(rendered)
    fixture = [run_graph(TWO_ROUNDS, 0, extended, trim=0, keep_graph=True)
               for extended in (False, True)]
    for row in fixture:
        verify_result(TWO_ROUNDS, row, trim=0)
    if fixture[0]["status"] != "SAT" or fixture[1]["status"] != "UNSAT" or fixture[1]["rounds"] != 2:
        raise ValueError("two-round fixture did not require a second round")
    bounds = exposure_bounds()
    write_json(RESULTS, "stress.json", {"summary": summary, "audits": audits, "cases": recent,
                                       "bounds": bounds, "two_round_fixture": fixture,
                                       "examples": witness, "seconds": perf_counter() - start})
    verdicts = {key: {metric: value for metric, value in counts.items() if metric.endswith("UNSAT")}
                for key, counts in summary.items()}
    print(json.dumps(verdicts), flush=True)


if __name__ == "__main__":
    main()
