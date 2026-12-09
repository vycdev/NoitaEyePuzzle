"""Replay only independently listed chart/support branches at an unresolved repair tier."""

from collections import Counter, defaultdict
from itertools import combinations
import resource
import subprocess
import time

from common import CAP, GENERATED, OUTPUT, Q, native, product, read, total_cpu, write
from replay import closed_lengths, cover, replay_product


def chart_menu(arrows, cost, size, seconds=35):
    flat = [v for edge in arrows for v in edge]
    request = f"{Q} 1\n" + " ".join(map(str, [cost - 1, len(arrows), *flat, size])) + "\n"

    def limit_child():
        resource.setrlimit(resource.RLIMIT_CPU, (seconds, seconds))

    command = [GENERATED / "support_charts", "charts"]
    result = subprocess.run(command, input=request, capture_output=True, text=True, check=True,
                            preexec_fn=limit_child)
    observed_size, *values = map(int, result.stdout.split())
    assert observed_size == size
    charts = defaultdict(list)
    for token in values:
        mask, chart = divmod(token, 1 << 13)
        a, b = divmod(chart, Q)
        assert 0 <= a < Q - 2
        charts[mask].append((a + 1, b))
    return charts


class Capped(Exception):
    pass


def static(arrows, cost, charts, deadline):
    sensors = Counter()
    field = set(range(Q))
    if len({(x + y) % Q for x, y in arrows}) != len(arrows):
        return {"status": "UNSAT", "counts": sensors}

    def assign(arcs, unseen, outputs, sums, support, coefficient, divisor):
        if sensors["nodes"] == 2_000_000 or (sensors["nodes"] % 256 == 0 and total_cpu() >= deadline):
            raise Capped
        sensors["nodes"] += 1
        if not unseen:
            sensors["complete"] += 1
            return arcs.copy() if len(support) + len(closed_lengths(arcs)) <= cost else None
        lists = [
            ([(y, (x + coefficient * y) * divisor % Q) for y in sorted(outputs - {x})
              if (x + coefficient * y) * divisor % Q in sums], x)
            for x in sorted(unseen)
        ]
        allowed, x = min(lists, key=lambda row: len(row[0]))
        for y, z in allowed:
            arcs[x] = y
            result = assign(arcs, unseen - {x}, outputs - {y}, sums - {z},
                            support, coefficient, divisor)
            del arcs[x]
            if result is not None:
                return result
        return None

    try:
        for a, b in charts:
            observed = {(a * x + b) % Q: y for x, y in arrows}
            arcs = {x: y for x, y in observed.items() if x != y}
            stationary = observed.keys() - arcs.keys()
            divisor = pow(a + 1, -1, Q)
            sums = {(u + a * y) * divisor % Q for u, y in arcs.items()}
            required = arcs.keys() | set(arcs.values()) | sums
            assert not required & stationary and len(required) < cost
            closed = closed_lengths(arcs)
            possible = sorted(field - required - stationary)
            for n in range(min(cost - len(required), len(possible)) + 1):
                length = len(required) + n
                if length + len(closed) + (length > sum(closed)) > cost:
                    break
                for optional in combinations(possible, n):
                    if sensors["supports"] == 150_000:
                        raise Capped
                    sensors["supports"] += 1
                    support = required | set(optional)
                    result = assign(arcs, support - arcs.keys(), support - set(arcs.values()),
                                    support - sums, support, a, divisor)
                    if result is not None:
                        reference = tuple((a * x + b) % Q for x in range(Q))
                        permutation = [result.get(y, y) for y in reference]
                        word = product(Q, permutation, a, b)
                        replay_product(Q, permutation, arrows, word, cost)
                        return {"status": "SAT", "counts": sensors, "affine": [a, b],
                                "result": {"permutation": permutation, "product": word}}
    except Capped:
        return {"status": "UNKNOWN", "counts": sensors}
    return {"status": "UNSAT", "counts": sensors}


