"""Rotation-invariant forbidden shapes, without testing Eye shift values."""

import json
import random
import signal
from collections import Counter
from itertools import combinations
from math import comb
from time import perf_counter

import trial

CAPACITIES = (30, 39, 54)
SIZES = (2, 3, 4)
SEED = 2026120319807
RECEIPT = trial.ROOT / "results/work/W198/gap_certificate.json"


def signature(ranks, modulus):
    gaps = tuple(b - a for a, b in zip(ranks, ranks[1:])) + (ranks[0] + modulus - ranks[-1],)
    return min(gaps[i:] + gaps[:i] for i in range(len(ranks)))


def anchored_membership(shape, allowed, modulus):
    differences = [value - shape[0] for value in shape[1:]]
    return any(all((anchor + difference) % modulus in allowed for difference in differences) for anchor in allowed)


def supports():
    inventories = (frozenset(trial.ALPHABET_HEAD), trial.ALLOWED,
                   trial.ALLOWED | frozenset(char for char in trial.ALPHABET if char.islower()))
    reference = None
    for word in trial.KEYWORDS:
        chart_from_trial = trial.keyed_chart(word)
        chart_from_replay = trial.replay.disk(word)
        levels = {}
        for capacity, inventory in zip(CAPACITIES, inventories):
            ranks = {i for i, char in enumerate(chart_from_trial) if char in inventory}
            replayed = {chart_from_replay.index(char) for char in inventory}
            assert ranks == replayed and len(ranks) == capacity
            levels[capacity] = ranks
        if reference is not None:
            assert levels == reference
        reference = levels
    return reference


def build_tables(allowed):
    return {k: {signature(selection, 83) for selection in combinations(sorted(allowed), k)} for k in SIZES}


def qualify_tiny():
    checked = 0
    for modulus in (5, 7):
        for cap in range(2, modulus):
            for pool in combinations(range(modulus), cap):
                allowed = set(pool)
                for k in SIZES:
                    signatures = {signature(shape, modulus) for shape in combinations(pool, k)}
                    for query in combinations(range(modulus), k):
                        assert (signature(query, modulus) in signatures) == anchored_membership(query, allowed, modulus)
                        checked += 1
    return checked


