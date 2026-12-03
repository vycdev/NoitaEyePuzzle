"""Join literal one-insertion repairs by partial directed successor maps."""

import argparse
from bisect import bisect_left
from collections import Counter
from time import perf_counter, process_time

from case_data import (
    check_deadline, csv_suffixes, json_digest, load_witness, pool_index,
    read_receipt, repairs, write_receipt,
)


def check_edges(members, edges):
    successors, predecessors = {}, {}
    for source, target in edges:
        if source in successors and successors[source] != target:
            return None, "successor"
        if target in predecessors and predecessors[target] != source:
            return None, "predecessor"
        successors[source] = target
        predecessors[target] = source

    visited = set()
    for start in successors:
        current = start
        path = set()
        while current in successors and current not in visited:
            if current in path:
                # The in-degree condition prevents any extra path entering a cycle.
                if len(path) != len(members):
                    return None, "proper_cycle"
                break
            path.add(current)
            current = successors[current]
        visited.update(path)
    return tuple(sorted(successors.items())), None


def complete(members, edges):
    successors = dict(edges)
    heads = sorted(set(members) - set(successors.values()))
    for head, next_head in zip(heads, heads[1:] + heads[:1]):
        tail = head
        while tail in successors:
            tail = successors[tail]
        successors[tail] = next_head
    order = [min(members)]
    while len(order) < len(members):
        order.append(successors[order[-1]])
    assert len(set(order)) == len(members) and successors[order[-1]] == order[0]
    return tuple(order)


def body_domain(body, pools, clamped, deadline):
    owner = pool_index(pools)
    positions = [[] for _ in pools]
    projections = [[] for _ in pools]
    for gap, label in enumerate(body):
        index = owner[label]
        positions[index].append(gap)
        projections[index].append(label)
    original = [check_edges(pool, zip(row, row[1:])) for pool, row in zip(pools, projections)]
    broken = {i for i, (_, problem) in enumerate(original) if problem}
    domain, legal = {}, []
    causes = Counter()
    clamped_edges, clamped_failure = None, None
    checked = 0
    for repair in repairs(sorted(owner), len(body)):
        check_deadline(deadline)
        checked += 1
        affected = None if repair is None else owner[repair[0]]
        problem = None
        if broken - {affected}:
            pool = min(broken - {affected})
            problem = (pool, original[pool][1])
        elif affected is not None:
            label, gap = repair
            local = bisect_left(positions[affected], gap)
            previous = projections[affected]
            row = [*previous[:local], label, *previous[local:]]
            updated, issue = check_edges(pools[affected], zip(row, row[1:]))
            if issue:
                problem = (affected, issue)
        if problem is not None:
            if repair == clamped:
                clamped_failure = problem
            causes[f"{problem[0]}/{problem[1]}"] += 1
            continue
        signature = tuple(updated if i == affected else raw for i, (raw, _) in enumerate(original))
        legal.append(repair)
        domain.setdefault(signature, repair)
        if repair == clamped:
            clamped_edges = signature
    assert len(legal) + sum(causes.values()) == checked
    assert clamped in legal or clamped_failure is not None
    return domain, clamped_edges, {
        "menu": checked,
        "legal": len(legal),
        "legal_sha256": json_digest(legal),
        "distinct_signatures": len(domain),
        "first_repair": legal[0] if legal else None,
        "no_insertion_broken_pools": [[i, original[i][1]] for i in sorted(broken)],
        "rejections_by_first_detected_issue": dict(sorted(causes.items())),
        "clamped_legal": clamped_edges is not None,
        "clamped_failure": clamped_failure,
    }


def join(pools, domains, deadline):
    body_order = sorted(range(len(domains)), key=lambda index: (len(domains[index]), index))
    chosen = [None] * len(domains)
    stats = {"body_order": body_order, "nodes": 0, "branches": 0, "rejections": {}}
    rejected = Counter()

    def visit(depth, current):
        check_deadline(deadline)
        stats["nodes"] += 1
        if depth == len(domains):
            return current
        body = body_order[depth]
        for signature, repair in domains[body].items():
            check_deadline(deadline)
            stats["branches"] += 1
            merged = []
            for pool, (members, old_edges, next_edges) in enumerate(zip(pools, current, signature)):
                combined, issue = check_edges(members, (*old_edges, *next_edges))
                if issue:
                    rejected[f"{body}/{pool}/{issue}"] += 1
                    break
                merged.append(combined)
            else:
                chosen[body] = repair
                found = visit(depth + 1, tuple(merged))
                if found is not None:
                    return found
        return None

    try:
        joined = visit(0, ((),) * len(pools))
    except TimeoutError:
        return {"status": "capped", **stats, "rejections": dict(rejected)}
    if joined is None:
        return {"status": "exhausted", **stats, "rejections": dict(rejected)}
    return {
        "status": "witness", **stats, "rejections": dict(rejected), "repairs": chosen,
        "orders": [complete(pool, edges) for pool, edges in zip(pools, joined)],
    }


def solve(bodies, pools, clamped, deadline):
    inputs = [body_domain(body, pools, repair, deadline) for body, repair in zip(bodies, clamped)]
    domains, fixed_edges, local = zip(*inputs)
    fixed = [{edges: repair} if edges is not None else {} for edges, repair in zip(fixed_edges, clamped)]
    return {
        "local": local,
        "free": join(pools, domains, deadline),
        "clamped": join(pools, fixed, deadline),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("controls", "eye"))
    phase = parser.parse_args().phase
    start, wall = process_time(), perf_counter()
    cap = 90 if phase == "controls" else 300
    try:
        if phase == "controls":
            from synthetics import primary_controls

            result = primary_controls(start + cap)
        else:
            assert read_receipt("explicit_controls.json")["status"] == "passed"
            pools, clamped = load_witness(verify_original=True)
            bodies, source = csv_suffixes()
            result = solve(bodies, pools, clamped, start + cap)
            result.update({
                "status": "complete", "csv_sha256": source, "suffix_sha256": json_digest(bodies),
                "clamped_repairs_suffix_offsets": clamped,
            })
    except TimeoutError:
        result = {"status": "capped"}
    result.update(cpu_cap=cap, cpu_seconds=process_time() - start, wall_seconds=perf_counter() - wall)
    write_receipt(f"successors_{phase}.json", result)
    print(phase, result["status"], {key: result[key]["status"] for key in ("free", "clamped") if key in result})


if __name__ == "__main__":
    main()