def check_controls(compact, deadline):
    controls = [(row["arrows"], row["cap"], row["published"])
                for row in read(OUTPUT / "qualification.json")["historical"]]
    controls.append((compact, CAP, "UNSAT"))
    results = []
    for arrows, cost, expected in controls:
        d = len(arrows)
        charts = chart_menu(arrows, cost, d)
        proof = static(arrows, cost, charts.get((1 << d) - 1, []), deadline)
        assert proof["status"] == expected
        results.append({"exposure": d, "cap": cost, **proof})
    return results


def check_odd(arrows, cap, deadline):
    remaining = min(20, int(deadline - total_cpu()))
    if remaining < 1:
        return {"status": "UNKNOWN"}
    [row] = native(Q, [(cap, arrows)], remaining)
    if row["status"] == "SAT":
        replay_product(Q, row["permutation"], arrows, row["product"], cap)
    elif row["status"] == "UNSAT":
        row["replay"] = cover(Q, arrows, cap, deadline)
        assert row["replay"]["status"] != "SAT"
    return row


def tier(arrows, cardinality, deadline):
    menus = chart_menu(arrows, CAP, cardinality, seconds=min(35, int(deadline - total_cpu())))
    counts = Counter()
    checked = 0
    candidates = []
    for mask, charts in menus.items():
        pairs = tuple(edge for i, edge in enumerate(arrows) if mask & (1 << i))
        candidates.append((pairs, charts))
    witness = None
    for pairs, charts in sorted(candidates):
        if total_cpu() >= deadline:
            break
        checked += 1
        result = static(pairs, CAP, charts, deadline)
        counts.update(result["counts"])
        counts[result["status"]] += 1
        if result["status"] == "SAT":
            result["fits"] = [(x, y) for x, y in arrows if result["result"]["permutation"][x] == y]
            replay_product(Q, result["result"]["permutation"], result["fits"],
                           result["result"]["product"], CAP)
            witness = result
            break
    return {"size": cardinality, "masks": len(menus), "examined": checked, "counts": counts,
            "chart_mask_pairs": sum(map(len, menus.values())), "witness": witness}


def main():
    begun = time.monotonic()
    cpu_begin = total_cpu()
    previous = read(OUTPUT / "repair_frontier.json")
    charged = (
        previous["cpu_seconds"] + read(OUTPUT / "qualification.json")["cpu_seconds"] +
        read(OUTPUT / "atlas.json")["control_budget_cpu"] + read(OUTPUT / "controls.json")["cpu_seconds"] +
        sum(read(OUTPUT / file)["cpu_seconds"] for file in (
            "separation.json", "relabel.json", "compact.json", "robustness.json",
        ))
    )
    deadline = cpu_begin + min(180, 800 - charged)
    [original] = [row for row in read(OUTPUT / "atlas.json")["rows"] if row["id"] == "P05"]
    arrows = list(map(tuple, original["arrows"]))
    compact = read(OUTPUT / "compact.json")["arrows"]
    controls = check_controls(compact, deadline)
    odd = {"compact_rank17": check_odd(compact, 17, deadline), "full_rank39": check_odd(arrows, 39, deadline)}
    lower, upper = previous["retained"]
    tiers = []
    for cardinality in range(upper, lower, -1):
        if int(deadline - total_cpu()) < 2:
            break
        outcome = tier(arrows, cardinality, deadline)
        completed = next((row for row in previous["tiers"] if row["size"] == cardinality), None)
        if completed:
            assert completed["masks"] == outcome["masks"]
        if outcome["counts"]["UNSAT"] == outcome["masks"]:
            upper = cardinality - 1
        if outcome["witness"]:
            lower = max(lower, len(outcome["witness"]["fits"]))
        tiers.append(outcome)
        if lower == upper:
            break
    write("batch_replay.json", {"controls": controls, "odd_caps": odd, "tiers": tiers,
                                "retained": [lower, upper],
                                "minimum_dropped_interval": [len(arrows) - upper, len(arrows) - lower],
                                "cpu_seconds": total_cpu() - cpu_begin,
                                "seconds": time.monotonic() - begun})


if __name__ == "__main__":
    main()
