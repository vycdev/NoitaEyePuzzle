"""Qualify and run the W285 unrestricted coordinate-cut follow-up."""

import itertools
import json
import math
import random
import subprocess
import sys
import time

from census import ROOT, RESULTS, SIGN_MENU
from replay285 import physical, physical_buckets


BIN = ROOT / "generated/work_W285"


def native(mode, arrows, n, target, bound, seconds):
    executable = [str(BIN / "unrestricted")] if mode == "unrestricted" else [str(BIN / "cut"), mode]
    packet = [f"{n} {len(arrows)} {target} {bound} {seconds:.6f}"]
    packet.extend(" ".join(map(str, arrow)) for arrow in arrows)
    if seconds <= 0:
        return {"complete": False, "reason": "remaining budget", "cpu_seconds": 0}
    try:
        proc = subprocess.run(executable, input="\n".join(packet) + "\n", text=True, check=True,
                              capture_output=True, timeout=max(12, 3 * seconds + 5))
    except subprocess.TimeoutExpired:
        return {"complete": False, "reason": "wall watchdog", "cpu_seconds": seconds}
    return json.loads(proc.stdout)


def tiny_case(seed):
    rng = random.Random(seed)
    n = 6 + seed % 7
    active = n - (seed % 2)
    count = 3 + seed % 11
    arrows = [(rng.randrange(active), rng.randrange(active), rng.randrange(2)) for _ in range(count)]
    if seed % 3 != 0:
        a, b, odd = arrows[0]
        arrows += [(b, a, odd), (a, a, 1)]
    if seed % 4 == 0:
        a, b, odd = arrows[-1]
        arrows += [(b, a, odd ^ 1)]
    return n, (n + 1) // 2, arrows


def brute_costs(arrows, n, target):
    table = [set() for _ in range(target + 1)]
    support = [set() for _ in range(len(arrows) + 1)]
    for r in range(target + 1):
        for selected in itertools.combinations(range(n), r):
            bits = set(selected)
            violated = tuple(i for i, (a, b, parity) in enumerate(arrows)
                             if ((a in bits) ^ (b in bits)) != parity)
            table[r].add(len(violated))
            if r == target and len(violated) <= 3:
                required = set(violated)
                for d in range(len(violated), 4):
                    for more in itertools.combinations([i for i in range(len(arrows)) if i not in required],
                                                       d - len(violated)):
                        support[d].add(tuple(sorted((*violated, *more))))
    return table, support


def qualify():
    cases = []
    for seed in range(28540, 28572):
        n, target, arrows = tiny_case(seed)
        expected, policy = brute_costs(arrows, n, target)
        minimum = native("min", arrows, n, target, 0, 5)
        assert minimum["complete"] and minimum["costs"] == [min(costs) for costs in expected]
        witness = minimum["witness"]
        assert sum(witness) == target
        assert sum((witness[a] ^ witness[b]) != odd for a, b, odd in arrows) == min(expected[target])
        bounded = native("bounded", arrows, n, target, len(arrows), 5)
        assert bounded["complete"]
        assert bounded["reach"] == [sum(1 << weight for weight, costs in enumerate(expected) if price in costs)
                                    for price in range(len(arrows) + 1)]
        census = native("unrestricted", arrows, n, target, 3, 5)
        required_counts = [len(policy[d]) for d in range(4)]
        assert census["complete"] and [row[2] for row in census["levels"]] == required_counts
        assert [sum(row) for row in census["levels"]] == [math.comb(len(arrows), d) for d in range(4)]
        cases.append({"seed": seed, "n": n, "arrows": len(arrows), "cost": min(expected[target]),
                      "feasible_unrestricted": required_counts,
                      "cpu_seconds": sum(record["cpu_seconds"] for record in (minimum, bounded, census))})
    (RESULTS / "cut_qualification.json").write_text(json.dumps(cases, indent=2) + "\n")
    print(f"Qualified {len(cases)} extra packets", flush=True)


def arrows_for(buckets, signs):
    flags = dict(zip(("E4", "W4", "E5"), signs))
    return [(edge.labels[0], edge.labels[1], flags[edge.coordinates[0][0]] ^ flags[edge.coordinates[1][0]])
            for bucket in buckets for edge in bucket]


