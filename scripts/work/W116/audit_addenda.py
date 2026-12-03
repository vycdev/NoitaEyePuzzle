#!/usr/bin/env python3
"""Independently replay the withdrawal refinement and the cached affine joins."""

from collections import Counter
import gzip
from hashlib import sha256
from itertools import product
import json
from time import process_time

import audit


def audit_cuts(pairs, bodies):
    advanced = audit.load("cut_replay")
    count = Counter()
    for phase in advanced["phases"]:
        s = phase["offset"]
        cut = set(map(tuple, phase["cut_cells"]))
        assert len(cut) == phase["upper"]
        check = lambda a, b: audit.section(s, a[1]) == audit.section(s, b[1])
        audit.chart_covers(phase["upper_witness"], (p for p in pairs if p[0] not in cut and p[1] not in cut and
                                                   check(p[0], p[1])), bodies)
        for proof in phase["new_proofs"].values():
            audit.scalar(proof, pairs, bodies, lambda i, a, b: check(a, b))
            count["new_short_or_added_certificates"] += 1
        count["replayed_upper_witnesses"] += 1
        certified = sum(row["designated"]["status"] == "UNSAT" and row.get("ordinary") in {"UNSAT", "UNSAT_F"}
                        for row in phase["budgets"])
        assert certified == phase["lower"] - len(audit.load("copy_robustness")["phases"][s]["disjoint"])
        count["two_route_lower_increments"] += certified
    return dict(count)


def phase_masks(group, closed):
    found = set()
    for head in range(5):
        for suffix in product(range(15), repeat=len(group) - 1):
            s = dict(zip(group, (head, *suffix)))
            found.add(sum(1 << i for i, (a, b, _) in enumerate(closed) if a[0] in s and
                          audit.section(s[a[0]], a[1]) == audit.section(s[b[0]], b[1])))
    return found


def finite_coverage(closed):
    resets = audit.load("resets")
    details = audit.linked(resets["details"], "reset_details.json")
    surviving = [phase_masks(row["group"], closed) - set(map(int, blocked))
                 for row, blocked in zip(resets["local"], details["local"])]
    expected = {a | b for a, b in product(*surviving)}
    actual = {row["mask"] for row in [*details["joint"], resets["last_joint"]]}
    assert expected == actual and len(actual) == resets["examined_joint_masks"]
    proof_coverage = {}
    for name, file, keys, tags in (("dwell", "dwell_detail.json", "minimal_impossible", "subsets"),
                                   ("flex", "flex_details.json", "minimal_obstructions", "subset_tags")):
        data = audit.linked(audit.load(name)["details"], file)
        base = set(map(int, data[keys]))
        forbidden = set()
        for obstruction in base:
            free = audit.FULL ^ obstruction
            extras = free
            while True:
                forbidden.add(extras | obstruction)
                if extras == 0:
                    break
                extras = (extras - 1) & free
        statuses = dict(enumerate(data[tags], 0 if name == "flex" else 1))
        assert {k for k, v in statuses.items() if v in {"P", "X"}} == forbidden
        proof_coverage[name] = len(forbidden)
    return {"H_joint_certificates": len(actual), "subsets_covered_by_certificates": proof_coverage}


def cached_edge(row, closed, bodies):
    coefficients = Counter()
    for i, value in row["proof"]:
        if i == -1:
            ca, cb, clock = -2, -1, {"scale": 1}
        else:
            assert (row["mask"] >> i) & 1
            a, b, _ = closed[i]
            ca, cb = bodies[a[0]][a[1]], bodies[b[0]][b[1]]
            clock = audit.outer_terms(a, b)
        coefficients[cb] += value
        coefficients[ca] -= value
        for name, coefficient in clock.items():
            coefficients[name] -= value * coefficient
    nonzero = {name: v % 83 for name, v in coefficients.items() if v % 83}
    assert nonzero == {row["a"]: 82, row["b"]: 1, "scale": (-row["delta"]) % 83}


def cut_file():
    result = audit.load("project_origins")
    descriptor = result["details"]
    assert descriptor["path"] == "generated/work_W116/projected_resets.jsonl.gz"
    path = audit.ROOT / descriptor["path"]
    raw = path.read_bytes()
    assert len(raw) == descriptor["bytes"] and sha256(raw).hexdigest() == descriptor["sha256"]
    return result, path


