"""Seek synthetic compatibility witnesses with at most 27 inverse source cells."""

import argparse
import hashlib
import json
import math
import random
import signal
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from time import perf_counter

from joint import (MENU, ROOT, complete_chart, graph_components, literal_verify, solve_chart,
                   stage)
from registration_replay import coordinate_edges, replay_setting, reproduce_plant, wire_by_source_slot


NOTE = ROOT / "notes/work/WORK_W103.md"
TITLE = "### Follow-up 5 — Ask for legal source banks as well as chart witnesses\n"
SUBWINDOWS = ROOT / "results/work/W103/subwindows.json"
JOINT = ROOT / "results/work/W103/joint.json"
RECEIPT = ROOT / "results/work/W103/source_bank.jsonl"
SEED_START = 2026120350000
TEMPERATURES = [4.5 * (0.075 / 4.5) ** (i / 99) for i in range(100)]
FACTORS = (25, 5, 1)


def word_value(term, colors):
    a, b, c = term
    return 25 * colors[a] + 5 * colors[b] + colors[c]


class State:
    def __init__(self, outputs, sources, colors):
        self.terms = outputs + sources
        self.out_count = len(outputs)
        self.colors = list(colors)
        self.codes = [word_value(term, colors) for term in self.terms]
        self.counts = [[0] * 125 for _ in range(2)]
        encoded_updates = [[] for _ in colors]
        for i, (term, code) in enumerate(zip(self.terms, self.codes)):
            layer = int(i >= self.out_count)
            self.counts[layer][code] += 1
            weights = defaultdict(int)
            for variable, factor in zip(term, FACTORS):
                weights[variable] += factor
            for variable, weight in weights.items():
                encoded_updates[variable].append((i, weight, layer))
        self.updates = tuple(tuple(items) for items in encoded_updates)
        self.unique = [sum(count > 0 for count in histogram) for histogram in self.counts]

    def set_digit(self, variable, value):
        delta = value - self.colors[variable]
        if not delta:
            return
        self.colors[variable] = value
        for i, weight, layer in self.updates[variable]:
            before = self.codes[i]
            after = before + delta * weight
            self.codes[i] = after
            counts = self.counts[layer]
            counts[before] -= 1
            self.unique[layer] -= counts[before] == 0
            self.unique[layer] += counts[after] == 0
            counts[after] += 1

    def energy(self):
        return 9 * (self.out_count - self.unique[0]) + self.unique[1]

    def audit(self):
        codes = [word_value(term, self.colors) for term in self.terms]
        assert self.codes == codes
        counts = [Counter(codes[:self.out_count]), Counter(codes[self.out_count:])]
        for layer, expected in enumerate(counts):
            assert self.counts[layer] == [expected[i] for i in range(125)]
            assert self.unique[layer] == len(expected)
        assert self.energy() == 9 * (self.out_count - len(counts[0])) + len(counts[1])


def anneal(outputs, sources, initial, seed):
    rng = random.Random(seed)
    class_count = len(initial)
    best = None
    best_support = 79
    proposals = 0
    audits = 0
    for restart in range(6):
        if restart % 2:
            colors = [rng.randrange(5) for _ in initial]
        elif restart:
            colors = best
        else:
            colors = initial
        state = State(outputs, sources, colors)
        state.audit()
        audits += 1
        unique_out, support = state.unique
        if unique_out == len(outputs) and support < best_support:
            best_support, best = support, state.colors[:]
        if best_support <= 27:
            return best, best_support, proposals, audits
        energy = state.energy()
        for temperature in TEMPERATURES:
            for _ in range(2500):
                proposals += 1
                a = rng.randrange(class_count)
                old_a = state.colors[a]
                b = None
                if proposals % 16 == 0:
                    b = rng.randrange(class_count)
                    old_b = state.colors[b]
                    state.set_digit(a, old_b)
                    state.set_digit(b, old_a)
                else:
                    new_a = (old_a + rng.randrange(1, 5)) % 5
                    state.set_digit(a, new_a)
                change = state.energy() - energy
                if change <= 0 or rng.random() < math.exp(-change / temperature):
                    energy += change
                    unique_out, support = state.unique
                    if unique_out == len(outputs) and support < best_support:
                        best_support, best = support, state.colors[:]
                        if support <= 27:
                            state.audit()
                            return best, best_support, proposals, audits + 1
                else:
                    state.set_digit(a, old_a)
                    if b is not None:
                        state.set_digit(b, old_b)
                if proposals % 25000 == 0:
                    assert energy == state.energy()
                    state.audit()
                    audits += 1
    return best, best_support, proposals, audits


