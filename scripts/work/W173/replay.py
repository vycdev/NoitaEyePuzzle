"""Standalone literal checker for W173 weighted membership contradictions."""

from collections import Counter
from functools import lru_cache
from itertools import combinations
import json
import sys
import time

from placement import LENGTHS, MENU, LiteralOrbit, OUTPUT, sha, stamp, write
from audit import Access, csv_times


class QuartetAccess(Access):
    def __init__(self, ticks, labels, budgets, deadline=float("inf")):
        super().__init__(ticks, labels, budgets)
        series = [ticks[label] for label in labels]
        self.literal = [LiteralOrbit(series, length) for length in LENGTHS]
        self.deadline = deadline
        self.checked = Counter()

    def verify(self, node, fixes, counts):
        if time.process_time() >= self.deadline:
            raise TimeoutError("standalone proof CPU cap")
        return super().verify(node, fixes, counts)

    @lru_cache(maxsize=None)
    def blocks_quartet(self, group, chosen):
        if time.process_time() >= self.deadline:
            raise TimeoutError("standalone quartet replay CPU cap")
        if any(not self.fits(group, triple) for triple in combinations(chosen, 3)):
            self.checked["quartets_with_literal_triple_conflict"] += 1
            return True
        self.checked["quartets_literal_enumeration"] += 1
        return self.literal[group].exhaust(chosen, self.budgets[group]) is None

    def row(self, key, fixes):
        kind, group, *labels = key
        if kind not in {"quartet", "quartet_block"}:
            return super().row(key, fixes)
        if (group not in (0, 1) or labels != sorted(set(labels)) or
                any(not 0 <= label < self.n for label in labels) or
                len(labels) < 4 + (kind == "quartet_block") or
                (kind == "quartet" and len(labels) != 4)):
            raise ValueError("Invalid quartet row")
        if any(not self.blocks_quartet(group, chosen) for chosen in combinations(labels, 4)):
            raise ValueError("Quartet proof row admits a legal placement")
        return self.columns(group, labels), 3


def check_prior_frontier():
    from anchored import AnchoredProjection
    from audit import read
    from subsets import Projection, paired_orbits

    hold, times, lengths = csv_times()
    recorded = read("primary")["normalization"]
    if (hold, lengths, {str(x): sorted(ticks) for x, ticks in times.items()}) != (
        recorded["hold"], recorded["suffix_lengths"], recorded["time_sets"],
    ):
        raise ValueError("Prior frontier uses a different Eye framing")
    if not all(times.values()):
        raise ValueError("Short-cycle cost premise needs all labels observed")
    parities = Counter(tuple(sorted({tick % 2 for tick in ticks})) for ticks in times.values())
    if parities[(0,)] != 0:
        raise ValueError("Length-2 cost premise changed")

    series = [times[label] for label in sorted(times)]
    expected_35 = next(row for row in read("anchored")["cells"] if row["length"] == 35)
    expected_37 = next(row for row in read("subsets")["groups"]["37"]["pair_and_triple"]["rows"]
                       if row["ceiling"] == 14)
    local = []
    for (length, expected) in zip(LENGTHS, (expected_35, expected_37)):
        orbit, literal = paired_orbits(series, length)
        search = (AnchoredProjection(orbit, literal, length, 14) if length == 35
                  else Projection(orbit, literal, length, 14, True))
        row = search.solve()
        if (row["status"] != "INFEASIBLE_PROJECTION" or
                row["proof_sha256"] != expected["proof_sha256"]):
            raise ValueError("Prior length-specific floor did not independently replay")
        local.append({"length": length, **row})

    links = [read("cliques"), *read("blocks")["rows"], *read("joint_frontier")["rows"]]
    coverage = {}
    for row in links:
        budgets = tuple(row["budgets"])
        if sum(budgets) > 34 or row["status"] != "INFEASIBLE_PROJECTION":
            continue
        counts = Counter()
        Access(times, sorted(times), budgets).verify(row["proof"], {}, counts)
        coverage[budgets] = dict(counts)
    required = {(first, total - first) for total in range(30, 35) for first in range(15, total - 14)}
    if len(coverage) != len(required) - len(MENU) or set(coverage) | set(MENU) != required:
        raise ValueError("Prior certificates do not cover the expected total-44 frontier")
    return {"prior_joint_cells": len(coverage), "prior_terminal_cuts": sum(
        row["terminal_cuts"] for row in coverage.values()), "candidate_total_44_splits": list(MENU),
        "local_floors": local, "even_only": parities[(0,)], "odd_only": parities[(1,)], "frame": lengths}


