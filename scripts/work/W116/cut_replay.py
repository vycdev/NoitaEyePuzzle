#!/usr/bin/env python3
"""Independent cut bounds by choosing one cell from each disjoint certificate."""

from collections import Counter
from itertools import combinations
import json
from random import Random
from time import process_time

import copy_robustness as original
import main
import replay


def choices(pack, clauses, budget, deadline):
    groups = tuple(pack)
    members = {cell: i for i, group in enumerate(groups) for cell in original.bits(group)}
    union = 0
    for hit in clauses:
        union |= hit
    available = tuple(original.bits(union))
    # Each clause is represented as the subset of values that would satisfy it in each group.
    conflicts = {mask: tuple((i, mask & group) for i, group in enumerate(groups) if mask & group) for mask in clauses}
    nodes, extras_checked = 0, 0
    cache = set()

    def descend(domains, pending):
        nonlocal nodes
        nodes += 1
        if (nodes & 31) == 1 and process_time() >= deadline:
            raise TimeoutError
        while True:
            best, reduced, change = None, [], False
            for edge in pending:
                live = [(i, s & domains[i]) for i, s in conflicts[edge] if s & domains[i]]
                if not live:
                    return None
                if any(cells == domains[i] for i, cells in live):
                    continue
                if len(live) == 1:
                    i, cells = live[0]
                    domains = (*domains[:i], cells, *domains[i + 1:])
                    change = True
                    continue
                reduced.append(edge)
                branches = sum(original.count_bits(cells) for _, cells in live)
                if best is None or branches < best[0]:
                    best = branches, live
            pending = tuple(reduced)
            if not change:
                break
        if not pending:
            return sum(domain & -domain for domain in domains)
        state = (domains, pending)
        if state in cache:
            return None
        _, split = best
        for i, compat in split:
            for choice in original.bits(compat):
                assert members[choice] == i
                rest = descend((*domains[:i], choice, *domains[i + 1:]), pending)
                if rest is not None:
                    return rest
        if len(cache) < 200000:
            cache.add(state)
        return None

    try:
        for k in range(min(budget - len(groups), len(available)) + 1):
            for extras in combinations(available, k):
                if process_time() >= deadline:
                    raise TimeoutError
                extras_checked += 1
                bonus = sum(extras)
                pending = tuple(mask for mask in sorted(clauses) if not mask & bonus)
                result = descend(groups, pending)
                if result is not None:
                    answer = result | bonus
                    assert original.count_bits(answer) <= budget and all(answer & mask for mask in clauses)
                    return {"status": "SAT", "cut": answer, "nodes": nodes, "extras": extras_checked}
    except TimeoutError:
        return {"status": "CAP", "nodes": nodes, "extras": extras_checked}
    return {"status": "UNSAT", "nodes": nodes, "extras": extras_checked}


def tiny(f_ledger):
    assert f_ledger["controls"] == original.tiny()
    rng = Random("W116/K/tiny")
    grades = Counter()
    for i in range(96):
        clauses = set(rng.sample(range(1, 64), i % 23))
        pack = original.disjoint_proofs(clauses)
        for budget in range(len(pack), min(6, len(pack) + 2) + 1):
            answer = choices(pack, clauses, budget, float("inf"))
            literal = any(original.count_bits(mask) <= budget and all(mask & clause for clause in clauses)
                          for mask in range(64))
            assert (answer["status"] == "SAT") == literal
            grades[answer["status"]] += 1
    return dict(grades)


def evaluate(record, pairs, regmap, points, edge_mask, bodies, physical):
    start = process_time()
    deadline = start + 120
    s = record["offset"]
    edges = main.edge_table(pairs, bodies, main.clock_for(s))
    second = replay.equation_inputs(pairs, physical, main.stepped_for(s), regmap)
    certificates = {int(mask): proof for mask, proof in record["all_certificates"].items()}
    for mask, proof in certificates.items():
        assert mask == original.proof_footprint(proof, edge_mask)
        assert replay.check_certificate(proof, second) == proof["sum"]
    d = len(record["disjoint"])
    disjoint = tuple(record["disjoint"])
    assert original.count_bits(sum(disjoint)) == sum(map(original.count_bits, disjoint))
    assert d == record["lower"]
    certified, upper, logs, kept_cut = d, record["upper"], [], record["withdrawn"]
    starting_unsat_d = any(row["target"] == d and row["status"] == "UNSAT" and row["constraints"] == len(certificates)
                           for row in record["trace"])
    upper_witness = record["placement"]["coordinates"]
    for count in range(d, d + 3):
        if count >= upper or process_time() >= deadline:
            break
        while True:
            replayed = choices(disjoint, certificates, count, deadline)
            status = replayed["status"]
            if status == "UNSAT":
                if count == d and starting_unsat_d:
                    ordinary = "UNSAT_F"
                    original_nodes = 0
                else:
                    ordinary, _, original_nodes = original.hitting_candidate(certificates, count, deadline)
                logs.append({"budget": count, "designated": replayed,
                             "ordinary": ordinary, "ordinary_nodes": original_nodes})
                if ordinary in {"UNSAT", "UNSAT_F"}:
                    certified = count + 1
                else:
                    assert ordinary == "CAP"
                break
            if status == "CAP":
                logs.append({"budget": count, "designated": replayed})
                break
            cut = replayed["cut"]
            full, details, _ = original.remainder_status(edges, second, edge_mask, cut, main.N, deadline)
            logs.append({"budget": count, "designated": replayed, "full": full})
            if full == "SAT":
                upper = original.count_bits(cut)
                kept_cut = cut
                upper_witness = details["coordinates"]
                break
            if full != "CONFLICT":
                break
            mask, proof = details
            assert mask not in certificates and mask & cut == 0
            certificates[mask] = proof
            logs[-1]["added_clause"] = mask
            if process_time() >= deadline:
                break
        if certified != count + 1:
            break
    return {"offset": s, "lower": certified, "upper": upper, "budgets": logs,
            "upper_witness": upper_witness, "cut_cells": [points[i] for i in range(len(points)) if kept_cut & (1 << i)],
            "new_proofs": {mask: proof for mask, proof in certificates.items() if str(mask) not in record["all_certificates"]},
            "cpu_s": process_time() - start}


def run():
    start = process_time()
    source = json.loads((main.OUT / "copy_robustness.json").read_bytes())
    small = tiny(source)
    atlas, pairs, _, regmap, _ = main.load_geometry()
    points, edge_mask = original.physical_masks(pairs)
    assert tuple(map(tuple, source["physical_mask_cells"])) == points
    raw, bodies, physical = main.load_eye()
    assert source["input_sha256"] == {path: main.digest(data) for path, data in raw.items()}
    rows = []
    for record in source["phases"]:
        row = evaluate(record, pairs, regmap, points, edge_mask, bodies, physical)
        rows.append(row)
        print(f"cut replay offset {row['offset']}: [{row['lower']}, {row['upper']}]; {row['cpu_s']:.3f} CPU s", flush=True)
    main.dump("cut_replay.json", {"tiny": small, "phases": rows, "cpu_s": process_time() - start,
                                "atlas_sha256": main.digest(atlas), "code_sha256": main.digest(main.Path(__file__).read_bytes())})


if __name__ == "__main__":
    run()
