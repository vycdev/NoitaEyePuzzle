#!/usr/bin/env python3
"""Certify local hit support under the protected-run reference laws."""

import json
import math
import random
import runpy
import subprocess
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations, product

from audit import replay_rows
from screen_wraps import write_receipt
from verify_proposals import direct_cuts, packet_checks, reconstruct_mask
from wraps import BODY_ORDER, disposition, in_body, load_inputs, maps, menu, select_independent, wrap_labels

from catalogue import BRUTE, CUTS, WRAPPER, make_catalogue, selector, verify_selector
from flanks import free_runs, geometry
from replay import digest

CAP = 250000


class AssignmentCap(Exception):
    """The local diagnostic exhausted its fixed search budget."""


class ShapeRun:
    def __init__(self, run):
        self.values = run["values"]
        counts = Counter(self.values)
        groups = defaultdict(list)
        for label, count in sorted(counts.items()):
            groups[count].append(label)
        forbidden = defaultdict(set)
        for label, seam in ((self.values[0], run["before"]), (self.values[-1], run["after"])):
            forbidden[label].update(seam)
        self.seam_labels = tuple(label for label, absent in forbidden.items() if absent)
        self.allowed = {label: tuple(x for x in groups[count] if x not in forbidden[label])
                        for label, count in counts.items()}

    def domain(self, label, assigned):
        if label in assigned:
            return (assigned[label],)
        return tuple(v for v in self.allowed[label] if v not in assigned.values())

    def complete(self, assigned):
        """Complete constrained seam sources first, then biject the remaining groups."""
        if len(set(assigned.values())) != len(assigned):
            return None
        if any(value not in self.allowed[label] for label, value in assigned.items()):
            return None

        waiting = [label for label in self.seam_labels if label not in assigned]

        def place_seams(pos, planted):
            if pos == len(waiting):
                # All remaining label classes have equal numbers of unassigned
                # inputs and outputs, and none of their rows have a forbidden edge.
                result = planted.copy()
                for label in self.allowed:
                    if label not in result:
                        result[label] = self.domain(label, result)[0]
                return result
            label = waiting[pos]
            for value in self.domain(label, planted):
                candidate = place_seams(pos + 1, {**planted, label: value})
                if candidate is not None:
                    return candidate
            return None

        return place_seams(0, assigned)


def shape_controls():
    verified = 0
    cases = (
        ([0, 1, 0, 2, 0, 1, 0], [1], [0]),
        ([0, 1, 2, 0, 1, 2], [1], [1]),
        ([0, 1, 2, 0, 1, 2], [1], [2]),
        ([0, 1, 2, 3], [], [3]),
        ([0, 1, 0, 2, 1, 0, 2, 1], [2], []),
        ([0, 1, 2, 3, 0], [0], [1]),
    )
    for values, before, after in cases:
        checker = ShapeRun({"values": values, "before": before, "after": after})
        inputs = sorted(set(values))
        perms = []
        for names in permutations(inputs):
            mapping = dict(zip(inputs, names))
            sample = [mapping[v] for v in values]
            framed = before + sample + after
            if Counter(values) == Counter(sample) and all(a != b for a, b in zip(framed, framed[1:])):
                perms.append(mapping)
        for pairs in product((None, *inputs), repeat=len(inputs)):
            partial = {x: y for x, y in zip(inputs, pairs) if y is not None}
            feasible = [p for p in perms if all(p[a] == b for a, b in partial.items())]
            complete = checker.complete(partial)
            assert (complete is not None) == bool(feasible)
            if feasible:
                assert complete in feasible
            verified += 1
    return verified


def rotation_projection(run, positions):
    histogram = Counter()
    representatives = {}
    for offset, values in run["rotations"]:
        key = tuple(values[pos] for pos in positions)
        histogram[key] += 1
        representatives.setdefault(key, (offset, values))
    return histogram, representatives


def rotation_controls():
    cases = (
        {"values": [0, 1, 0, 1], "before": [2], "after": [3]},
        {"values": [0, 1, 0, 2], "before": [2], "after": [1]},
        {"values": [0, 1, 0], "before": [2], "after": [1]},
    )
    checked = 0
    for case in cases:
        # Build accepted offsets via the independently stated adjacent checks.
        values = case["values"]
        legal = []
        for offset in range(len(values)):
            shifted = [values[(offset + p) % len(values)] for p in range(len(values))]
            ring = case["before"] + shifted + case["after"]
            if all(x != y for x, y in zip(ring, ring[1:])):
                legal.append((offset, shifted))
        case["rotations"] = legal
        for pos in ((0,), (0, len(values) - 1), tuple(range(len(values)))):
            result, _ = rotation_projection(case, pos)
            want = Counter(tuple(values[(offset + p) % len(values)] for p in pos)
                           for offset, _ in legal)
            assert result == want
            assert sum(result.values()) == len(legal)
            checked += 1
    assert rotation_projection(cases[0], (0, 3))[0] == {(0, 1): 2, (1, 0): 2}
    return checked


def cell_pairs(trial):
    a, b = trial.pair
    return [((a, x), (b, y)) for x, y in trial.wrap]


