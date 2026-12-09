"""Frozen horizontal contrast, diagonal neighborhood, and selector power."""

import argparse
import hashlib
import json
import math
import random
import time
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction
from itertools import product

from screen import (DIGITS, MATCH, MESSAGES, NAMES, aggregate, coordinate, groups, load,
                    make_rule, ranks_between, triangles, write)

DRAWS = 9999
N = 24
DOSES = (1, 2, 4, 8, 16, 32)
SEEDS = (44211001, 44211002)


@dataclass
class Layout:
    tape: object
    half: object
    horizontal: list
    diagonal: list
    impossible_diagonals: int


def construct(panel, raw):
    shapes = triangles(raw["rows"])
    per_pair = defaultdict(list)
    for t in shapes:
        points = tuple(coordinate(*rc) for rc in t["coordinates"])
        center = tuple(map(sum, zip(*points)))
        per_pair[t["row_pair"]].append((center, t["index"], t["type"], points))
    order = {index: k >= len(row) // 2
             for row in per_pair.values()
             for k, (_, index, _, _) in enumerate(sorted(row))}
    half = [[i for i in bucket if order[i] == h] for bucket in panel.buckets for h in (False, True)]
    half = [bucket for bucket in half if bucket]
    refined = replace(panel, buckets=half, buckets_at={i: b for b in half for i in b})
    horizontal = []
    for (a, b, orient, ranks), expected in zip(panel.contacts, panel.expectations()):
        expected_ranks = (((1, 1), (2, 2), (0, 0)) if orient == "up"
                          else ((0, 0), (2, 2), (1, 1)))
        assert ranks == expected_ranks
        codes = [3 * d + e for d, e in ranks]
        horizontal.append((a, b, int(orient == "down"), codes, expected))

    diagonal = []
    impossible = 0
    for pair in range(len(per_pair) - 1):
        for first, second in product(per_pair[pair], per_pair[pair + 1]):
            (cx, cy), i, kind, a = first
            (dx, dy), j, other, b = second
            if kind == other or abs(dx - cx) != 9 or dy - cy not in (10, 14):
                continue
            if i in panel.protected or j in panel.protected:
                continue
            nearest = ranks_between(a, b, (cx, cy), (dx, dy))[0]
            if nearest is None:
                continue
            d, e = nearest
            choices = [(panel.labels[u], panel.labels[v])
                       for u, v in product(panel.buckets_at[i], panel.buckets_at[j])
                       if panel.labels[u] != panel.labels[v]]
            if not choices:
                impossible += 1
                continue
            bias = Fraction(sum(DIGITS[x][d] == DIGITS[y][e] for x, y in choices), len(choices))
            diagonal.append((i, j, d, e, bias, dx > cx))
    return Layout(panel, refined, horizontal, diagonal, impossible)


def tally(layout, tape, diagonal_unit):
    """Return six oriented horizontal counts, then diagonal matches, exposure and expected units."""
    h = [0] * 6
    for a, b, orient, codes, _ in layout.horizontal:
        pair = 125 * tape[a] + tape[b]
        k = 3 * orient
        for r, code in enumerate(codes):
            h[k + r] += MATCH[code][pair]
    hits, eligible, bias = 0, 0, 0
    for a, b, d, e, expected, _ in layout.diagonal:
        x, y = tape[a], tape[b]
        if x != y:
            eligible += 1
            hits += DIGITS[x][d] == DIGITS[y][e]
            bias += int(diagonal_unit * expected)
    return h + [hits, eligible, bias]


def packet_rows(totals):
    return [aggregate(row) for row in groups(totals)]


def primary_counts(row):
    return [row[i] + row[i + 3] for i in range(3)]


def serial_count(row, digit):
    return row[2] + row[3] if digit == 0 else row[0] + row[5]