def coordinate_problem(rows, periods, pair, shift, active):
    wires = [wire_by_source_slot(row, period) for row, period in zip(rows, periods)]
    edges = [coordinate_edges(wires, pair[n - 1], n, shift) for n in active]
    assert not stage(edges)["rejected"]
    components = graph_components(edges)
    used = sorted(set().union(*map(set, rows)))
    indexes = {}
    outputs = [tuple(indexes.setdefault(components[label, axis], len(indexes))
                     for axis in range(3)) for label in used]
    sources = [tuple(indexes[components[wire[pos, axis]]] for axis in range(3))
               for wire in wires for pos in range(len(rows[0]))]
    return used, outputs, sources


def starting_digits(labels, outputs, chart):
    by_component = {}
    for label, term in zip(labels, outputs):
        for axis, variable in enumerate(term):
            digit = chart[label][axis]
            assert by_component.setdefault(variable, digit) == digit
    return [by_component[i] for i in range(len(by_component))]


def tiny_audit():
    outputs = [(0, 1, 2), (3, 1, 4), (5, 1, 4)]
    sources = [(0, 3, 0), (3, 5, 1), (2, 4, 5), (1, 1, 5)]
    minimum = float("inf")
    legal = 0
    transitions = 0
    for digits in product(range(2), repeat=6):
        state = State(outputs, sources, digits)
        state.audit()
        chart = {tuple(digits[i] for i in term) for term in outputs}
        bank = {tuple(digits[i] for i in term) for term in sources}
        assert state.unique == [len(chart), len(bank)]
        if len(chart) == len(outputs):
            legal += 1
            minimum = min(minimum, len(bank))
        for variable, original in enumerate(digits):
            state.set_digit(variable, 1 - original)
            state.audit()
            state.set_digit(variable, original)
            state.audit()
            transitions += 2
        for a, b in ((0, 1), (2, 3), (4, 5)):
            state.set_digit(a, digits[b])
            state.set_digit(b, digits[a])
            state.audit()
            state.set_digit(a, digits[a])
            state.set_digit(b, digits[b])
            state.audit()
            transitions += 4
    return {"assignments": 64, "audited_transitions": transitions,
            "legal_charts": legal, "minimum_source_support": minimum}


def ordered_cases():
    planted = json.loads(SUBWINDOWS.read_text())
    joint = json.loads(JOINT.read_text())
    stages = ("first", "second", "union")
    reports = {(case["seed"], case["menu_index"]): case["stages"] for case in joint["rivals"]}
    frozen = planted["layout"]["selected"]
    candidates = dict(frozen["menu"])
    for packet in planted["packets"]:
        if not packet["selected"]:
            continue
        seed = packet["seed"]
        rows = tuple(map(tuple, packet["ciphertext"]))
        yield (seed, None, "truth", rows, (3, 5, 7), frozen["tracts"], 0, (1, 2), None)
        for i in packet["selected"]:
            periods, shift = MENU[i]
            for name, active in zip(stages, ((1,), (2,), (1, 2))):
                stage_report = reports[seed, i][name]
                if stage_report["status"] == "chart":
                    chart = tuple(map(tuple, stage_report["chart"]))
                    yield (seed, i, name, rows, periods, candidates[i], shift, active, chart)