def small_integer_contradiction(access, proof, scale):
    terms = [0] * (2 * access.n)
    upper = 0
    for saved, key in proof["cut"]["rows"]:
        weight = (scale * saved + 500_000) // 1_000_000
        if weight <= 0:
            raise ValueError("Rescaled certificate lost a required row")
        coefficients, bound = access.row(key, {})
        for column, value in coefficients.items():
            terms[column] += weight * value
        upper += weight * bound
    lower = sum(min(0, score) for score in terms)
    if lower <= upper:
        raise ValueError("Rescaled rows do not imply an exact contradiction")
    return {"box_lower": lower, "integer_upper": upper}


def rows_used(node):
    if "cut" in node:
        yield from (key for _, key in node["cut"]["rows"])
    else:
        for child in node["children"]:
            yield from rows_used(child)


def replay_one_side(case, times, budgets):
    reports = []
    path = OUTPUT / f"one_side_{case}.json"
    for arm in json.loads(path.read_text())["arms"]:
        retained = LENGTHS.index(arm["retained_length"])
        report = {key: arm[key] for key in ("retained_length", "status")}
        if arm["status"] == "INFEASIBLE_PROJECTION":
            rows = list(rows_used(arm["proof"]))
            for kind, group, *_ in rows:
                if kind in ("quartet", "quartet_block") and group != retained:
                    raise ValueError("Ablation certificate used an omitted quartet inequality")
            audit = QuartetAccess(times, sorted(times), budgets)
            counts = Counter()
            audit.verify(arm["proof"], {}, counts)
            report.update(rows=dict(counts), quartets=dict(audit.checked),
                          uses_disjointness=any(row[0] == "disjoint" for row in rows))
        elif arm["status"] == "FEASIBLE_ONE_CYCLE_PROJECTION":
            Access(times, sorted(times), budgets).witness(arm["witness"])
            length = LENGTHS[retained]
            literal = LiteralOrbit([times[label] for label in arm["witness"][retained]], length)
            if any(literal.exhaust(chosen, budgets[retained]) is None
                   for chosen in combinations(range(length), 4)):
                raise ValueError("One-sided witness fails literal replay")
        reports.append(report)
    return {"receipt_sha256": sha(path), "arms": reports}


def replay_without_disjointness():
    _, times, _ = csv_times()
    labels = sorted(times)
    source = OUTPUT / "no_competition.json"
    original = json.loads(source.read_text())
    reports = []
    for row, budgets in zip(original["rows"], MENU, strict=True):
        high = budgets.index(19)
        if tuple(row["budgets"]) != budgets:
            raise ValueError("Relaxed audit row has an unexpected split")
        report = {"budgets": budgets, "status": row["status"]}
        if row["status"] == "FEASIBLE_WITHOUT_DISJOINTNESS":
            lists = row["witness"]
            lower = Access(times, labels, budgets)
            for group, (members, length, ceiling) in enumerate(zip(lists, LENGTHS, budgets, strict=True)):
                indices = tuple(sorted(labels.index(label) for label in members))
                if len(indices) != length or len(set(indices)) != length:
                    raise ValueError("Relaxed membership does not fill the cycle")
                counts = Counter(r for label in indices for r in lower.residues[group][label])
                if max(counts.values()) > ceiling:
                    raise ValueError("Relaxed membership exceeds a residue budget")
                if any(not lower.fits(group, pick) for pick in combinations(indices, 3)):
                    raise ValueError("Relaxed membership violates a triple constraint")
            literal = LiteralOrbit([times[label] for label in lists[high]], LENGTHS[high])
            checked = 0
            for chosen in combinations(range(LENGTHS[high]), 4):
                if literal.exhaust(chosen, budgets[high]) is None:
                    raise ValueError("Relaxed membership fails an exact quartet")
                checked += 1
            report.update(checked_quartets=checked, shared_labels=len(set(lists[0]) & set(lists[1])))
        elif row["status"] == "INFEASIBLE_PROJECTION":
            if any(key[0] == "disjoint" for key in rows_used(row["proof"])):
                raise ValueError("Relaxed proof uses an omitted condition")
            counters = Counter()
            QuartetAccess(times, labels, budgets).verify(row["proof"], {}, counters)
            report.update(checked_rows=dict(counters))
        reports.append(report)
    return {"source_sha256": sha(source), "rows": reports}


