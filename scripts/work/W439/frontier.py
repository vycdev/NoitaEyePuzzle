"""Exhaust P05 repairs in descending retained-arrow cardinality."""

from collections import Counter
import hashlib
from itertools import combinations
from random import Random
import resource
import subprocess
import time

from common import CAP, GENERATED, OUTPUT, Q, SEED, cheap, native, read, total_cpu, write
from replay import cover, replay_product
from robust import subsets


def fixed_menu(q, cases, seconds):
    header = [f"{q} {len(cases)}"]
    for cap, arrows, size in cases:
        terms = [cap, len(arrows), *[v for edge in arrows for v in edge], size]
        header.append(" ".join(map(str, terms)))

    def limit_child():
        resource.setrlimit(resource.RLIMIT_CPU, (seconds, seconds))

    out = subprocess.run([GENERATED / "support", "fixed"], input="\n".join(header) + "\n",
                         capture_output=True, text=True, preexec_fn=limit_child, check=True)
    lines = out.stdout.splitlines()
    assert len(lines) == len(cases)
    result = []
    for line, (_, _, k) in zip(lines, cases):
        size, *bits = map(int, line.split())
        assert size == k
        result.append(set(bits))
    return result


def brute_fixed(q, cap, arrows, target_size):
    seen = set()
    inv = {j: pow(j, -1, q) for j in range(1, q)}
    for size in range(cap + 1):
        for sites in combinations(range(q), size):
            moved = set(sites)
            for a in range(1, q - 1):
                for b in range(q):
                    compatible = []
                    for j, (x, y) in enumerate(arrows):
                        z = (y - b) * inv[a] % q
                        w = (x + y - b) * inv[a + 1] % q
                        if (x == z and x not in moved) or (x != z and {x, z, w} <= moved):
                            compatible.append(j)
                    for xs in combinations(compatible, target_size):
                        seen.add(sum(1 << x for x in xs))
    return seen


def tiny():
    rng = Random(SEED + 6)
    result = []
    for q in (5, 7):
        cards = []
        for i in range(24):
            d, cap = rng.randrange(q + 1), rng.randrange(q)
            pairs = list(zip(rng.sample(range(q), d), rng.sample(range(q), d)))
            if i < 12:
                cards.extend((cap, pairs, k) for k in range(d + 1))
        outputs = fixed_menu(q, cards, 10)
        assert all(masks == brute_fixed(q, cap, pairs, k) for masks, (cap, pairs, k) in zip(outputs, cards))
        result.append({"field": q, "samples": 12, "cardinalities": len(cards)})
    return result


def audit_tier(arrows, masks, deadline):
    counts = Counter()
    unresolved = []
    static_supports = static_nodes = native_nodes = 0
    witness = None
    checked = 0
    for pairs in subsets(arrows, masks):
        remaining = int(deadline - total_cpu())
        if remaining < 1:
            break
        checked += 1
        direct = cheap(Q, pairs)
        if direct["first_fail"] is None:
            [proof] = native(Q, [(CAP, pairs)], min(5, remaining))
            native_nodes += proof.get("nodes", 0)
            if proof["status"] == "SAT":
                fits = [(x, y) for x, y in arrows if proof["permutation"][x] == y]
                replay_product(Q, proof["permutation"], fits, proof["product"], CAP)
                assert set(pairs) <= set(fits)
                witness = {"result": proof, "fits": fits}
                counts["SAT"] += 1
                break
            if proof["status"] == "UNKNOWN":
                counts["native_unknown"] += 1
                unresolved.append(pairs)
                continue
        checked_again = cover(Q, pairs, CAP, deadline)
        assert checked_again["status"] != "SAT"
        static_nodes += checked_again.get("nodes", 0)
        static_supports += checked_again.get("support_sets", 0)
        if checked_again["status"] == "UNSAT":
            assert direct["stages"] == checked_again["charts"]
            counts["UNSAT"] += 1
            counts["cheap_UNSAT"] += direct["first_fail"] is not None
        else:
            counts["replay_unknown"] += 1
            unresolved.append(pairs)
    return {"masks": len(masks), "mask_sha256": hashlib.sha256(
                b"".join(mask.to_bytes(4, "big") for mask in sorted(masks))).hexdigest(),
            "examined": checked, "decisions": counts, "static_supports": static_supports,
            "native_nodes": native_nodes, "static_nodes": static_nodes,
            "unresolved": unresolved, "witness": witness}


def main():
    began = time.monotonic()
    cpu_begin = total_cpu()
    deadline = cpu_begin + 360
    small = tiny()
    [original] = [row for row in read(OUTPUT / "atlas.json")["rows"] if row["id"] == "P05"]
    arrows = list(map(tuple, original["arrows"]))
    previous = read(OUTPUT / "robustness.json")
    lower = len(previous["best_complete_witness"]["fits"])
    upper = previous["relaxed_maximum"]
    tiers = []
    for size in (10, 9, 8):
        if lower == upper or int(deadline - total_cpu()) < 2:
            break
        tier_cpu = total_cpu()
        [masks] = fixed_menu(Q, [(15, arrows, size)], min(60, int(deadline - total_cpu())))
        if size == 10:
            assert masks == set(previous["relaxed_masks"])
        outcome = audit_tier(arrows, masks, deadline)
        outcome.update(size=size, cpu_seconds=total_cpu() - tier_cpu)
        if outcome["witness"] is not None:
            lower = max(lower, len(outcome["witness"]["fits"]))
        if outcome["decisions"]["UNSAT"] == outcome["masks"]:
            upper = min(upper, size - 1)
        tiers.append(outcome)
        write("repair_frontier.json", {"tiers": tiers, "tiny": small, "retained": [lower, upper],
                                     "minimum_dropped_interval": [len(arrows) - upper, len(arrows) - lower],
                                     "cpu_seconds": total_cpu() - cpu_begin,
                                     "seconds": time.monotonic() - began})


if __name__ == "__main__":
    main()
