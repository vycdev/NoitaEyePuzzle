"""Regenerate W277 inputs, exercise finite controls, and check W301 decisions."""
from argparse import ArgumentParser
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import struct
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT / "results/work/W277"
OUT = ROOT / "results/work/W301"
BULK = ROOT / "generated/work_W301"
sys.path.insert(0, str(ROOT / "scripts/work/W277"))

from bags import NAMES, csv_bodies, groups_at, physical_bodies, read_json, signature, vectors
from finalcheck import physical_spread
from native_menu import packet
from replay import spread_at_prefixes

ARMS = {"first9": 9, "first5": 5}
BODY_SIGNATURE = "4f0e965ac6fabf0b288d51eeb25a238a63266eace2d4c2b007c5acac9c69701c"
ROW_SIZE = 6


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def save(name, value, compact=False):
    (OUT / f"{name}.json").write_text(json.dumps(value, indent=None if compact else 2,
                                                 sort_keys=True) + "\n",
                                    encoding="utf-8")


def sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def records(path):
    with path.open("rb") as file:
        for record in iter(lambda: file.read(ROW_SIZE), b""):
            size, *labels = record
            assert len(record) == ROW_SIZE and 1 <= size <= 5
            assert all(a == 255 for a in labels[size:])
            yield tuple(labels[:size])


def read_rows(path, indices):
    with path.open("rb") as file:
        output = []
        for i in indices:
            file.seek(i * ROW_SIZE)
            length, *labels = struct.unpack("6B", file.read(ROW_SIZE))
            assert 1 <= length <= 5
            output.append(tuple(labels[:length]))
    return output


def menu_paths(stem, route, lead):
    return BULK / f"{stem}_{route}_{lead}.bin"


def native(stem, n, routes, groups, lead, seconds):
    items = {}
    paths = []
    for route, bodies in routes.items():
        path = BULK / f"{stem}_{route}.txt"
        menu = menu_paths(stem, route, lead)
        packet(path, bodies, n, groups)
        found = subprocess.run([BULK / "relaxed", path, menu, str(lead),
                                {"physical": "prefix", "csv": "projected"}[route], str(seconds)],
                               capture_output=True, text=True, check=True)
        *counts, visits, cpu = found.stdout.split()
        paths.append(menu)
        items[route] = {"sizes": list(map(int, counts)), "visits": int(visits),
                        "cpu": float(cpu), "sha256": sha(menu), "bytes": menu.stat().st_size}
        assert sum(items[route]["sizes"]) * ROW_SIZE == menu.stat().st_size
    left, right = items.values()
    for key in ("sizes", "visits", "sha256", "bytes"):
        assert left[key] == right[key]
    with paths[0].open("rb") as a, paths[1].open("rb") as b:
        for first in iter(lambda: a.read(1 << 20), b""):
            assert first == b.read(1 << 20)
        assert not b.read(1)
    return items


def eye():
    physical, csv = physical_bodies(), csv_bodies()
    assert physical == csv and signature(physical) == BODY_SIGNATURE
    return {"physical": physical, "csv": csv}


def model(stem, n, slots, cuts, policy=None):
    path = BULK / f"{stem}_model.txt"
    rows = [[n, slots, len(cuts)], *([p, s, *w] for p, s, w in cuts)]
    if policy is not None:
        rows.append(policy)
    path.write_text("".join(" ".join(map(str, row)) + "\n" for row in rows), encoding="utf-8")
    return path


def witness(routes, groups, bags, strict, slots, budget, supplied=None, strict_groups=None):
    """Use direct full-prefix replay on each input, with explicit exception proofs."""
    assert len(bags) == slots
    ordered = sorted(bags)
    expected = sorted(set().union(*map(set, routes["csv"])))
    assert sorted(a for bag in ordered for a in bag) == expected
    assert all(1 <= len(bag) <= 5 and tuple(sorted(bag)) == bag for bag in ordered)
    starts = []
    replays = 0
    exhaustions = 0
    if strict_groups is None:
        strict_groups = groups
    for bag in ordered:
        lead = 1 if bag in strict else 2
        selected = []
        rejecting_clusters = []
        lead_groups = strict_groups if lead == 1 else groups
        for i, group in enumerate(lead_groups):
            by_source = []
            for route, bodies in routes.items():
                spread = physical_spread if route == "physical" else spread_at_prefixes
                if supplied is None:
                    options = next(start for start in vectors(len(bag), lead)
                                   if all(spread(bodies[p], bag, start) <= lead for p in group))
                else:
                    options = tuple(supplied[bag][i])
                assert len(options) == len(bag) and min(options) == 0
                assert all(isinstance(value, int) and 0 <= value <= lead for value in options)
                assert all(spread(bodies[p], bag, options) <= lead for p in group)
                replays += sum(1 + len(bodies[p]) for p in group)
                by_source.append(options)
            assert by_source[0] == by_source[1]
            selected.append(by_source[0])
        if lead == 2:
            for i, group in enumerate(strict_groups):
                by_source = []
                for route, bodies in routes.items():
                    spread = physical_spread if route == "physical" else spread_at_prefixes
                    possible = [start for start in vectors(len(bag), 1)
                                if all(spread(bodies[p], bag, start) <= 1 for p in group)]
                    exhaustions += len(vectors(len(bag), 1))
                    by_source.append(possible)
                assert by_source[0] == by_source[1]
                if not by_source[0]:
                    rejecting_clusters.append(i)
        assert bool(rejecting_clusters) == (lead == 2)
        starts.append({"bag": bag, "lead": lead, "starts": selected,
                       "lead_one_infeasible_clusters": rejecting_clusters})
    count = sum(item["lead"] == 2 for item in starts)
    assert count <= budget
    return {"slots": slots, "exceptions": count, "witness": starts,
            "literal_prefix_states_across_sources": replays,
            "normalized_lead_one_vectors_tested_across_sources": exhaustions}


