"""Fresh masked training-to-holdout transfer and a dedicated 34-vs-17 contrast."""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import asdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import random
from time import perf_counter

from primary import (BULK, CLOCK_ARM, KEYS, NOTE, OUT, context, digest, load_donor, rows, utc, write, write_row)
from experiment import (ARMS, PERIODS, REGIONS, REFERENCES, PairCounter, donor_closure, make_packets, maximum,
                        prediction, region)
from phase import SPLIT, TEST, TRAIN, at_least
from audit import literal_closure, literal_counts, literal_fold


SOURCE_MODELS = ("copy_only", "neither", "clock17_copies")
PAIR_SETS = ("holdout", "transfer")
ACCESS = ("plain", "oracle")
PREFIX = "W151|transfer|"


def clock_statistics(entries):
    a, n, e, m = entries[34]
    b, k, e17, m17 = entries[17]
    assert (e, m) == (e17, m17) and k > n > 0
    harmonic = a * (k - n) - (b - a) * n, n * (k - n)
    return maximum(entries), harmonic


class TransferCounter:
    def __init__(self, cells):
        self.cells = cells
        self.left = tuple((i, t) for i in TRAIN for t in cells[i])
        self.right = tuple((i, t) for i in TEST for t in cells[i])
        raw = {name: [0, 0, 0] for name in REGIONS}
        for _, a in self.left:
            for _, b in self.right:
                dst = raw[region(a, b)]
                dst[0] += 1
                dst[1] += (a - b) % 17 == 0
                dst[2] += (a - b) % 34 == 0
        raw["all"] = [sum(raw[name][k] for name in REGIONS[1:]) for k in range(3)]
        self.geometry = raw

    def count(self, packet, families):
        left = defaultdict(list)
        right = defaultdict(list)
        roles = defaultdict(lambda: ([], []))
        for index, (cells, by_label) in enumerate(((self.left, left), (self.right, right))):
            for i, t in cells:
                label = packet[i][t]
                by_label[label].append(t)
                if (f := families.get((i, t))) is not None:
                    roles[f][index].append((t, label))
        equal = {name: [0, 0, 0] for name in REGIONS}
        for label in left.keys() & right.keys():
            for a in left[label]:
                for b in right[label]:
                    group = equal[region(a, b)]
                    group[0] += 1
                    group[1] += (a - b) % 17 == 0
                    group[2] += (a - b) % 34 == 0
        equal["all"] = [sum(equal[name][k] for name in REGIONS[1:]) for k in range(3)]
        before = {name: {p: (equal[name][k], self.geometry[name][k], equal[name][0], self.geometry[name][0])
                         for k, p in enumerate(PERIODS, 1)} for name in REGIONS}
        after = {name: {p: list(row) for p, row in group.items()} for name, group in before.items()}
        for starts, stops in roles.values():
            for a, first_label in starts:
                for b, second_label in stops:
                    equality = int(first_label == second_label)
                    for name in ("all", region(a, b)):
                        for p, row in after[name].items():
                            if (a - b) % p == 0:
                                row[0] -= equality
                                row[1] -= 1
                            row[2] -= equality
                            row[3] -= 1
        return {"plain": before,
                "oracle": {name: {p: tuple(row) for p, row in group.items()} for name, group in after.items()}}


def literal_transfer(packet, cells, families):
    counts = {v: {name: {p: [0, 0, 0, 0] for p in PERIODS} for name in REGIONS} for v in ACCESS}
    for i in range(len(cells)):
        if i not in TRAIN:
            continue
        for j in range(len(cells)):
            if j not in TEST:
                continue
            for a in cells[i]:
                for b in cells[j]:
                    va, vb = families.get((i, a)), families.get((j, b))
                    allowed = ACCESS if va is None or va != vb else ("plain",)
                    if a < SPLIT <= b or b < SPLIT <= a:
                        group = "cross"
                    elif a >= SPLIT:
                        group = "late"
                    else:
                        group = "early"
                    equal = int(packet[i][a] == packet[j][b])
                    for view in allowed:
                        for name in ("all", group):
                            for p in PERIODS:
                                row = counts[view][name][p]
                                if a % p == b % p:
                                    row[0] += equal
                                    row[1] += 1
                                row[2] += equal
                                row[3] += 1
    return {v: {name: {p: tuple(row) for p, row in period.items()} for name, period in groups.items()}
            for v, groups in counts.items()}