class Contrasts:
    def __init__(self, layouts):
        self.layouts = layouts
        self.unit = math.lcm(*(bias.denominator for p in layouts for _, _, _, _, bias, _ in p.diagonal))
        self.expected = []
        self.exposures = []
        for group in groups(layouts):
            ex = [[0] * 3, [0] * 3]
            n = [0, 0]
            for p in group:
                for _, _, orient, _, probs in p.horizontal:
                    n[orient] += 1
                    for r, probability in enumerate(probs):
                        ex[orient][r] += probability
            self.expected.append(ex)
            self.exposures.append(n)

    def totals(self, layouts):
        return packet_rows([tally(p, tape, self.unit) for p, tape in zip(self.layouts, layouts)])

    def metrics(self, observed):
        two_ways, diagonal = [], []
        for group, row in enumerate(observed):
            a = [(row[3 * k] - row[3 * k + 2] - (ex[0] - ex[2])) / n
                 for k, (ex, n) in enumerate(zip(self.expected[group], self.exposures[group]))]
            two_ways.append(a)
            diagonal.append(Fraction(row[6] * self.unit - row[8], row[7] * self.unit))
        return two_ways, diagonal


def describe(layout):
    diagonal = [[i, j, d, e, str(prob), dx] for i, j, d, e, prob, dx in layout.diagonal]
    return {"panel": layout.tape.name, "half_buckets": layout.half.buckets,
            "diagonal_contacts": diagonal, "structurally_equal_diagonals": layout.impossible_diagonals}


def tail(values, actual):
    return Fraction(len(values) - bisect_left(values, actual) + 1, len(values) + 1)


def empty_reference():
    return {"horizontal": [], "diagonal": [], "primary": []}


def collect_reference(metric, rule, seed, half):
    samplers = [p.half if half else p.tape for p in metric.layouts]
    rng = random.Random(seed)
    attempts = [[0, 0] for _ in samplers]
    streams = [p.trials(rng, stat) for p, stat in zip(samplers, attempts)]
    observed = empty_reference()
    digest = hashlib.sha256()
    for _ in range(DRAWS):
        rows = metric.totals([next(stream) for stream in streams])
        both, diagonal = metric.metrics(rows)
        observed["horizontal"].append(min(both[1]))
        observed["diagonal"].append(diagonal[1])
        observed["primary"].append(rule.pick(*map(primary_counts, rows))[2])
        digest.update(("#".join(str(x) for row in rows for x in row) + "\n").encode("ascii"))
    for v in observed.values():
        v.sort()
    report = {"seed": seed, "half_row": half, "proposed_accepted_by_panel": attempts,
              "score_count_sha256": digest.hexdigest()}
    return observed, report


def alternate_case(rows, metric, base, half):
    both, d = metric.metrics(rows)
    h = list(map(min, both))
    ph = [tail(source["horizontal"], h[1]) for source in (base, half)]
    pd = [tail(source["diagonal"], d[1]) for source in (base, half)]
    return {"counts": rows,
            "orientation_excess": [[float(v) for v in row] for row in both],
            "horizontal_excess": list(map(float, h)),
            "diagonal_excess": list(map(float, d)),
            "horizontal_p": list(map(float, ph)), "diagonal_p": list(map(float, pd)),
            "horizontal_call": min(h) > 0 and max(ph) <= Fraction(1, 40),
            "diagonal_call": min(d) > 0 and max(pd) <= Fraction(1, 40)}


def calibration(metric, base, half):
    results = []
    for k in range(N):
        seed = 44212000 + k
        digit = k % 2
        rng = random.Random(seed)
        cases = dict(horizontal=[], diagonal=[], serial=[], blind=[])
        chosen = []
        for layout in metric.layouts:
            stats = [0, 0]
            it = layout.half.trials(rng, stats)
            obs = [tally(layout, next(it), metric.unit) for _ in range(33)]
            cand = range(32)
            ix = {"horizontal": max(cand, key=lambda i: obs[i][0] + obs[i][3]),
                  "diagonal": max(cand, key=lambda i: obs[i][6]),
                  "serial": max(cand, key=lambda i: serial_count(obs[i], digit)),
                  "blind": 32}
            for label, i in ix.items():
                cases[label].append(obs[i])
            chosen.append({"winners": ix, "attempts": stats[0]})
        results.append({"seed": seed, "serial_digit": digit, "panels": chosen,
                        "cases": {key: alternate_case(packet_rows(v), metric, base, half)
                                  for key, v in cases.items()}})
    return results


