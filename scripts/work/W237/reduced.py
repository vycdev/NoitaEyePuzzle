"""Strict-column search at the fourteen-label boundary using integer weight bounds."""

from argparse import ArgumentParser
from itertools import combinations
import json
import random
import time

from ortools.sat.python import cp_model

from model import CAP, K, N, OUT, Packet, prefixed_cuts, read_eyes, screen
from packing import Residual
from replay import bounded_valid, signature, verify_cut, verify_witness
from run import write


def reduce_menu(columns, labels, strict_slots, loose_count, certificates):
    loose = set(labels) if loose_count else set()
    constraints = [(cert["weights"], cert["max_strict"], sum(cert["weights"][a] for a in labels))
                   for cert in certificates]
    if loose_count:
        while True:
            before = len(loose)
            for w, maximum, total in constraints:
                ranked = sorted(loose, key=lambda a: (-w[a], a))
                top = sum(w[a] for a in ranked[:loose_count])
                demand = total - strict_slots * maximum
                if len(ranked) < loose_count or top < demand:
                    return [], (), False
                slots = set(ranked[:loose_count])
                smallest = w[ranked[loose_count - 1]]
                loose = {a for a in loose if a in slots or top - smallest + w[a] >= demand}
            if len(loose) == before:
                break

    floors = []
    for w, maximum, total in constraints:
        upper = sum(sorted((w[a] for a in loose), reverse=True)[:loose_count])
        slack = strict_slots * maximum - total + upper
        if slack < 0:
            return [], (), False
        floors.append((w, maximum - slack))
    labels = set(labels)
    allowed = [group for group in columns if set(group) <= labels
               and all(sum(w[a] for a in group) >= floor for w, floor in floors)]
    return allowed, tuple(sorted(loose)), True


def cover(labels, columns, possible_loose, strict_slots, loose_count, residual, deadline):
    receipt = {"rounds": [], "leftover_cuts": []}
    model = cp_model.CpModel()
    appears = {a: [] for a in labels}
    variable = []
    for i, group in enumerate(columns):
        flag = model.new_bool_var(f"c{i}")
        variable.append(flag)
        for a in group:
            appears[a].append(flag)
    loose = {}
    for a in possible_loose:
        loose[a] = model.new_bool_var(f"l{a}")
        appears[a].append(loose[a])
    for choices in appears.values():
        model.add_exactly_one(choices)
    model.add(sum(variable) == strict_slots)
    model.add(sum(loose.values()) == loose_count)
    while time.process_time() < deadline:
        solver = cp_model.CpSolver()
        solver.parameters.num_search_workers = 1
        solver.parameters.random_seed = 237
        solver.parameters.linearization_level = 2
        solver.parameters.max_time_in_seconds = max(0, deadline - time.process_time())
        status = solver.solve(model)
        receipt["rounds"].append({"status": solver.status_name(status), "wall": solver.wall_time,
                                  "branches": solver.num_branches, "conflicts": solver.num_conflicts})
        if status == cp_model.MODEL_INVALID:
            raise ValueError(solver.response_stats())
        if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            break
        chosen = [group for group, flag in zip(columns, variable) if solver.value(flag)]
        remaining = tuple(a for a, flag in loose.items() if solver.value(flag))
        if not remaining:
            return chosen, receipt
        assert len(remaining) == loose_count
        try:
            broad = residual.search(remaining, 3)
        except screen.Capped:
            receipt["rounds"][-1]["residual_capped"] = True
            break
        if broad is not None:
            return chosen + list(broad), receipt
        receipt["leftover_cuts"].append(remaining)
        model.add_bool_or(loose[a].Not() for a in remaining)
    return None, receipt


def qualify(deadline):
    from qualify import set_partitions

    rng = random.Random(2377000)
    checks = retained = 0
    for n in range(2, 8):
        for index in range(4):
            bodies = tuple(tuple(rng.choices(range(n), k=n + index + 2)) for _ in range(2))
            packet = Packet(bodies, n, deadline)
            columns = packet.strict_catalog(CAP, deadline)
            costs = {}
            for size in range(1, min(CAP, n) + 1):
                for block in combinations(range(n), size):
                    costs[block] = next(
                        (lead for lead in (1, 2) if all(bounded_valid(body, block, lead) for body in bodies)),
                        3,
                    )
            certs = []
            for _ in range(4):
                weights = rng.choices(range(8), k=n)
                maximum = max(sum(weights[a] for a in block) for block in columns)
                certs.append({"weights": weights, "max_strict": maximum})
            for partition in set_partitions(n):
                checks += 1
                if any(costs.get(block, 3) > 2 for block in partition):
                    continue
                strict = [block for block in partition if costs[block] == 1]
                broad = {a for block in partition if costs[block] == 2 for a in block}
                reduced, possible, viable = reduce_menu(columns, range(n), len(strict), len(broad), certs)
                assert viable and broad <= set(possible) and set(strict) <= set(reduced)
                retained += 1
    return {"partition_checks": checks, "valid_partitions_retained": retained}