def literal_statistics(entries):
    e34, n34, overall_equal, overall_size = entries[34]
    e17, n17, _, _ = entries[17]
    base = Fraction(overall_equal, overall_size)
    pair = max(Fraction(e34, n34) - base, Fraction(e17, n17) - base)
    harmonic = Fraction(e34, n34) - Fraction(e17 - e34, n17 - n34)
    return pair, harmonic


class Suite:
    def __init__(self, runs):
        self.holdout = PairCounter(runs)
        self.transfer = TransferCounter(self.holdout.cells)

    def measures(self, packet, donors, verify):
        families = donor_closure(donors)
        counts = {label: counter.count(packet, families) for label, counter in
                  (("holdout", self.holdout), ("transfer", self.transfer))}
        if verify:
            assert families == dict(literal_closure(donors))
            assert counts["holdout"] == literal_counts(packet, self.holdout.cells, families)
            assert counts["transfer"] == literal_transfer(packet, self.transfer.cells, families)
        stats = {geometry: {view: clock_statistics(arm["all"]) for view, arm in group.items()}
                 for geometry, group in counts.items()}
        if verify:
            for geometry in PAIR_SETS:
                for v in ACCESS:
                    assert tuple(Fraction(*x) for x in stats[geometry][v]) == literal_statistics(
                        counts[geometry][v]["all"])
        return counts, stats, families

    def folds(self, packet, families):
        folds = {v: prediction(packet, self.holdout.cells, families if v == "oracle" else {}) for v in ACCESS}
        for v in ACCESS:
            check = literal_fold(packet, self.holdout.cells, families if v == "oracle" else {})
            assert check["winner"] == folds[v]["winner"]
            assert max(abs(x - y) for x, y in zip(check["losses"], folds[v]["losses"])) < 1e-12
        return folds


class References:
    def __init__(self, records):
        self.raw = defaultdict(list)
        for row in records:
            for geometry, access in row["stats"].items():
                for v, stats in access.items():
                    kind = 1 if row["arm"] == "clock17_copies" else 0
                    key = (row["arm"], row["rounded"], geometry, v)
                    self.raw[key].append(stats[kind])
        self.exact = {key: sorted(Fraction(*value) for value in draws) for key, draws in self.raw.items()}

    def tail_counts(self, stats, geom, access, rounded):
        counts = {}
        for arm in SOURCE_MODELS:
            target = stats[int(arm == "clock17_copies")]
            key = arm, rounded, geom, access
            expected = 1 + sum(at_least(draw, target) for draw in self.raw[key])
            exact = self.exact[key]
            assert len(exact) == REFERENCES
            assert expected == 1 + len(exact) - bisect_left(exact, Fraction(*target))
            counts[arm] = expected
        return counts


def classify(stats, folds, references, rounded):
    result = {}
    for geometry in PAIR_SETS:
        result[geometry] = {}
        for v in ACCESS:
            tails = {band: references.tail_counts(stats[geometry][v], geometry, v, band)
                     for band in (False, True)}
            calls = {}
            for mode in ("status_matched", "robust"):
                cells = [tails[rounded]] if mode == "status_matched" else list(tails.values())
                max_tail = max(item[control] for item in cells for control in ("copy_only", "neither"))
                h_tail = max(item["clock17_copies"] for item in cells)
                calls[mode] = {
                    "contrast": (34 if h_tail <= 10 else 17) if max_tail <= 10 else None,
                    "fold": folds[v]["winner"] if max_tail <= 10 else None,
                    "phase_tail_numerator": max_tail, "harmonic_tail_numerator": h_tail,
                }
            result[geometry][v] = {"tails": [tails[False], tails[True]], "calls": calls}
    return result


def frozen_protocol():
    return sha256(NOTE.read_text().split("### Follow-up A", 1)[1].split("### Follow-up B", 1)[0]
                  .split("## Results", 1)[0].encode()).hexdigest()


