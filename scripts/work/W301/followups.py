"""Exact charge, support and shared-partition decisions on the frozen catalogues."""
from argparse import ArgumentParser
import itertools
from pathlib import Path
import subprocess
import time

import numpy as np

from decision_runner import (ARMS, BULK, OUT, decision, exact_partitions, eye, fixtures, groups_at,
                 literal_legal, menu_paths, model, native, read_json, records, save, utc,
                 witness)

OPTIMUM = {"first9": 8, "first5": 10}


def charge(rows, strict, kind, fine=None):
    if kind == "mass":
        return sum(len(bag) for bag in rows if bag not in strict)
    assert kind == "demotion" and fine is not None
    return sum(bag not in strict and bag in fine for bag in rows)


def memberships(stem, arm, n, k, e, cuts, policy, routes, groups, seconds, replay):
    setup = model(stem, n, k, cuts, policy)
    other_setup = None
    if policy[0] == "demotion":
        # Each route gets its own independently generated first-nine membership file.
        other_policy = [*policy[:3], policy[3].replace("_physical_1.bin", "_csv_1.bin")]
        other_setup = model(f"{stem}_replay", n, k, cuts, other_policy)
    result = decision(stem, arm, n, k, e, seconds, replay, routes, groups, setup, other_setup)
    result["policy"] = policy[:3]
    if result["decision"] == "YES":
        recovered = result["replay_witness"]
        assert recovered["exceptions"] == e
        rows = [tuple(row["bag"]) for row in recovered["witness"]]
        strict = set(records(menu_paths(arm, "csv", 1)))
        if policy[0] == "role":
            _, a, role = policy
            bag, = [bag for bag in rows if a in bag]
            assert (bag not in strict) == bool(role)
        else:
            kind, low, high, *alternative = policy
            fine = set(records(Path(alternative[0]))) if alternative else None
            value = charge(rows, strict, kind, fine)
            assert low <= value <= high
            result["secondary_charge"] = value
    return result


def qualify():
    start = time.process_time()
    cells = []
    forged = False
    for i, variant, n, slots, bodies, groups, _ in fixtures():
        arm = f"tiny_{i:02}_{variant}"
        routes = {"physical": bodies, "csv": bodies}
        fine_arm = f"{arm}_fine"
        fine_groups = [(p,) for p in range(len(bodies))]
        native(fine_arm, n, routes, fine_groups, 1, 4)
        strict = set(records(menu_paths(arm, "csv", 1)))
        wide = set(records(menu_paths(arm, "csv", 2)))
        fine = set(records(menu_paths(fine_arm, "csv", 1)))
        assert fine == {
            bag for length in range(1, min(n, 5) + 1)
            for bag in itertools.combinations(range(n), length)
            if literal_legal(bodies, fine_groups, bag, 1)
        }
        pair = next((set(bag) for bag in itertools.combinations(range(n), 2)
                     if bag not in strict), set())
        cuts = [(-1, 4, [int(a in pair) for a in range(n)])]
        tested = [cover for cover in exact_partitions(tuple(range(n)), slots)
                  if set(cover) <= wide]
        if not tested:
            continue
        exact_e = min(sum(bag not in strict for bag in cover) for cover in tested)
        optimal = [cover for cover in tested if sum(bag not in strict for bag in cover) == exact_e]
        mass = {charge(cover, strict, "mass") for cover in optimal}
        demotion = {charge(cover, strict, "demotion", fine) for cover in optimal}
        path = str(menu_paths(fine_arm, "physical", 1))
        policies = [(["mass", target, target], target in mass)
                    for target in sorted({min(mass), max(mass), max(0, min(mass) - 1),
                                          min(n, max(mass) + 1)})]
        policies += [(["demotion", target, target, path], target in demotion)
                     for target in range(exact_e + 1)]
        for a, role in itertools.product((i % n, (i + 1) % n), range(2)):
            found = any(any(a in bag and (bag not in strict) == bool(role) for bag in cover)
                        for cover in optimal)
            policies.append((["role", a, role], found))
        for index, (policy, expected) in enumerate(policies):
            stem = f"{arm}_opt_{index}"
            stage_cuts = cuts
            if policy[0] == "role" and policy[2] == 1:
                # The positive weight is legal only after excluding strict bags
                # that contain the target glyph.
                stage_cuts = [*cuts, (0, 1, [int(a == policy[1]) for a in range(n)])]
            result = memberships(stem, arm, n, slots, exact_e, stage_cuts, policy, routes,
                                 groups, 4, 4)
            assert result["decision"] == ("YES" if expected else "NO")
            cells.append({"tiny": arm, "policy": policy[:3], "decision": result["decision"],
                          "vertices": result["proof_nodes"]})
            if expected and not forged and policy[0] == "mass":
                proof = BULK / f"{stem}_false_charge.proof"
                proof.write_bytes(bytes([242]))
                invalid = subprocess.run([
                    BULK / "check_proof", BULK / f"{stem}_model.txt",
                    menu_paths(arm, "csv", 1), menu_paths(arm, "csv", 2),
                    str(exact_e), "4", proof,
                ], capture_output=True, text=True)
                assert invalid.returncode == 1 and "false exact charge cut" in invalid.stderr
                forged = True
    assert forged and {cell["decision"] for cell in cells} == {"YES", "NO"}
    save("conditional_tiny", {"utc": utc(), "cells": cells, "false_charge_rejected": forged,
                              "python_cpu": time.process_time() - start})
    print("qualified added decisions", len(cells), time.process_time() - start, flush=True)