def witness_violations(buckets, signs, membership):
    flags = dict(zip(("E4", "W4", "E5"), signs))
    return [[vars(edge) for edge in bucket
             if (membership[edge.labels[0]] ^ flags[edge.coordinates[0][0]]) !=
                (membership[edge.labels[1]] ^ flags[edge.coordinates[1][0]])]
            for bucket in buckets]


def solve_arm(trim, buckets, primary, replay):
    assert json.dumps([[vars(edge) for edge in bucket] for bucket in buckets]) == json.dumps(primary["catalogue"])
    allowance = 900 - primary["cpu_seconds"] - replay["cpu_seconds"]
    budgets = {"min": min(180, 0.375 * allowance), "bounded": min(180, 0.375 * allowance),
               "unrestricted": min(120, 0.25 * allowance)}
    cases = []
    for k, signs in enumerate(SIGN_MENU):
        arrows = arrows_for(buckets, signs)
        minimum = native("min", arrows, 83, 42, 0, budgets["min"] / (4 - k))
        budgets["min"] -= minimum["cpu_seconds"]
        claim = {"signs": signs, "minimum": minimum}
        if minimum["complete"]:
            bits = minimum["witness"]
            violation = witness_violations(buckets, signs, bits)
            assert len(bits) == 83 and set(bits) <= {0, 1} and sum(bits) == 42
            price = minimum["costs"][42]
            assert price == sum(map(len, violation))
            check = native("bounded", arrows, 83, 42, price, budgets["bounded"] / (4 - k))
            budgets["bounded"] -= check["cpu_seconds"]
            if check["complete"]:
                for weight, best in enumerate(minimum["costs"]):
                    achieved_prices = [p for p, mask in enumerate(check["reach"]) if mask & (1 << weight)]
                    assert (min(achieved_prices) if achieved_prices else None) == (best if best <= price else None)
            claim.update({"verification": check, "violations_by_bucket": violation})
        unrestricted = native("unrestricted", arrows, 83, 42, 3, budgets["unrestricted"] / (4 - k))
        budgets["unrestricted"] -= unrestricted["cpu_seconds"]
        if unrestricted["complete"]:
            assert len(unrestricted["levels"]) == 4
            assert [sum(level) for level in unrestricted["levels"]] == [math.comb(len(arrows), d) for d in range(4)]
            first = next((d for d, level in enumerate(unrestricted["levels"]) if level[2]), None)
            if minimum["complete"]:
                assert first == (price if price <= 3 else None)
            assert sum(level[2] for level in unrestricted["levels"]) >= sum(
                row[2] for row in primary["census"][k]["by_deletion_mask"])
        claim["unrestricted"] = unrestricted
        cases.append(claim)
    payload = {"trim": trim, "allowance_before_followup": allowance, "cases": cases}
    (RESULTS / f"cut_trim{trim}.json").write_text(json.dumps(payload, separators=(",", ":")) + "\n")
    summary = [{"signs": case["signs"], "minimum": case["minimum"].get("costs", [None] * 43)[42],
                "replay": case.get("verification", {}).get("complete"),
                "width": [case["minimum"].get("width"), case.get("verification", {}).get("width")],
                "violated": list(map(len, case.get("violations_by_bucket", []))),
                "unrestricted_fits": [row[2] for row in case["unrestricted"]["levels"]],
                "cpu_seconds": sum(case.get(key, {}).get("cpu_seconds", 0)
                                   for key in ("minimum", "verification", "unrestricted"))} for case in cases]
    print(json.dumps({"trim": trim, "summary": summary}), flush=True)


def eye():
    legs, cells = physical.leg_pairs(), physical.physical_labels()
    triple = physical_buckets(legs, cells, 4, (10, 11, 18))
    replay = native("unrestricted", arrows_for(triple, (0, 0, 0)), 83, 42, 1, 5)
    assert replay["complete"] and replay["levels"] == [[0, 1, 0], [0, 61, 7]]
    for trim in (0, 4):
        primary = json.loads((RESULTS / f"eye_trim{trim}.json").read_text())
        checked = json.loads((RESULTS / f"replay_trim{trim}.json").read_text())
        solve_arm(trim, physical_buckets(legs, cells, trim), primary, checked)


if __name__ == "__main__":
    started = time.monotonic()
    {"controls": qualify, "eye": eye}[sys.argv[1]]()
    print(f"Elapsed seconds: {time.monotonic() - started:.3f}")