def generate():
    start, clock = utc(), perf_counter()
    _, sources, _, runs, proposals, _ = context()
    suite = Suite(runs)
    count_reference = 0
    with (BULK / "transfer_reference.jsonl").open("x") as references:
        for rounded in (False, True):
            rng_prefix = f"{PREFIX}ref|{int(rounded)}|"
            for index in range(REFERENCES):
                if perf_counter() - clock >= 1200:
                    raise TimeoutError("Transfer reference time cap")
                packets, donors, _ = make_packets(index, rounded, proposals, sources, rng_prefix)
                for arm in SOURCE_MODELS:
                    registered = () if arm == "neither" else donors
                    _, stats, _ = suite.measures(packets[arm], registered, verify=index < 8)
                    write_row(references, {"rounded": rounded, "index": index, "arm": arm, "stats": stats})
                    count_reference += 1
    count_tests = 0
    with ((BULK / "transfer_packets.jsonl").open("x") as packets,
          (BULK / "transfer_oracle.jsonl").open("x") as oracle,
          (BULK / "transfer_truth.jsonl").open("x") as truth):
        for index in range(KEYS):
            if perf_counter() - clock >= 1200:
                raise TimeoutError("Transfer generation time cap")
            rounded = index >= 20
            prepared, donors, _ = make_packets(index, rounded, proposals, sources, PREFIX + "test|")
            ordering = list(ARMS)
            random.Random(f"{PREFIX}test|{index}|order").shuffle(ordering)
            for arm in ordering:
                key = sha256(f"{PREFIX}test|{index}|{arm}".encode()).hexdigest()[:20]
                write_row(packets, {"case": key, "packet": prepared[arm]})
                write_row(oracle, {"case": key, "rounded": rounded,
                                   "donors": [asdict(d) for d in donors] if arm != "neither" else []})
                write_row(truth, {"case": key, "index": index, "arm": arm, "rounded": rounded})
                count_tests += 1
    write(OUT / "transfer_generation.json", {
        "start_utc": start, "end_utc": utc(), "duration": perf_counter() - clock,
        "reference_cases": count_reference, "test_cases": count_tests, "protocol_sha256": frozen_protocol(),
        "sha256": {name: digest(BULK / f"transfer_{name}.jsonl") for name in ("packets", "oracle", "truth", "reference")},
        "prefix": PREFIX, "reference_literal_replays": 48,
        "geometry": suite.transfer.geometry,
    })
    print(f"Sealed {count_reference} reference measurements and generated {count_tests} cases", flush=True)


def score():
    start, clock = utc(), perf_counter()
    _, _, _, runs, _, _ = context()
    suite = Suite(runs)
    reference = References(rows(BULK / "transfer_reference.jsonl"))
    packet_rows = rows(BULK / "transfer_packets.jsonl")
    oracle_rows = rows(BULK / "transfer_oracle.jsonl")
    scored = 0
    with (BULK / "transfer_predictions.jsonl").open("x") as output:
        for row, oracle in zip(packet_rows, oracle_rows):
            if perf_counter() - clock >= 1200:
                raise TimeoutError("Transfer scoring time cap")
            assert row["case"] == oracle["case"]
            donors = tuple(load_donor(d) for d in oracle["donors"])
            counts, stats, families = suite.measures(row["packet"], donors, verify=True)
            folds = suite.folds(row["packet"], families)
            calls = classify(stats, folds, reference, oracle["rounded"])
            write_row(output, {"case": row["case"], "counts": counts, "stats": stats, "folds": folds, "tests": calls})
            scored += 1
    write(OUT / "transfer_seal.json", {
        "start_utc": start, "end_utc": utc(), "duration": perf_counter() - clock, "scored": scored,
        "protocol_sha256": frozen_protocol(), "script_sha256": digest(Path(__file__)),
        "prediction_sha256": digest(BULK / "transfer_predictions.jsonl"),
    })


def summary(scored):
    summary = {}
    for geometry in PAIR_SETS:
        for v in ACCESS:
            for calibration in ("status_matched", "robust"):
                for rule in ("contrast", "fold"):
                    name = "|".join((geometry, v, calibration, rule))
                    values = {}
                    for arm in ARMS:
                        group = [r for r in scored if r["arm"] == arm]
                        counts = Counter(r["tests"][geometry][v]["calls"][calibration][rule] for r in group)
                        values[arm] = [counts[17], counts[34], counts[None]]
                    qualifies = all(sum(values[arm]) == KEYS and (values[arm][0 if clock == 17 else 1] >= 30
                                    if (clock := CLOCK_ARM.get(arm)) else sum(values[arm][:2]) <= 3)
                                    for arm in ARMS)
                    summary[name] = {"declarations_17_34_abstain": values, "qualified": qualifies}
    return summary


def evaluate():
    records = {row["case"]: row for row in rows(BULK / "transfer_predictions.jsonl")}
    truth = {row["case"]: row for row in rows(BULK / "transfer_truth.jsonl")}
    assert records.keys() == truth.keys()
    replayed = [dict(row, **truth[key]) for key, row in records.items()]
    result = summary(replayed)
    write(OUT / "transfer.json", {"summary": result, "rows": replayed})
    for name, receipt in result.items():
        print(name, receipt, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "score", "evaluate"))
    {"generate": generate, "score": score, "evaluate": evaluate}[parser.parse_args().stage]()


if __name__ == "__main__":
    main()