def rotation_support(bodies, trial, chart, runs, lookup):
    cells = cell_pairs(trial)
    touched = defaultdict(list)
    labels = {}
    for pair in cells:
        for name, pos in pair:
            labels[name, pos] = bodies[name][pos]
            if (name, pos) in lookup:
                run, off = lookup[name, pos]
                touched[run].append(off)
    histograms = {}
    representatives = {}
    for key, positions in touched.items():
        histograms[key], representatives[key] = rotation_projection(runs[key], positions)

    weighted_hits = 0
    first_witness = None
    tried = 0
    total = math.prod(sum(hist.values()) for hist in histograms.values())
    for choices in product(*histograms.values()):
        if tried == CAP:
            return {"status": "capped", "projections_checked": tried, "weighted_hits_seen": weighted_hits}, None
        tried += 1
        weight = 1
        for run, sample in zip(histograms, choices):
            record = runs[run]
            labels.update({(record["name"], record["lo"] + i): x for i, x in zip(touched[run], sample)})
            weight *= histograms[run][sample]
        arrows = tuple((labels[a], labels[b]) for a, b in cells)
        if disposition(arrows, trial.novel, *chart) == "hit":
            weighted_hits += weight
            if first_witness is None:
                first_witness = {i: representatives[i][sample][1] for i, sample in zip(histograms, choices)}
    metrics = {"status": "possible" if first_witness is not None else "impossible",
               "projections_checked": tried, "rotation_vectors": total, "hits": weighted_hits,
               "unconditioned_rate": str(Fraction(weighted_hits, total))}
    return metrics, first_witness


def shape_support(bodies, trial, chart, models, lookup):
    slots = cell_pairs(trial)
    f, g = chart
    assigned = {}
    branches = 0

    def variable(cell):
        name, pos = cell
        label = bodies[name][pos]
        if cell in lookup:
            index, _ = lookup[cell]
            return index, label
        return None, label

    slots = [(variable(a), variable(b)) for a, b in slots]

    def values(var):
        run, label = var
        return (label,) if run is None else models[run].domain(label, assigned.get(run, {}))

    def paint(var, y):
        run, x = var
        if run is None:
            assert x == y
            return True
        partial = assigned.setdefault(run, {})
        assert x not in partial or partial[x] == y
        partial[x] = y
        return models[run].complete(partial) is not None

    def rollback(var, prior):
        run, _ = var
        if run is not None:
            assigned[run] = prior

    def offer(index, choices, remaining, fixed_f, fixed_g):
        nonlocal branches
        left, right = slots[index]
        for a, b in choices:
            if branches == CAP:
                raise AssignmentCap()
            branches += 1
            if (a in fixed_f or b in fixed_g) and fixed_f.get(a) != b:
                continue
            prior_left = assigned.get(left[0], {}).copy()
            prior_right = assigned.get(right[0], {}).copy()
            if paint(left, a) and paint(right, b):
                outcome = search(remaining, {**fixed_f, a: b}, {**fixed_g, b: a})
                if outcome is not None:
                    return outcome
            rollback(left, prior_left)
            rollback(right, prior_right)
        return None

    def search(remaining, fixed_f, fixed_g):
        if not remaining:
            completion = {run: models[run].complete(partial) for run, partial in assigned.items()}
            assert all(value is not None for value in completion.values())
            return {run: [mapping[x] for x in models[run].values] for run, mapping in completion.items()}
        index = min(remaining, key=lambda i: math.prod(len(values(v)) for v in slots[i]))
        left, right = slots[index]
        return offer(index, product(values(left), values(right)), remaining - {index}, fixed_f, fixed_g)

    try:
        tied_choices = []
        for index, (left, right) in enumerate(slots):
            options_b = set(values(right))
            tied = [(x, f[x]) for x in values(left) if x in f and f[x] in options_b]
            if trial.novel[index] and tied:
                tied_choices.append((index, tied))
        for index, tied in sorted(tied_choices, key=lambda pair: (len(pair[1]), pair[0])):
            witness = offer(index, tied, set(range(len(slots))) - {index}, f, g)
            if witness is not None:
                return {"status": "possible", "assignments_checked": branches}, witness
        return {"status": "impossible", "assignments_checked": branches}, None
    except AssignmentCap:
        return {"status": "capped", "assignments_checked": branches}, None