def measure_row(values, supports_by_size, tables):
    counts = Counter(values)
    data = {cap: {"details": {k: {"count": 0, "first": None} for k in SIZES},
                  "occupied": set(), "packing": [], "outside_lower": 0} for cap in tables}
    for k in SIZES:
        tested_caps = [cap for cap in tables if len(tables[cap][k]) < comb(83, k) // 83]
        if not tested_caps:
            continue
        for raw in combinations(sorted(counts), k):
            fingerprint = signature(raw, 83)
            for cap in tested_caps:
                if fingerprint in tables[cap][k]:
                    continue
                state = data[cap]
                record = state["details"][k]
                record["count"] += 1
                if record["first"] is None:
                    assert not anchored_membership(raw, supports_by_size[cap], 83)
                    record["first"] = raw
                if state["occupied"].isdisjoint(raw):
                    assert not anchored_membership(raw, supports_by_size[cap], 83)
                    state["occupied"].update(raw)
                    charge = min(counts[rank] for rank in raw)
                    state["packing"].append({"ranks": raw, "charge": charge})
                    state["outside_lower"] += charge
    for state in data.values():
        state.pop("occupied")
    return data


def plant_packet(allowed, impossible, case, rng):
    placement = case % 2
    positive = {}
    edited = {}
    known_outside = 0
    for panel_index, panel in enumerate(trial.PANELS):
        correct, faulted = [], []
        frame = rng.randrange(83)
        for index, width in enumerate((7 + panel_index % 3, 12, 8, 6 + case % 5)):
            rotation = rng.randrange(83)
            chart_slots = rng.choices(sorted(allowed), k=width)
            raw = [(slot + rotation) % 83 for slot in chart_slots]
            if impossible is not None:
                test = list(impossible) + raw[len(impossible):]
            else:
                test = [((chart_slots[0] + rotation + 1) % 83)] + raw[1:]
            known_outside += sum((value - rotation) % 83 not in allowed for value in test)
            marker = rng.randrange(83)
            raw.insert(placement, marker)
            test.insert(placement, marker)
            correct.append(tuple(raw) if index else (frame,) + tuple(raw))
            faulted.append(tuple(test) if index else (frame,) + tuple(test))
        positive[panel] = tuple(correct)
        edited[panel] = tuple(faulted)
    positive_rows = [values(row, placement) for packet in positive.values() for row in trial.body_rows(packet)]
    edited_rows = [values(row, placement) for packet in edited.values() for row in trial.body_rows(packet)]
    assert len(positive_rows) == len(edited_rows) == 36
    return positive_rows, edited_rows, known_outside


def values(row, placement):
    return tuple(value for index, value in enumerate(row) if index != placement)


def qualification(allowed, tables, rng):
    summary = {}
    for cap, table in tables.items():
        impossible = None
        for k in SIZES:
            if len(table[k]) < comb(83, k) // 83:
                impossible = next(shape for shape in combinations(range(83), k) if signature(shape, 83) not in table[k])
                break
        positive_cells = edited_rows_detected = 0
        for case in range(24):
            control, edited, known = plant_packet(allowed[cap], impossible, case, rng)
            measured = [measure_row(row, {cap: allowed[cap]}, {cap: table})[cap] for row in control]
            assert all(not data["outside_lower"] and not any(x["count"] for x in data["details"].values()) for data in measured)
            positive_cells += sum(map(len, control))
            faulted = [measure_row(row, {cap: allowed[cap]}, {cap: table})[cap] for row in edited]
            assert sum(data["outside_lower"] for data in faulted) <= known
            if impossible is not None:
                assert all(data["outside_lower"] for data in faulted)
            edited_rows_detected += sum(bool(data["outside_lower"]) for data in faulted)
        summary[cap] = {"positive_packets": 24, "positive_cells": positive_cells, "edited_packets": 24,
                        "impossible_control_shape": impossible, "edited_rows_detected": edited_rows_detected}
    return summary


def main():
    signal.alarm(300)
    started = perf_counter()
    allowed = supports()
    tables = {cap: build_tables(ranks) for cap, ranks in allowed.items()}
    control = {"tiny": qualify_tiny(), "packets": qualification(allowed, tables, random.Random(SEED))}
    panels = trial.load_csv(trial.CSV.read_bytes())
    results = {}
    for placement, mode in enumerate(("row", "late")):
        results[mode] = {}
        for name, raw in panels.items():
            results[mode][name] = [measure_row(values(row, placement), allowed, tables) for row in trial.body_rows(raw)]
    summary = {}
    for mode, bodies in results.items():
        summary[mode] = {}
        for cap in CAPACITIES:
            lower = {name: sum(row[cap]["outside_lower"] for row in rows) for name, rows in bodies.items()}
            forbiddens = {k: sum(row[cap]["details"][k]["count"] for rows in bodies.values() for row in rows) for k in SIZES}
            summary[mode][cap] = {"outside_by_body": lower, "minimum_pair_outside": min(a + b for a, b in combinations(lower.values(), 2)),
                                  "forbidden_counts": forbiddens}
    receipt = {"seed": SEED, "support_ranks": {cap: sorted(ranks) for cap, ranks in allowed.items()},
               "signature_counts": {cap: {k: len(v) for k, v in table.items()} for cap, table in tables.items()},
               "universe_counts": {k: comb(83, k) // 83 for k in SIZES}, "controls": control,
               "results": results, "summary": summary, "seconds": perf_counter() - started}
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"controls": control, "summary": summary, "seconds": receipt["seconds"]}))


if __name__ == "__main__":
    main()
