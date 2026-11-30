"""Budget the exact crib join over possible placements of the extra mover."""

from math import log2
from pathlib import Path
from sys import argv
from time import process_time

from cm1959_model import Contradiction
from cx2108_model import CribJoin, crib_tree, prepare, roles, verify_key
from cx2108_names import name
from ft1578_runtime import read, write

PREFIX_CPU = 8
PROGRESS_CPU = 30
WARM = ((0, 9), (12, 12), (32, 18))


def prepare_roles(packet, tree):
    choices = {}
    refuted = {}
    candidates = (range(packet["reader_count"] - 1) if "pinned_sites" in packet else
                  roles(packet["reader_count"], tree[3]))
    for extra in candidates:
        try:
            prepared = prepare(packet, tree, extra)
        except Contradiction as exc:
            refuted[extra] = str(exc)
            continue
        domains, _, boards, edges, fixed, arcs = prepared
        constrained = {a for a in tree[3].values()} | {extra}
        site_bits = sum(log2(len(domains[a])) for a in constrained)
        unknown_cards = packet["n"] - len(fixed.get(-1, ()))
        forced_wires = sum(len(row) == 1 for move in arcs for row in move)
        choices[extra] = prepared, dict(
            site_bits=site_bits, unpinned_root_cards=unknown_cards, forced_move_arcs=forced_wires,
            reader_domains=list(map(len, domains)), fixed_cards=sum(map(len, fixed.values())),
            boards=len(boards), unknown_move_edges=len(edges))
    return choices, refuted


def order(choices, probes):
    def score(a):
        _, row = choices[a]
        return (probes.get(a) != "KEY", row["site_bits"], row["unpinned_root_cards"],
                -row["forced_move_arcs"], a)
    return sorted(choices, key=score)


def search(packet, cap, report):
    start = process_time()
    limit = start + cap
    history = []
    bins = {}
    rejected = {}

    def save(status, **fields):
        result = dict(status=status, worker_cpu_s=process_time() - start, attempts=history,
                      static_roles=bins, static_refuted=rejected, **fields)
        report(result)
        return result

    def try_horizon(join, ceiling, event):
        next_update = process_time()

        def check():
            nonlocal next_update
            now = process_time()
            if now >= ceiling:
                raise TimeoutError
            if now >= next_update:
                event["variables"] = join.f.variables
                event["clauses"] = join.f.clauses
                event["grounded_arcs"] = len(join.grounded)
                event["solver_stats"] = join.solver.accum_stats()
                save("RUNNING")
                next_update = now + PROGRESS_CPU

        try:
            key = join.next_key(check)
        except TimeoutError:
            return "CAP", None
        if key is None:
            return "KEYLESS", None
        verify_key(packet, key, join.active)
        return "KEY", key

    try:
        tree = crib_tree(packet)
    except Contradiction as exc:
        return save("KEYLESS", reason=str(exc)), None
    choices, rejected = prepare_roles(packet, tree)
    bins = {a: metadata for a, (_, metadata) in choices.items()}
    save("RUNNING")
    cap_head = max(map(len, packet["prefixes"]))
    cap_full = max(map(len, packet["ciphertext"]))
    probes = {}
    hints = {}

    if len(choices) > 1:
        for a in order(choices, {}):
            if process_time() >= limit:
                return save("CAPPED"), None
            began = process_time()
            event = dict(role=a, stage="prefix", horizon=cap_head, status="BUILDING")
            history.append(event)
            try:
                join = CribJoin(packet, tree, a, choices[a][0], cap_head)
                try:
                    probes[a], hints[a] = try_horizon(join, min(limit, began + PREFIX_CPU), event)
                finally:
                    join.solver.delete()
            except Contradiction:
                probes[a] = "KEYLESS"
            event.update(status=probes[a], cpu_s=process_time() - began)
            save("RUNNING")
    alive = [a for a in order(choices, probes) if probes.get(a) != "KEYLESS"]
    unresolved = []
    for i, a in enumerate(alive):
        began = process_time()
        remaining = limit - began
        if remaining <= 0:
            return save("CAPPED", untried=alive[i:]), None
        # Each eligible role gets a share of the remaining budget. Early proofs
        # leave their unused allowance to the roles that follow.
        end = began + remaining / (len(alive) - i)
        event = dict(role=a, stage="full", horizon=cap_head, status="BUILDING")
        history.append(event)
        try:
            join = CribJoin(packet, tree, a, choices[a][0], cap_head)
        except Contradiction:
            event.update(status="KEYLESS", cpu_s=process_time() - began)
            continue
        status = "CAP"
        try:
            join.hint(hints.get(a))
            for extra, warm_cpu in (*WARM, (cap_full - cap_head, None)):
                horizon = cap_head + extra
                if warm_cpu is not None and horizon >= cap_full:
                    continue
                if process_time() >= end:
                    break
                event["horizon"] = horizon
                join.extend(horizon)
                boundary = end if warm_cpu is None else min(end, process_time() + warm_cpu)
                status, witness = try_horizon(join, boundary, event)
                event.setdefault("passes", []).append(
                    dict(horizon=horizon, status=status, cpu_s=process_time() - began))
                if status == "KEYLESS":
                    break
                if witness:
                    if horizon == cap_full:
                        event.update(status="KEY", cpu_s=process_time() - began)
                        return save("KEY", role=a), witness
                    join.hint(witness)
            event.update(status=status, cpu_s=process_time() - began)
        finally:
            join.solver.delete()
        if status != "KEYLESS":
            unresolved.append(a)
        save("RUNNING")
    return save("CAPPED" if unresolved else "KEYLESS", unresolved=unresolved), None


def main():
    incoming, out, cap, names = argv[1:]
    target = Path(out)
    packet = read(incoming)
    result, key = search(packet, float(cap), lambda row: write(target / "progress.json", row))
    if key is not None:
        naming_limit = process_time() + 1.5
        key = name(key, packet, names, lambda: process_time() < naming_limit)
        verify_key(packet, key, max(map(len, packet["ciphertext"])))
        write(target / "key.json", key)
    write(target / "receipt.json", result)


if __name__ == "__main__":
    main()