def main():
    started = time.process_time()
    prior_path = OUTPUT / "prior_replay.json"
    if sys.argv[1:] == ["prior"]:
        prior = check_prior_frontier()
        prior.update(utc=stamp(), cpu_seconds=time.process_time() - started)
        write(prior_path, prior)
        print(json.dumps(prior), flush=True)
        return
    if sys.argv[1:] == ["no-competition"]:
        report = replay_without_disjointness()
        report.update(utc=stamp(), cpu_seconds=time.process_time() - started)
        write(OUTPUT / "no_competition_replay.json", report)
        print(json.dumps(report), flush=True)
        return
    prior = json.loads(prior_path.read_text())
    _, times, _ = csv_times()
    reports = []
    for index, budgets in enumerate(MENU):
        source = OUTPUT / f"alternate_{index}.json"
        row = json.loads(source.read_text())
        if index == 0 and row["status"] == "UNKNOWN":
            reduced = OUTPUT / "reduced_0.json"
            if reduced.exists():
                source = reduced
                row = json.loads(source.read_text())
        if tuple(row["budgets"]) != budgets:
            raise ValueError("Alternate receipt carries the wrong ceiling pair")
        contradiction = None
        if row["status"] == "INFEASIBLE_PROJECTION":
            access = QuartetAccess(times, sorted(times), budgets)
            counts = Counter()
            access.verify(row["proof"], {}, counts)
            extra = dict(access.checked)
            if "cut" in row["proof"]:
                cut = row["proof"]["cut"]
                contradiction = {key: cut[key] for key in ("box_lower", "integer_upper")}
                if source.name == "reduced_0.json":
                    contradiction["small_integer_weights"] = small_integer_contradiction(access, row["proof"], 6)
        else:
            counts, extra = Counter(), {}
        if row["status"] == "FEASIBLE_QUARTET_PROJECTION":
            Access(times, sorted(times), budgets).witness(row["witness"])
            for group, cap, length in zip(row["witness"], budgets, LENGTHS):
                literal = LiteralOrbit([times[label] for label in group], length)
                for chosen in combinations(range(length), 4):
                    if literal.exhaust(chosen, cap) is None:
                        raise ValueError("Independent replay found an incompatible quartet")
                    extra["positive_quartets"] = extra.get("positive_quartets", 0) + 1
        reports.append({"budgets": budgets, "status": row["status"], "receipt": source.name,
                        "checked_rows": dict(counts),
                        "quartet_replay": extra, "contradiction": contradiction,
                        "receipt_sha256": sha(source), "one_sided": replay_one_side(index, times, budgets)})
    output = {"utc": stamp(), "prior_sha256": sha(prior_path), "alternates": reports,
              "partition_support_lower": 44 + all(report["status"] == "INFEASIBLE_PROJECTION"
                                                  for report in reports),
              "cpu_seconds": time.process_time() - started}
    write(OUTPUT / "replay.json", output)
    print(json.dumps(output), flush=True)


if __name__ == "__main__":
    main()