def process_case(index, case):
    seed, i, name, rows, periods, pair, shift, active, chart = case
    labels, outputs, sources = coordinate_problem(rows, periods, pair, shift, active)
    start = perf_counter()
    if name == "truth":
        _, known = reproduce_plant(seed, pair, rows)
        planted_support = literal_verify(rows, periods, tuple(known), pair, shift, active)
        assert planted_support <= 27
        status, triples, _ = solve_chart(outputs, 5, 2026120359000 + index)
        assert status == "chart"
        chart = complete_chart(labels, triples)
        assert chart != tuple(known)
    else:
        planted_support = None
    starting_support = literal_verify(rows, periods, chart, pair, shift, active)
    initial = starting_digits(labels, outputs, chart)
    best, support, proposals, audits = anneal(outputs, sources, initial, SEED_START + index)
    witness = complete_chart(labels, [tuple(best[v] for v in term) for term in outputs])
    assert literal_verify(rows, periods, witness, pair, shift, active) == support
    return {"index": index, "seed": seed, "menu_index": i, "stage": name,
            "status": "witness" if support <= 27 else "UNKNOWN", "best_chart": witness,
            "starting_support": starting_support, "best_support": support,
            "planted_support": planted_support, "proposals": proposals, "audits": audits,
            "wall_seconds": perf_counter() - start}


def independently_verify(case, record):
    seed, i, name, rows, periods, pair, shift, active, _ = case
    assert (seed, i, name) == (record["seed"], record["menu_index"], record["stage"])
    chart = list(map(tuple, record["best_chart"]))
    assert len(chart) == len(set(chart)) == 83 and set(chart) <= set(product(range(5), repeat=3))
    decoded, _, diagnostics = replay_setting(rows, chart, periods, pair, shift)
    from scripts.work.W103.replay import reencode

    assert tuple(reencode(row, period, chart) for row, period in zip(decoded, periods)) == rows
    assert all(diagnostics["known_chart_mismatches"][n - 1] == 0 for n in active)
    support = len(set().union(*map(set, decoded)))
    assert support == record["best_support"] <= record["starting_support"]
    assert (support <= 27) == (record["status"] == "witness")
    if record["status"] == "UNKNOWN":
        assert record["proposals"] == 1500000
    return support


def pins():
    protocol = NOTE.read_text().split(TITLE, 1)[1]
    protocol = protocol.split("\n## Results", 1)[0].split("\n### Follow-up", 1)[0].rstrip()
    sources = (Path(__file__), Path(__file__).with_name("joint.py"), SUBWINDOWS, JOINT)
    return {"protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
            "source_and_input_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                        for p in sources}}


def write_record(record):
    print(json.dumps(record, separators=(",", ":"), allow_nan=False), flush=True)


def replay(cases, tiny):
    rows = [json.loads(line) for line in RECEIPT.read_text().splitlines()]
    assert rows[0] == {**pins(), "cases": len(cases), "tiny": tiny}
    complete = "total_wall_seconds" in rows[-1]
    records = rows[1:-1] if complete else rows[1:]
    assert len(records) <= len(cases)
    if complete:
        assert len(records) == len(cases)
    counts = defaultdict(Counter)
    supports = defaultdict(list)
    dual = defaultdict(set)
    gained = {(r["seed"], r["menu_index"]) for r in json.loads(JOINT.read_text())["rivals"]
              if r["minimal_witness"]}
    for index, (case, record) in enumerate(zip(cases, records)):
        assert index == record["index"]
        support = independently_verify(case, record)
        counts[record["stage"]][record["status"]] += 1
        supports[record["stage"]].append(support)
        identity = (record["seed"], record["menu_index"])
        if record["status"] == "witness" and identity in gained:
            dual[identity].add(record["stage"])
    both = [key for key, stages in dual.items() if stages == {"first", "second"}]
    write_record({"completed": complete, "checked": len(records), "counts": counts,
                  "support_ranges": {stage: [min(values), max(values)] for stage, values in supports.items()},
                  "both_bank_witness_union_collision": len(both),
                  "stronger_packets": len({seed for seed, _ in both}),
                  "objective_proposals": sum(record["proposals"] for record in records),
                  "full_objective_audits": sum(record["audits"] for record in records),
                  "wall_seconds": rows[-1].get("total_wall_seconds")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    signal.alarm(900)
    started = perf_counter()
    tiny = tiny_audit()
    cases = list(ordered_cases())
    if args.replay:
        replay(cases, tiny)
    else:
        write_record({**pins(), "cases": len(cases), "tiny": tiny})
        for i, case in enumerate(cases):
            write_record(process_case(i, case))
        write_record({"total_wall_seconds": perf_counter() - started})


if __name__ == "__main__":
    main()
