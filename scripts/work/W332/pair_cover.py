"""Find and independently check a smaller disjunction of forced label pairs."""

import argparse
import hashlib
import itertools
import json
import time
from collections import defaultdict

from fast_forest import verify_ledger
from replay import ArrowForest
from run332 import CPU_CAP, MENUS, OUTPUT, child_cpu, load_ledger, load_menus, save, slope_proof


def cpu():
    return time.process_time() + child_cpu()


def covering_masks(forest, cases, deadline):
    rows = (len(cases) + 7) // 8
    coverage = defaultdict(lambda: bytearray(rows))
    for i, (slopes, _) in enumerate(cases):
        if cpu() >= deadline:
            raise TimeoutError
        system, graph = forest.system(slopes, anchors=False)
        assert system.consistent
        groups = defaultdict(list)
        for label in forest.labels:
            groups[system.reduce(graph[label])].append(label)
        byte, bit = i // 8, 1 << (i % 8)
        for labels in groups.values():
            for pair in itertools.combinations(labels, 2):
                coverage[pair][byte] |= bit
    return {pair: int.from_bytes(mask, "little") for pair, mask in sorted(coverage.items())}


def greedy_cover(masks, count, deadline):
    remaining = (1 << count) - 1
    assignment = [None] * count
    selected = []
    while remaining:
        if cpu() >= deadline:
            raise TimeoutError
        chosen = max(masks, key=lambda pair: bin(masks[pair] & remaining).count("1"))
        included = masks[chosen] & remaining
        assert included
        remaining ^= included
        selected.append({"pair": chosen, "newly_covered": bin(included).count("1")})
        while included:
            lowest = included & -included
            assignment[lowest.bit_length() - 1] = len(selected) - 1
            included ^= lowest
    return selected, assignment


def run(menu):
    start = cpu()
    receipt = json.loads((OUTPUT / f"{menu}.json").read_text())
    audit = json.loads((OUTPUT / f"{menu}_collision_audit.json").read_text())
    assert receipt["verdict"] == "EXCLUDED" and not receipt["counts"]["E"]
    prior = receipt["timing"]["aggregate_cpu_seconds"] + audit["cpu_seconds"]
    limit = min(240, CPU_CAP - prior - 2)
    if limit <= 0:
        raise TimeoutError("no remaining W332 menu allowance")
    deadline = start + limit
    counts = receipt["counts"]
    verified = 0
    proof = []
    assigned = []
    try:
        maps = load_menus()[menu]
        slopes, _, _ = slope_proof(maps, time.process_time() + deadline - cpu())
        assert hashlib.sha256(json.dumps(slopes).encode()).hexdigest() == receipt["slope_domain_sha256"]
        ledger = load_ledger(menu)
        assert len(ledger) == len(slopes) == receipt["verified_rejections"]
        forest = ArrowForest(83, maps)
        cases = [(slopes[i], row[1]) for i, row in enumerate(ledger) if row[0] == "C"]
        assert len(cases) == counts["C"]
        all_pairs = covering_masks(forest, cases, deadline)
        proof, assigned = greedy_cover(all_pairs, len(cases), deadline)
        changed_ledger = [["C", dimension, proof[slot]["pair"]] for (_, dimension), slot in zip(cases, assigned)]
        verified = verify_ledger(83, maps, [values for values, _ in cases], changed_ledger,
                                 deadline - cpu(), cpu)
    except TimeoutError:
        pass
    elapsed = cpu() - start
    complete = verified == counts["C"] and elapsed <= limit
    if not complete:
        proof, assigned = [], []
    report = {"menu": menu, "complete": complete, "anchor_pair": receipt["used_labels"][:2],
              "inconsistent_tuples_covered_by_anchor_pair": counts["I"], "new_collisions_replayed": verified,
              "covering_pairs": proof, "assignment_over_original_C_entries": assigned,
              "has_two_pair_minimum": complete and bool(counts["I"]) and len(proof) == 1
              and audit["universal_pair_excluded"], "cpu_seconds": elapsed,
              "total_cpu_upper_seconds": prior + elapsed}
    save(f"{menu}_pair_cover.json", report, compact=True)
    print({"menu": menu, "complete": complete, "additional_pairs": len(proof),
           "new_collisions_replayed": verified, "has_two_pair_minimum": report["has_two_pair_minimum"],
           "cpu_seconds": elapsed}, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("menu", choices=MENUS)
    run(parser.parse_args().menu)
