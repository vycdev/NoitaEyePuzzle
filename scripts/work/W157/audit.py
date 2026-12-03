"""Standalone replay of W157's retained joint certificates and witnesses."""

from collections import Counter
import csv
from functools import lru_cache
import hashlib
from itertools import combinations
import json
from pathlib import Path
import resource
import subprocess
import time

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W157"
LENGTHS = (35, 37)
CAP_CPU = 160


def read(name):
    return json.loads((RESULTS / f"{name}.json").read_text())


def csv_times():
    names = tuple(f"{side}{ordinal}" for ordinal in range(1, 5) for side in ("east", "west"))
    rows = {name: {} for name in names}
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as file:
        for record in csv.DictReader(file):
            name = record["message"]
            if name in rows:
                rows[name][int(record["index"])] = int(record["digits_base5"], 5)
    hold = rows[names[0]][1]
    snapshots = {x: set() for x in range(83) if x != hold}
    lengths = []
    for row in rows.values():
        if row[1] != hold:
            raise ValueError("Common first card disagrees")
        order = list(range(83))
        heights = [row[index] for index in range(2, len(row))]
        lengths.append(len(heights))
        for tick, label in enumerate(heights):
            position = order.index(label)
            if position == hold:
                raise ValueError("Forbidden hold selection")
            snapshots[position].add(tick)
            order[position], order[hold] = order[hold], order[position]
    return hold, snapshots, lengths