def qualify_cover(deadline):
    from qualify import set_partitions

    rng = random.Random(2377001)
    checks = 0
    for n in range(2, 8):
        for repeat in range(3):
            bodies = tuple(tuple(rng.choices(range(n), k=n + 2 * repeat)) for _ in range(2))
            packet = Packet(bodies, n, deadline)
            columns = packet.strict_catalog(CAP, deadline)
            strict = set(columns)
            best = min(len(part) for part in set_partitions(n) if set(part) <= strict)
            w = rng.choices(range(8), k=n)
            maximum = max(sum(w[a] for a in block) for block in columns)
            weight = {"weights": w, "max_strict": maximum}
            for k in range(1, n + 1):
                reduced, _, viable = reduce_menu(columns, range(n), k, 0, [weight])
                result = None
                if viable:
                    result, details = cover(range(n), reduced, (), k, 0, None, deadline)
                    assert details["rounds"][-1]["status"] != "UNKNOWN"
                assert (result is not None) == (k >= best), (n, k, best)
                if result is not None:
                    verified = packet.witness(result, k, 0, CAP)
                    verify_witness(bodies, verified, n, k, 0, CAP)
                checks += 1
    return checks


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    parser.add_argument("--qualify-cover", action="store_true")
    args = parser.parse_args()
    start = time.process_time()
    if args.qualify_cover:
        checks = qualify_cover(start + 30)
        write("reduced_cover_qualification", {"utc": args.utc, "exact_decisions": checks,
                                               "cpu_seconds": round(time.process_time() - start, 6)})
        return
    tiny = qualify(start + 35)
    qualification_cpu = time.process_time() - start
    eye_start = time.process_time()
    bodies = read_eyes()
    packet = Packet(bodies, N, eye_start + 25)
    columns = packet.strict_catalog(CAP, eye_start + 25)
    before = len(columns)
    weights = json.loads((OUT / "weights_eye.json").read_text())["strict"]
    checked = json.loads((OUT / "replay_weights.json").read_text())["rows"][0]["data"]
    assert checked["strict"]["bound"] >= 38
    tight = json.loads((OUT / "relaxed_tight.json").read_text())["decisions"]["3"]
    replayed = json.loads((OUT / "replay_tight.json").read_text())["rows"][0]["data"]
    assert len(replayed["weight_cuts"]["3"]) == len(tight["weight_cuts"])
    certs = [weights, *tight["weight_cuts"]]
    data = json.loads((OUT / "relaxed_eye_3.json").read_text())
    broad = [tuple(block) for block, lead, _ in data["decisions"]["3"]["witness"] if lead == 2]
    main_weights = weights["weights"]
    high = {a for a in range(N) if main_weights[a] == max(main_weights)}
    dropped = broad[0][-1]
    smaller = [broad[0][:-1], *broad[1:]]
    remaining_high = sorted(high - {a for group in smaller for a in group})
    assert all(a in high for group in broad for a in group) and dropped in remaining_high
    direct = sorted(set(range(N)) - high)
    slots = 24 - len(remaining_high)
    small_columns, _, viable = reduce_menu(columns, direct, slots, 0, certs)
    results = {"direct": {"weights": len(certs), "eligible_columns": len(small_columns),
                          "nonmax_labels": len(direct), "strict_slots": slots}, "full": None}
    partition = None
    if viable:
        strict, output = cover(direct, small_columns, (), slots, 0, None, eye_start + 25)
        results["direct"].update(output)
        if strict is not None:
            partition = strict + [(a,) for a in remaining_high] + smaller
    print("reduced direct", results["direct"], bool(partition), flush=True)
    if partition is None:
        full_start = time.process_time()
        kept, loose, viable = reduce_menu(columns, range(N), 24, 14, certs)
        results["full"] = {"eligible_columns": len(kept), "eligible_loose": list(loose),
                           "weights": len(certs), "viable_by_weights": viable}
        if viable:
            deadline = full_start + 65
            partition, output = cover(range(N), kept, loose, 24, 14, Residual(packet, CAP, deadline), deadline)
            results["full"].update(output)
    decision = {"grade": "UNKNOWN"}
    if partition is not None:
        witness = packet.witness(partition, K, 3, CAP)
        checked = verify_witness(bodies, witness, N, K, 3, CAP)
        assert checked["exceptions"] == 3 and sum(len(g) for g, level, _ in witness if level == 2) == 14
        decision.update(grade="SAT", witness=witness, exceptions=3, local_replay=checked)
    cuts = prefixed_cuts(packet, 2)
    for cut in cuts:
        verify_cut(bodies, 2, cut)
    receipt = {"utc": args.utc, "signature": signature(bodies), "attempts": [],
               "strict_columns": before, "qualification": tiny, "nonpair_cuts": {2: cuts},
               "arms": results, "decisions": {3: decision},
               "qualification_cpu_seconds": round(qualification_cpu, 6),
               "search_cpu_seconds": round(time.process_time() - eye_start, 6)}
    write("reduced_eye", receipt)
    print("reduced", decision["grade"], results["full"], receipt["search_cpu_seconds"], flush=True)


if __name__ == "__main__":
    main()