def calibration_counts(cases):
    calls = {}
    for stat, keys in (("horizontal", ("horizontal", "serial", "blind")),
                       ("diagonal", ("diagonal", "horizontal", "blind"))):
        calls[stat] = {key: sum(c["cases"][key][f"{stat}_call"] for c in cases) for key in keys}
        calls[stat]["qualified"] = calls[stat][stat] >= 18 and all(calls[stat][k] <= 2 for k in keys[1:])
    return calls


def dose_cases(layouts, rule, tail_values):
    cohorts = []
    for rank in range(3):
        cases = []
        for i in range(N):
            seed = 44213000 + 100 * rank + i
            rng = random.Random(seed)
            candidates, proposals = [], []
            for p in layouts:
                stats = [0, 0]
                iterator = p.tape.trials(rng, stats)
                candidates.append([p.tape.count(next(iterator)) for _ in range(max(DOSES))])
                proposals.append(stats[0])
            dose = []
            for k in DOSES:
                choice = [max(range(k), key=lambda j: panel[j][rank]) for panel in candidates]
                counts = packet_rows([p[ix] for p, ix in zip(candidates, choice)])
                selected, x, y = rule.pick(*counts)
                pvalue = tail(tail_values, y)
                passed = x > 0 and y > 0 and pvalue <= Fraction(1, 20)
                dose.append({"k": k, "choice": choice, "observed_counts": counts,
                             "selected_rank": selected + 1,
                             "inclusive_tail": float(pvalue), "call": passed,
                             "excess_rates_target": [row[rank] for row in rule.score(counts)]})
            cases.append({"seed": seed, "panels_proposals": proposals, "dose": dose})
        rows = []
        for j, k in enumerate(DOSES):
            both = [c["dose"][j] for c in cases]
            rows.append({"k": k, "target_selected": sum(r["selected_rank"] == rank + 1 for r in both),
                         "target_calls": sum(r["call"] and r["selected_rank"] == rank + 1 for r in both),
                         "all_calls": sum(r["call"] for r in both)})
        eligible = [r["k"] for r in rows[1:] if r["target_calls"] >= 18 and rows[0]["all_calls"] <= 2]
        cohorts.append({"target": rank + 1, "summary": rows, "first_qualified_k": min(eligible, default=None),
                        "cases": cases})
    return cohorts


def run(utc):
    started = time.perf_counter()
    panels = load()
    rows = json.loads(MESSAGES.read_bytes())["messages"]
    layouts = [construct(panel, rows[name]) for panel, name in zip(panels, NAMES)]
    rule = make_rule(panels)
    metric = Contrasts(layouts)
    print("Drawing conditional reference", flush=True)
    base, a = collect_reference(metric, rule, SEEDS[0], False)
    print("Drawing half-row reference", flush=True)
    half, b = collect_reference(metric, rule, SEEDS[1], True)
    cases = calibration(metric, base, half)
    qual = calibration_counts(cases)
    eye = alternate_case(metric.totals([p.labels for p in panels]), metric, base, half)
    write("followups", {"utc": utc, "draws_per_arm": DRAWS, "diagonal_unit": metric.unit,
                        "orientation_exposures": metric.exposures,
                        "orientation_expectations": [[list(map(str, row)) for row in g] for g in metric.expected],
                        "geometry": [describe(p) for p in layouts], "references": [a, b],
                        "calibration": cases, "calibration_counts": qual, "eye": eye}, started)
    start_dose = time.perf_counter()
    dose = dose_cases(layouts, rule, base["primary"])
    write("dose", {"utc": utc, "reference": a, "draws": DRAWS, "cohorts": dose}, start_dose)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    run(parser.parse_args().utc)