def historical_witness(routes, clusters, rows, strict, cap):
    bags = [tuple(row[0]) for row in rows["bags"]]
    labels_by_bag = {tuple(bag): [vector for vector, _ in forms]
                     for bag, _, forms in rows["bags"]}
    assert all(lead == (1 if tuple(bag) in strict else 2) for bag, lead, _ in rows["bags"])
    return witness(routes, clusters, bags, strict, len(bags), cap, labels_by_bag)


def prepare(arm):
    start = time.process_time()
    routes = eye()
    groups = groups_at(routes["physical"], ARMS[arm])
    assert groups == groups_at(routes["csv"], ARMS[arm])
    by_lead = {lead: native(arm, 83, routes, groups, lead, 90) for lead in (1, 2)}
    prior = read_json(OLD / "native_audit.json")["catalogs"][arm]
    assert by_lead[2]["physical"]["sha256"] == prior["sha256"]
    assert by_lead[2]["physical"]["sizes"] == prior["counts_by_size"]
    assert by_lead[2]["physical"]["bytes"] == prior["bytes_per_file"]
    strict = set(records(menu_paths(arm, "csv", 1)))
    assert len(strict) == {"first9": 597, "first5": 226}[arm]
    old = read_json(OLD / f"structure_{arm}.json")
    clique = set(old["strict_clique"])
    assert len(clique) == old["strict_floor"]
    assert all(len(clique.intersection(bag)) <= 1 for bag in strict)
    restore = read_json(OLD / f"price_{arm}.json")["certificate"]
    assert sum(restore["weights"]) + 27 * restore["price"] == restore["total"]
    scale = restore["scale"]
    assert (restore["total"] + scale - 1) // scale == restore["lower_bound"]
    weighted = restore["price"], scale, restore["weights"]
    cuts = [(-1, 4, [int(a in clique) for a in range(83)]), weighted]
    model(arm, 83, 27, cuts)
    price_path = BULK / f"{arm}_historical_price.txt"
    price_path.write_text(
        f"27 {scale} {restore['price']} {restore['total']} {len(strict)}\n" +
        " ".join(map(str, restore["weights"])) + "\n" +
        "".join(" ".join(map(str, [len(bag), *bag])) + "\n" for bag in sorted(strict)),
        encoding="utf-8")
    price_checks = {}
    for route in routes:
        outcome = subprocess.check_output([BULK / "verify_price", price_path,
                                           menu_paths(arm, route, 2)], text=True).split()
        assert list(map(int, outcome[:4])) == [prior["records"], len(strict),
                                               restore["total"], restore["lower_bound"]]
        price_checks[route] = float(outcome[4])

    greedy = read_json(OLD / f"greedy_{arm}.json")
    certified = historical_witness(routes, groups, greedy["27_class_witness"], strict, 27)
    bare = historical_witness(routes, groups, greedy["base_witness"], strict, 27)
    assert certified["exceptions"] == greedy["27_class_witness"]["genuine_exceptions"]
    assert bare["slots"] == greedy["classes_before_split"]
    payload = {"utc": utc(), "arm": arm, "body_signature": BODY_SIGNATURE, "menus": by_lead,
               "groups": [[NAMES[index] for index in group] for group in groups],
               "strict_clique": sorted(clique), "inequalities": cuts, "priced_lower":
                   restore["lower_bound"], "verified_27": certified, "verified_bare": bare,
               "native_price_checks_cpu": price_checks,
               "python_cpu": time.process_time() - start}
    save(f"{arm}_inputs", payload)
    print(arm, by_lead, price_checks, payload["python_cpu"], flush=True)


