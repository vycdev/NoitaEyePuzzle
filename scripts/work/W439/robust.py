"""Bound and witness the maximum number of P05 arrows a short complete map can keep."""

from itertools import combinations
from random import Random
import resource
import subprocess
import time

from common import CAP, GENERATED, OUTPUT, Q, SEED, native, read, total_cpu, write
from replay import replay_product


def support_menu(q, cases, cpu_limit):
    lines = [f"{q} {len(cases)}"]
    for cap, arrows in cases:
        fields = [cap, len(arrows)] + [v for edge in arrows for v in edge]
        lines.append(" ".join(map(str, fields)))

    def limit_child():
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_limit, cpu_limit))

    result = subprocess.run([GENERATED / "support"], capture_output=True, text=True, check=True,
                            input="\n".join(lines) + "\n", preexec_fn=limit_child)
    parsed = [list(map(int, row.split())) for row in result.stdout.splitlines()]
    assert len(parsed) == len(cases)
    return [(v[0], set(v[1:])) for v in parsed]


def brute(q, cap, arrows):
    """Direct unrestricted choice of named supports for tiny fields."""
    best = -1
    witnesses = set()
    inv = {x: pow(x, -1, q) for x in range(1, q)}
    for size in range(cap + 1):
        for sites in combinations(range(q), size):
            moved = set(sites)
            for a in range(1, q - 1):
                for b in range(q):
                    mask = 0
                    for j, (x, y) in enumerate(arrows):
                        z = (y - b) * inv[a] % q
                        w = (x + y - b) * inv[a + 1] % q
                        if (x == z and x not in moved) or (x != z and {x, z, w} <= moved):
                            mask |= 1 << j
                    count = bin(mask).count("1")
                    if count > best:
                        best, witnesses = count, set()
                    if count == best:
                        witnesses.add(mask)
    return best, witnesses


def tiny_controls():
    rng = Random(SEED + 6)
    reports = []
    for q in (5, 7):
        batch = []
        for _ in range(24):
            d, cap = rng.randrange(q + 1), rng.randrange(q)
            xs, ys = rng.sample(range(q), d), rng.sample(range(q), d)
            batch.append((cap, list(zip(xs, ys))))
        observed = support_menu(q, batch, 10)
        assert all(want == brute(q, cap, pairs) for (cap, pairs), want in zip(batch, observed))
        reports.append({"field": q, "cases": len(batch)})
    return reports


def subsets(arrows, masks):
    return sorted(tuple(edge for i, edge in enumerate(arrows) if mask & (1 << i)) for mask in masks)


def best_subset(arrows, candidates, deadline):
    reports = []
    for subset in candidates[:64]:
        allowance = min(5, int(deadline - total_cpu()))
        if allowance < 1:
            break
        [answer] = native(Q, [(CAP, subset)], allowance)
        reports.append({"subset": subset, "status": answer["status"], "nodes": answer.get("nodes"),
                        "cpu_seconds": answer["cpu_seconds"]})
        if answer["status"] == "SAT":
            perm = answer["permutation"]
            fits = [pair for pair in arrows if perm[pair[0]] == pair[1]]
            replay_product(Q, perm, fits, answer["product"], CAP)
            return reports, {"result": answer, "fits": fits}
    return reports, None


def main():
    started = time.monotonic()
    cpu_begin = total_cpu()
    deadline = cpu_begin + 180
    tiny = tiny_controls()
    [original] = [row for row in read(OUTPUT / "atlas.json")["rows"] if row["id"] == "P05"]
    arrows = list(map(tuple, original["arrows"]))
    [control] = [row for row in read(OUTPUT / "controls.json")["cohorts"]["short"]
                 if row["matched_row"] == "P05"]
    [support_result, matched] = support_menu(Q, [(15, arrows), (15, control["arrows"])], 60)
    optimum, masks = support_result
    assert matched == (20, {(1 << 20) - 1})
    replay_product(Q, control["native"]["permutation"], control["arrows"],
                   control["native"]["product"], CAP)
    candidates = subsets(arrows, masks)
    compact = read(OUTPUT / "compact.json")
    [boundary] = native(Q, [(18, compact["arrows"])], 5)
    if boundary["status"] == "SAT":
        replay_product(Q, boundary["permutation"], compact["arrows"], boundary["product"], 18)
    lower_witnesses = [
        {"result": row["native"], "fits": [(x, y) for x, y in arrows if row["native"]["permutation"][x] == y]}
        for row in compact["attempts"] if row["status"] == "SAT"
    ]
    top, witness = best_subset(arrows, candidates, deadline)
    next_tier = []
    if witness is None:
        next_subsets = sorted({trial for candidate in candidates[:64]
                               for trial in combinations(candidate, len(candidate) - 1)})
        next_tier, witness = best_subset(arrows, next_subsets, deadline)
    if witness is not None:
        lower_witnesses.append(witness)
    best = max(lower_witnesses, key=lambda answer: len(answer["fits"]))
    replay_product(Q, best["result"]["permutation"], best["fits"], best["result"]["product"], CAP)
    assert len(best["fits"]) <= optimum
    write("robustness.json", {"controls": tiny, "matched_control": matched[0],
                             "compact_rank18": boundary, "relaxed_maximum": optimum,
                             "relaxed_ties": len(masks), "relaxed_masks": sorted(masks),
                             "top_checks": top, "lower_checks": next_tier,
                             "best_complete_witness": best,
                             "minimum_dropped_interval": [len(arrows) - optimum,
                                                          len(arrows) - len(best["fits"])],
                             "cpu_seconds": total_cpu() - cpu_begin,
                             "seconds": time.monotonic() - started})


if __name__ == "__main__":
    main()