class Access:
    def __init__(self, ticks, labels, budgets):
        self.labels = labels
        self.n = len(labels)
        self.budgets = budgets
        self.residues = [
            [sorted(set(t % length for t in ticks[label])) for label in labels] for length in LENGTHS
        ]
        self.placed = [
            [[frozenset((residue + shift) % length for residue in seq) for shift in range(length)]
             for seq in residues]
            for length, residues in zip(LENGTHS, self.residues)
        ]

    @lru_cache(maxsize=None)
    def fits(self, group, occupants):
        a, b = occupants[:2]
        placed = self.placed[group]
        budget = self.budgets[group]
        for s in range(1, LENGTHS[group]):
            used = placed[a][0] | placed[b][s]
            if len(used) > budget:
                continue
            if len(occupants) == 2:
                return True
            for t in range(1, LENGTHS[group]):
                if t != s and len(used | placed[occupants[2]][t]) <= budget:
                    return True
        return False

    def columns(self, group, labels):
        return {x + group * self.n: 1 for x in labels}

    def row(self, key, fixes):
        kind, group, *xs = key
        if group not in (0, 1):
            raise ValueError("Unknown group in certificate")
        if kind == "disjoint":
            label, = xs
            if not 0 <= label < self.n:
                raise ValueError("Unknown label in disjointness row")
            return {label: 1, label + self.n: 1}, 1
        if kind in ("fix", "box", "size"):
            if kind == "fix":
                position, value = xs
                if fixes.get(position) != value or value not in (0, 1):
                    raise ValueError("Unbound binary branch assumption")
                return {position: 1 - 2 * value}, -value
            if kind == "box":
                position, sign = xs
                if not 0 <= position < self.n * 2 or sign not in (-1, 1):
                    raise ValueError("Invalid box constraint")
                return {position: sign}, int(sign == 1)
            sign, = xs
            if sign not in (-1, 1):
                raise ValueError("Invalid group-size constraint")
            return {x: sign for x in self.columns(group, range(self.n))}, sign * LENGTHS[group]
        if kind == "residue":
            residue, = xs
            if not 0 <= residue < LENGTHS[group]:
                raise ValueError("Invalid clock residue")
            return self.columns(group, (x for x, residues in enumerate(self.residues[group]) if residue in residues)), self.budgets[group]

        if xs != sorted(set(xs)) or any(not 0 <= x < self.n for x in xs):
            raise ValueError("Invalid certificate occupant")
        if kind == "single" and len(xs) == 1:
            if len(self.residues[group][xs[0]]) <= self.budgets[group]:
                raise ValueError("Compatible singleton")
            return self.columns(group, xs), 0
        if kind in ("pair", "clique") and (len(xs) == 2 if kind == "pair" else len(xs) >= 3):
            if any(self.fits(group, subset) for subset in combinations(xs, 2)):
                raise ValueError("Compatible pair in conflict row")
            return self.columns(group, xs), 1
        if kind in ("triple", "block") and (len(xs) == 3 if kind == "triple" else len(xs) >= 4):
            if any(self.fits(group, subset) for subset in combinations(xs, 3)):
                raise ValueError("Compatible triple in conflict row")
            return self.columns(group, xs), 2
        raise ValueError("Invalid projected inequality")

    def verify(self, node, fixes, counts):
        if "cut" not in node:
            col = node["column"]
            if col in fixes or not 0 <= col < 2 * self.n or len(node["children"]) != 2:
                raise ValueError("Incomplete binary split")
            for value, child in enumerate(node["children"]):
                self.verify(child, {**fixes, col: value}, counts)
            counts["splits"] += 1
            return
        cut = node["cut"]
        terms = [0] * (2 * self.n)
        ceiling = 0
        for weight, key in cut["rows"]:
            if type(weight) is not int or weight <= 0:
                raise ValueError("Nonpositive proof multiplier")
            coefficients, bound = self.row(key, fixes)
            for column, value in coefficients.items():
                terms[column] += weight * value
            ceiling += weight * bound
            counts[f"row_{key[0]}"] += 1
        minimum = sum(min(0, score) for score in terms)
        if minimum <= ceiling or cut["box_lower"] != minimum or cut["integer_upper"] != ceiling:
            raise ValueError("No exact weighted contradiction")
        counts["terminal_cuts"] += 1

    def witness(self, lists):
        if len(lists) != 2 or set(lists[0]) & set(lists[1]):
            raise ValueError("Witness shares a label between groups")
        output = 0
        for group, (labels, length, budget) in enumerate(zip(lists, LENGTHS, self.budgets)):
            indices = tuple(sorted(self.labels.index(label) for label in labels))
            if len(indices) != length or len(set(indices)) != length:
                raise ValueError("Witness violates group size")
            counts = Counter(r for x in indices for r in self.residues[group][x])
            if max(counts.values(), default=0) > budget or any(len(self.residues[group][x]) > budget for x in indices):
                raise ValueError("Witness violates residue capacity")
            for arity in (2, 3):
                for selected in combinations(indices, arity):
                    if not self.fits(group, selected):
                        raise ValueError("Witness contains incompatible local occupants")
                    output += 1
        return output


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (CAP_CPU, CAP_CPU))
    started, wall = time.process_time(), time.monotonic()
    hold, times, lengths = csv_times()
    primary = read("primary")["normalization"]
    if (hold, lengths, {str(x): sorted(ticks) for x, ticks in times.items()}) != (
        primary["hold"], primary["suffix_lengths"], primary["time_sets"],
    ):
        raise ValueError("Standalone replay disagrees on the frame")
    labels = sorted(times)
    root = read("cliques")
    close = read("blocks")
    frontier = read("joint_frontier")
    full = read("full_triples")
    rows = [root, *close["rows"], *frontier["rows"], *full["rows"]]
    audits = []
    for row in rows:
        mode = row["status"]
        proof = row.get("proof")
        witness = row.get("witness")
        data = {"budgets": row["budgets"], "stage_status": mode}
        reader = Access(times, labels, row["budgets"])
        if proof:
            checks = Counter()
            reader.verify(proof, {}, checks)
            sha = hashlib.sha256(json.dumps(proof, separators=(",", ":")).encode()).hexdigest()
            expected = row.get("proof_sha256") or row["rounds"][-1]["proof_sha256"]
            if sha != expected:
                raise ValueError("Certificate digest mismatch")
            data.update(proof_sha256=sha, checked=dict(checks))
        elif witness:
            data["checked_witness_pairs_and_triples"] = reader.witness(witness)
        audits.append(data)

    original = root["proof"]
    bad = json.loads(json.dumps(original))
    first = bad
    while "cut" not in first:
        first = first["children"][0]
    first["cut"]["rows"][0][0] = -1
    try:
        Access(times, labels, root["budgets"]).verify(bad, {}, Counter())
    except ValueError:
        pass
    else:
        raise ValueError("Standalone checker accepted a corrupted proof")

    stamp = subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()
    record = {"utc": stamp, "retained": audits, "frame_coverage": len(times), "corrupted_proof_rejected": True,
              "cpu_seconds": time.process_time() - started, "wall_seconds": time.monotonic() - wall}
    with (RESULTS / "audit.json").open("x", encoding="utf-8") as file:
        json.dump(record, file, indent=2)
        file.write("\n")
    print(json.dumps({"proofs": sum("checked" in row for row in audits),
                      "witnesses": sum("checked_witness_pairs_and_triples" in row for row in audits)}))


if __name__ == "__main__":
    main()