def decision(stem, arm, n, slots, budget, seconds, replay_seconds, routes, groups,
             setup=None, independent_setup=None, strict_groups=None):
    start = time.process_time()
    proof = BULK / f"{stem}.proof"
    if setup is None:
        setup = BULK / f"{arm}_model.txt"
    if independent_setup is None:
        independent_setup = setup
    args = [str(budget), str(seconds), proof]
    result = subprocess.run([BULK / "search", setup, menu_paths(arm, "physical", 1),
                             menu_paths(arm, "physical", 2), *args],
                            text=True, capture_output=True, check=True)
    lines = result.stdout.splitlines()
    status, nodes, scans, size, empty_degree, cpu = lines[0].split()
    receipt = {"utc": utc(), "stem": stem, "arm": arm, "glyphs": n, "slots": slots,
               "budget": budget, "primary": status, "search_cpu": float(cpu),
               "proof_nodes": int(nodes), "scans": int(scans), "proof_bytes": int(size),
               "empty_degree": int(empty_degree), "cuts": list(map(int, lines[1].split())),
               "primary_cap": result.stderr.strip() or None}
    if status == "NO":
        assert proof.stat().st_size == int(size)
        verification = subprocess.run([
            BULK / "check_proof", independent_setup, menu_paths(arm, "csv", 1), menu_paths(arm, "csv", 2),
            str(budget), str(replay_seconds), proof,
        ], text=True, capture_output=True, check=False)
        if verification.returncode not in (0, 3):
            raise RuntimeError(f"exclusion proof rejected: {verification.stderr}")
        verdict, checked, replay_scans, replay_cpu = verification.stdout.split()
        assert verdict in ("VERIFIED", "UNKNOWN")
        assert int(checked) == int(nodes) or verdict == "UNKNOWN"
        receipt.update(replay=verdict, replay_cpu=float(replay_cpu), checked_nodes=int(checked),
                       replay_scans=int(replay_scans), proof_sha256=sha(proof))
        receipt["decision"] = "NO" if verdict == "VERIFIED" else "UNKNOWN"
    elif status == "YES":
        ids = list(map(int, lines[2].split()))
        roster = read_rows(menu_paths(arm, "physical", 2), ids)
        assert roster == read_rows(menu_paths(arm, "csv", 2), ids)
        strict = set(records(menu_paths(arm, "csv", 1)))
        checked = witness(routes, groups, roster, strict, slots, budget, strict_groups=strict_groups)
        receipt.update(decision="YES", row_ids=ids, replay_witness=checked)
    else:
        assert status == "UNKNOWN"
        receipt["decision"] = "UNKNOWN"
    receipt["python_cpu"] = time.process_time() - start
    return receipt


def literal_legal(bodies, groups, bag, lead):
    """Tiny oracle: update by bag position and enumerate normalized vectors."""
    lookup = {a: i for i, a in enumerate(bag)}
    for group in groups:
        projected = [tuple(lookup[a] for a in bodies[p] if a in lookup) for p in group]
        for vector in product(range(lead + 1), repeat=len(bag)):
            if min(vector) != 0:
                continue
            ok = True
            for tokens in projected:
                point = list(vector)
                for index in tokens:
                    point[index] += 1
                    if max(point) - min(point) > lead:
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                break
        else:
            return False
    return True


def exact_partitions(remaining, slots):
    if slots == 0:
        if not remaining:
            yield ()
        return
    if not slots <= len(remaining) <= 5 * slots:
        return
    pivot, *tail = remaining
    for count in range(min(4, len(tail)) + 1):
        for other in combinations(tail, count):
            block = (pivot, *other)
            for rest in exact_partitions(tuple(a for a in tail if a not in other), slots - 1):
                yield (block, *rest)