def audit_projection(closed, bodies):
    result, path = cut_file()
    i = audit.load("outer_origins")
    earlier = audit.linked(i["details"], "outer_origins_detail.json")
    tested = {r["mask"] for r in earlier["joint"]} | {i["last_joint"]["mask"]}
    allowed = []
    for row, bank in zip(i["local"], earlier["local"]):
        local = phase_masks(row["bodies"], closed) - set(map(int, bank))
        assert len(local) == row["unique_masks"]["UNKNOWN"]
        allowed.append(local)
    observed = Counter()
    with gzip.open(path, "rt") as stream:
        library = json.loads(next(stream))["library"]
        assert len(library) == result["cached_differences"]
        for cached in library:
            assert cached["mask"] in allowed[0] or cached["mask"] in allowed[1]
            cached_edge(cached, closed, bodies)
        for line in stream:
            row = json.loads(line)
            before, after = row["parts"]
            mask = row["mask"]
            assert before in allowed[0] and after in allowed[1] and before | after == mask and mask not in tested
            tested.add(mask)
            if "projection" in row:
                proof = row["projection"]
                point, residue = proof["start"], 0
                for step, sign in proof["steps"]:
                    arc = library[step]
                    assert arc["mask"] in {before, after} and sign in {1, -1}
                    a, b = arc["a"], arc["b"]
                    if sign < 0:
                        a, b = b, a
                    assert a == point
                    point, residue = b, residue + sign * arc["delta"]
                assert point == proof["end"] and residue == row["sum"]
                if proof["kind"] == "CYCLE":
                    assert point == proof["start"] and residue % 83
                else:
                    assert proof["kind"] == "COLLISION" and point != proof["start"] and residue % 83 == 0
                observed["PROJECTION_" + proof["kind"]] += 1
            else:
                if row["proof"]:
                    audit.linear(row["proof"], closed, bodies, lambda i, a, b: (mask >> i) & 1,
                                 audit.outer_terms, auxiliary=True)
                observed["AFFINE_" + row["status"]] += 1
    assert len(tested) + result["unrun"] == len(allowed[0]) * len(allowed[1])
    assert dict(observed) == {k: v for k, v in result["counts"].items() if not k.startswith("I_")}
    return {"audited_cached_edges": len(library), "new_masks": dict(observed), "unrun": result["unrun"]}


def audit_shared_flex(closed, bodies):
    result = audit.load("shared_flex")
    descriptor = result["details"]
    assert descriptor["path"] == "generated/work_W116/shared_flex_proofs.jsonl.gz"
    path = audit.ROOT / descriptor["path"]
    raw = path.read_bytes()
    assert len(raw) == descriptor["bytes"] and sha256(raw).hexdigest() == descriptor["sha256"]
    count = total = independently_covered = 0
    with gzip.open(path, "rt") as stream:
        for line in stream:
            row = json.loads(line)
            word = audit.coordinates(row["partition"])
            audit.linear(row["proof"], closed, bodies, lambda i, a, b: word[a[1] % 15] == word[b[1] % 15],
                         lambda a, b: audit.time_terms(a, b, 0, True))
            required = {tuple(sorted((closed[i][0][1] % 15, closed[i][1][1] % 15)))
                        for i, _ in row["proof"]["equation_terms"]}
            assert {pair for pair in required if pair[0] != pair[1]} == set(map(tuple, row["requirements"]))
            count += 1
            total += row["gain"]
            if count <= result["independently_replayed_certificates"]:
                independently_covered += row["gain"]
    assert count == result["certificates"] and total == result["raw_covered"]
    assert independently_covered == result["audited_covered"]
    return {"physical_proofs": count, "audited_partition_coverage": independently_covered}


def run():
    start = process_time()
    bodies = audit.panels()
    pairs, _ = audit.registry()
    closed = audit.load("closure")["closed_pairs"]
    result = {"cut_replay": audit_cuts(pairs, bodies), "projected_reset_replay": audit_projection(closed, bodies),
              "shared_flex_replay": audit_shared_flex(closed, bodies), "finite_coverage": finite_coverage(closed),
              "cpu_s": process_time() - start}
    with (audit.OUT / "audit_addenda.json").open("x", encoding="utf-8") as handle:
        json.dump(result, handle, separators=(",", ":"), sort_keys=True)
        handle.write("\n")
    print(result)


if __name__ == "__main__":
    run()