def packed(data):
    codes = np.zeros(len(data), dtype=np.uint64)
    for col in data.T:
        codes = 256 * codes + col
    return codes


def catalogue(arm, source, lead):
    return np.memmap(menu_paths(arm, source, lead), dtype=np.uint8, mode="r").reshape(-1, 6)


def member(queries, universe):
    location = np.searchsorted(universe, queries)
    return (location < len(universe)) & (universe[np.minimum(location, len(universe) - 1)] == queries)


def audit():
    start = time.process_time()
    routes = eye()
    n = 83
    native("independent", n, routes, groups_at(routes["csv"], 0), 1, 60)
    data = {}
    for route in routes:
        independent = packed(catalogue("independent", route, 1))
        first9 = np.sort(packed(catalogue("first9", route, 2)))
        first5 = packed(catalogue("first5", route, 2))
        strict9 = np.sort(packed(catalogue("first9", route, 1)))
        strict5 = np.sort(packed(catalogue("first5", route, 1)))
        assert np.all(member(first5, first9)) and np.all(member(strict5, strict9))
        tallies = {}
        for arm, strict, broad in (("first9", strict9, first9),
                                   ("first5", strict5, np.sort(first5))):
            assert np.all(member(strict, np.sort(independent)))
            demoted = independent[~member(independent, strict)]
            assert np.all(member(demoted, broad))
            tallies[arm] = {"all_retained": True, "count": len(demoted),
                            "per_size": np.bincount((demoted >> 40).astype(int),
                                                    minlength=6)[1:].tolist()}
        broad5 = catalogue("first5", route, 2)
        eligible = broad5[broad5[:, 0] >= 3, 1:].ravel()
        supporting = np.bincount(eligible, minlength=256)[:n]
        absent = np.flatnonzero(supporting == 0).tolist()
        assert absent and set((BULK / "first5_bare17.proof").read_bytes()) <= set(absent)
        sizes = {a: np.bincount(broad5[(broad5[:, 1:] == a).any(axis=1), 0],
                                minlength=6)[1:].tolist() for a in absent}
        data[route] = {"independent_strict_count": len(independent), "demotions": tallies,
                       "verified_coarse_inclusion": len(first5), "no_size_3_to_5": absent,
                       "bare_degree_by_size": sizes}
    assert data["physical"] == data["csv"]
    report = {"utc": utc(), "routes": data, "python_cpu": time.process_time() - start}
    save("catalogue_audit", report)
    print(report, flush=True)


def inputs(arm):
    routes = eye()
    groups = groups_at(routes["physical"], ARMS[arm])
    old = read_json(OUT / f"{arm}_inputs.json")
    return routes, groups, old["inequalities"]