def tiny_support_controls():
    rng = random.Random(94072026)
    checked = 0
    support_counts = Counter()
    for _ in range(16):
        bodies = {body: [0] for body in BODY_ORDER}
        protected = {body: {0} for body in BODY_ORDER}
        rename = rng.sample(range(5), 5)
        for body, core in (("E1", [0, 1, 0, 2]), ("W1", [rename[x] for x in (0, 1, 0, 2)])):
            ends = []
            for bound in (core[0], core[-1]):
                seq = [bound]
                for _ in range(4):
                    seq.append(rng.choice([x for x in range(5) if x != seq[-1]]))
                ends.append(seq[1:])
            bodies[body] = ends[0][::-1] + core + ends[1]
            protected[body] = set(range(4, 8))
        entries = [("tiny", ("E1", 4, 8), ("W1", 4, 8))]
        runs, _ = free_runs(bodies, protected)
        models = [ShapeRun(run) for run in runs]
        lookup = {(run["name"], i): (index, i - run["lo"]) for index, run in enumerate(runs)
                  for i in range(run["lo"], run["hi"])}
        chart = maps(bodies, entries)["tiny"]
        for trial in menu(entries):
            coupled = sorted({lookup[cell][0] for pair in cell_pairs(trial) for cell in pair})
            for law in ("rotation", "shape"):
                options = []
                for index in coupled:
                    run = runs[index]
                    if law == "rotation":
                        options.append([value for _, value in run["rotations"]])
                    else:
                        labels = sorted(set(run["values"]))
                        legal = []
                        for renaming in permutations(labels):
                            substitution = dict(zip(labels, renaming))
                            values = [substitution[x] for x in run["values"]]
                            seam = run["before"] + values + run["after"]
                            if Counter(values) == Counter(run["values"]) and all(
                                a != b for a, b in zip(seam, seam[1:])
                            ):
                                legal.append(values)
                        options.append(legal)
                hits, total = 0, 0
                for choice in product(*options):
                    packet = {body: seq.copy() for body, seq in bodies.items()}
                    for index, values in zip(coupled, choice):
                        run = runs[index]
                        packet[run["name"]][run["lo"]:run["hi"]] = values
                    hits += replay_rows(packet, [trial])[1]
                    total += 1
                if law == "rotation":
                    got, witness = rotation_support(bodies, trial, chart, runs, lookup)
                    assert got["hits"] == hits and got["rotation_vectors"] == total
                else:
                    got, witness = shape_support(bodies, trial, chart, models, lookup)
                assert (witness is not None) == bool(hits)
                assert got["status"] == ("possible" if hits else "impossible")
                checked += 1
                support_counts[law, bool(hits)] += 1
    return {"rows": checked, "possible_by_law": {law: support_counts[law, True]
                                               for law in ("rotation", "shape")}}


def main():
    started = time.monotonic()
    controls = {"shape_completions": shape_controls(), "rotation_projections": rotation_controls(),
                "tiny_support": tiny_support_controls()}
    bodies, entries = load_inputs()
    protected, _ = geometry(bodies, entries)
    assert protected == reconstruct_mask(bodies, entries)
    runs, _ = free_runs(bodies, protected)
    lookup = {(run["name"], i): (index, i - run["lo"]) for index, run in enumerate(runs)
              for i in range(run["lo"], run["hi"])}
    shapes = [ShapeRun(run) for run in runs]
    trials = menu(entries)
    assert all(in_body(bodies, trial) for trial in trials)
    charts = maps(bodies, entries)
    expected = make_catalogue(entries)
    brute = runpy.run_path(str(BRUTE))["brute_detector"]
    reports = {}
    with subprocess.Popen(["node", str(WRAPPER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as process:
        for law, supports, structure in (("rotation", rotation_support, runs), ("shape", shape_support, shapes)):
            records = []
            possible, catalogue_witnesses, unexcluded = [], [], []
            for trial in trials:
                fixed = all(cell not in lookup for pair in cell_pairs(trial) for cell in pair)
                info, witness = supports(bodies, trial, charts[trial.identifier], structure, lookup)
                result = {"id": trial.key, "fully_protected": fixed, **info}
                if info["status"] != "impossible":
                    unexcluded.append(trial)
                if witness is not None:
                    possible.append(trial)
                    packet = {body: glyphs.copy() for body, glyphs in bodies.items()}
                    for index, values in witness.items():
                        run = runs[index]
                        packet[run["name"]][run["lo"]:run["hi"]] = values
                    packet_checks(packet, bodies, protected, runs, law)
                    counts, statistic, _ = replay_rows(packet, [trial])
                    assert statistic == counts["hit"] == 1
                    cuts, endpoints = selector(process, packet)
                    assert cuts == direct_cuts(packet) and verify_selector(brute, packet, endpoints)
                    with_atlas = cuts == CUTS and endpoints == expected
                    if with_atlas:
                        catalogue_witnesses.append(trial)
                    result.update({"catalogue_witness": with_atlas, "packet_sha256": digest(packet),
                                   "wrap": list(zip(trial.wrap, wrap_labels(packet, trial))),
                                   "replaced_runs": witness})
                records.append(result)
            reports[law] = {
                "counts": Counter(r["status"] for r in records),
                "fully_protected": sum(r["fully_protected"] for r in records),
                "possible_ids": [trial.key for trial in possible],
                "catalogue_witness_ids": [trial.key for trial in catalogue_witnesses],
                "unconditioned_independence_upper_bound": len(select_independent([[t] for t in unexcluded])),
                "rows": records,
            }
            print(json.dumps({"law": law, **{k: v for k, v in reports[law].items() if k != "rows"}}), flush=True)
    assert process.returncode == 0
    write_receipt("support.json", {"controls": controls, "laws": reports,
                                   "wall_seconds": round(time.monotonic() - started, 6), "cap": CAP})


if __name__ == "__main__":
    main()