def fixtures():
    for case in range(12):
        n = 6 + case % 3
        slots = 2 + (case // 3) % 2
        order = tuple((a + case) % n for a in range(n))
        a, b, c, d, x, y, *other = order
        neck = (x, y) * 5
        forward = (a, c, a, d, b, c, b, d)
        reverse = (b, c, b, d, a, c, a, d)
        shared = (b, d, c, x, y, *forward, *other)
        for variant in (0, 1):
            bodies = (neck + forward + tuple(other), neck + (reverse if variant else forward)
                      + tuple(other), shared)
            width = (5, 9)[case % 2]
            yield case, variant, n, slots, bodies, groups_at(bodies, width), tuple(sorted((a, b)))


def qualify():
    start = time.process_time()
    checks = []
    did_corrupt_proof = did_corrupt_witness = False
    for i, variant, n, slots, bodies, groups, demoted in fixtures():
        arm = f"tiny_{i:02}_{variant}"
        routes = {"physical": bodies, "csv": bodies}
        catalogues = {lead: native(arm, n, routes, groups, lead, 4) for lead in (1, 2)}
        legal = {}
        for lead in (1, 2):
            expected = {bag for length in range(1, min(n, 5) + 1)
                        for bag in combinations(range(n), length)
                        if literal_legal(bodies, groups, bag, lead)}
            legal[lead] = expected
            assert expected == set(records(menu_paths(arm, "csv", lead)))
        assert (demoted in legal[1]) == (variant == 0)
        assert demoted in legal[2]
        assert literal_legal(bodies, tuple((p,) for p in range(len(bodies))), demoted, 1)
        partition_count = 0
        costs = []
        for cover in exact_partitions(tuple(range(n)), slots):
            partition_count += 1
            if all(bag in legal[2] for bag in cover):
                costs.append(sum(bag not in legal[1] for bag in cover))
        minimum = min(costs, default=slots + 1)
        pair = next((set(bag) for bag in combinations(range(n), 2) if bag not in legal[1]), set())
        setup = model(arm, n, slots, [(-1, 1, [int(a in pair) for a in range(n)])])
        ladder = []
        for budget in range(slots + 1):
            stem = f"{arm}_e{budget}"
            result = decision(stem, arm, n, slots, budget, 4, 4, routes, groups)
            assert result["decision"] == ("YES" if budget >= minimum else "NO")
            ladder.append({"budget": budget, "decision": result["decision"],
                           "nodes": result["proof_nodes"]})
            if result["decision"] == "NO" and not did_corrupt_proof:
                erased = BULK / f"{stem}_truncated.proof"
                erased.write_bytes(b"")
                corrupt = subprocess.run([
                    BULK / "check_proof", setup, menu_paths(arm, "csv", 1),
                    menu_paths(arm, "csv", 2), str(budget), "4", erased,
                ], capture_output=True, text=True)
                assert corrupt.returncode == 1 and "missing" in corrupt.stderr
                did_corrupt_proof = True
            if result["decision"] == "YES" and not did_corrupt_witness:
                recovered = result["replay_witness"]["witness"]
                bags = [tuple(row["bag"]) for row in recovered]
                supplied = {tuple(row["bag"]): list(row["starts"]) for row in recovered}
                supplied[bags[0]][0] = (5,) * len(bags[0])
                try:
                    witness(routes, groups, bags, legal[1], slots, budget, supplied)
                except AssertionError:
                    did_corrupt_witness = True
                else:
                    raise AssertionError("corrupted witness passed")
        checks.append({"case": arm, "glyphs": n, "slots": slots, "strict": len(legal[1]),
                       "lead_two": len(legal[2]), "partitions": partition_count, "min": minimum,
                       "demotion": demoted if variant else None, "decisions": ladder,
                       "menus": {lead: catalogues[lead]["csv"]["sha256"] for lead in (1, 2)}})
    assert did_corrupt_proof and did_corrupt_witness
    save("tiny", {"utc": utc(), "controls": checks, "corrupt_proof_rejected": did_corrupt_proof,
                  "corrupt_witness_rejected": did_corrupt_witness,
                  "python_cpu": time.process_time() - start})
    print("qualified", len(checks), time.process_time() - start, flush=True)


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=("qualify", "prepare", "decide", "bare"))
    parser.add_argument("--arm", choices=ARMS)
    parser.add_argument("--budget", type=int)
    parser.add_argument("--seconds", type=float)
    parser.add_argument("--replay", type=float, default=120)
    parser.add_argument("--tag", default="main")
    args = parser.parse_args()
    if args.stage == "qualify":
        qualify()
    elif args.stage == "prepare":
        prepare(args.arm)
    elif args.stage == "decide":
        routes = eye()
        groups = groups_at(routes["physical"], ARMS[args.arm])
        stem = f"{args.arm}_{args.tag}_e{args.budget}"
        found = decision(stem, args.arm, 83, 27, args.budget, args.seconds, args.replay,
                         routes, groups)
        save(stem, found)
        print({k: v for k, v in found.items() if k != "replay_witness"}, flush=True)
    else:
        routes = eye()
        groups = groups_at(routes["physical"], 5)
        name = "first5_bare17"
        setup = model(name, 83, 17, [])
        found = decision(name, "first5", 83, 17, 17, 120, 120, routes, groups, setup)
        save(name, found)
        print({k: v for k, v in found.items() if k != "replay_witness"}, flush=True)


if __name__ == "__main__":
    main()