def demotions():
    routes, groups, cuts = inputs("first5")
    fine_groups = groups_at(routes["physical"], 9)
    fine_strict = set(records(menu_paths("first9", "csv", 1)))
    for d in range(3):
        name = f"shared_optima_d{d}"
        policy = ["demotion", d, d, str(menu_paths("first9", "physical", 1))]
        result = memberships(name, "first5", 83, 27, 10, cuts, policy, routes, groups, 45, 45)
        if result["decision"] == "YES":
            rows = [tuple(row["bag"]) for row in result["replay_witness"]["witness"]]
            result["first9_witness"] = witness(routes, fine_groups, rows, fine_strict, 27, 10 - d)
            assert result["first9_witness"]["exceptions"] == 10 - d
        save(name, result)
        print(name, result["decision"], result["search_cpu"], result.get("replay_cpu"), flush=True)


def mass(arm):
    routes, groups, cuts = inputs(arm)
    low, high = {"first9": (38, 40), "first5": (46, 50)}[arm]
    e = OPTIMUM[arm]
    outcomes = {}
    for sequence in (range(low, high + 1), range(high, low - 1, -1)):
        for q in sequence:
            if q not in outcomes:
                name = f"{arm}_mass{q}"
                outcomes[q] = memberships(name, arm, 83, 27, e, cuts, ["mass", q, q],
                                          routes, groups, 45, 45)
                save(name, outcomes[q])
                print(name, outcomes[q]["decision"], outcomes[q]["search_cpu"],
                      outcomes[q].get("replay_cpu"), flush=True)
            if outcomes[q]["decision"] != "NO":
                break


def roles(arm, total_cap):
    start = time.process_time()
    routes, groups, cuts = inputs(arm)
    e = OPTIMUM[arm]
    sources = {}
    possible = [dict() for _ in range(83)]

    def add(source, found):
        assert found["exceptions"] == e
        for row in found["witness"]:
            for a in row["bag"]:
                possible[a].setdefault(row["lead"] - 1, source)

    base = f"{arm}_main_e{e}"
    add(base, read_json(OUT / f"{base}.json")["replay_witness"])
    for q in range(38, 51):
        name = f"{arm}_mass{q}"
        path = OUT / f"{name}.json"
        if path.exists():
            result = read_json(path)
            if result["decision"] == "YES":
                add(name, result["replay_witness"])
    for d in range(3):
        name = f"shared_optima_d{d}"
        path = OUT / f"{name}.json"
        if path.exists():
            result = read_json(path)
            if result["decision"] == "YES" and (arm == "first5" or d == 2):
                add(name, result["replay_witness" if arm == "first5" else "first9_witness"])
    blocked = [dict() for _ in range(83)]
    cpu = 0.0
    for a, role in itertools.product(range(83), range(2)):
        if role in possible[a]:
            continue
        if cpu >= min(450, total_cap) - 13:
            break
        name = f"{arm}_role{a:02}_{role}"
        found = memberships(name, arm, 83, 27, e, cuts, ["role", a, role], routes, groups, 5, 8)
        sources[name] = found
        cpu += found["python_cpu"] + found["search_cpu"] + found.get("replay_cpu", 0)
        if found["decision"] == "YES":
            add(name, found["replay_witness"])
        if found["decision"] == "NO":
            blocked[a][role] = name
    total = sum(len(x) for x in possible)
    ruled_out = sum(len(x) for x in blocked)
    payload = {"utc": utc(), "arm": arm, "proved_roles": total, "excluded_roles": ruled_out,
               "unresolved_roles": 166 - total - ruled_out, "possible": possible, "blocked": blocked,
               "queries": sources, "previous_witnesses_plus_queries_cpu": cpu,
               "driver_cpu": time.process_time() - start}
    save(f"{arm}_roles", payload, compact=True)
    print(arm, "role queries", len(sources), "possible", total, "excluded", ruled_out,
          "unknown", payload["unresolved_roles"], "CPU", cpu, flush=True)


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("qualify", "audit", "demotions", "mass", "roles"))
    parser.add_argument("--arm", choices=ARMS)
    parser.add_argument("--role-cpu", type=float, default=450)
    args = parser.parse_args()
    if args.stage in ("mass", "roles"):
        if args.arm is None:
            parser.error("--arm is required")
        if args.stage == "mass":
            mass(args.arm)
        else:
            roles(args.arm, args.role_cpu)
    else:
        {"qualify": qualify, "audit": audit, "demotions": demotions}[args.stage]()


if __name__ == "__main__":
    main()
