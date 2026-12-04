"""Verify exact three-bucket cost frontiers through five deletions per pair."""

import itertools
import json
import random
import subprocess
import sys
import time

from calibrate import follow_cpu, quota_groups
from census import RESULTS, SIGN_MENU
from follow285 import BIN, native, witness_violations
from replay285 import physical, physical_buckets


def frontier(arrows, n, target, bound, alignment, seconds):
    if seconds <= 0:
        return {"complete": False, "reason": "remaining budget", "cpu_seconds": 0}
    packet = [f"{n} {len(arrows)} {target} {bound} {alignment} {seconds:.6f}"]
    packet += [" ".join(map(str, arrow)) for arrow in arrows]
    try:
        run = subprocess.run([str(BIN / "frontier")], input="\n".join(packet) + "\n", text=True,
                             check=True, capture_output=True, timeout=max(12, 3 * seconds + 5))
    except subprocess.TimeoutExpired:
        return {"complete": False, "reason": "wall watchdog", "cpu_seconds": seconds}
    return json.loads(run.stdout)


def unpack(code, quota):
    base = quota + 1
    return (code % base, code // base % base, code // (base * base))


def costs(arrows, bits):
    result = [0, 0, 0]
    for a, b, odd, bucket in arrows:
        result[bucket] += (bits[a] ^ bits[b]) != odd
    return tuple(result)


def check_witness(arrows, row, n, target, upper):
    if row["complete"] and row["codes"]:
        bits = row["witness"]
        assert len(bits) == n and set(bits) <= {0, 1} and sum(bits) == target
        assert costs(arrows, bits) == unpack(row["selected_code"], upper)
        assert row["selected_code"] in row["codes"]


def exhaustive(arrows, n, target, quota):
    attainable = set()
    for ones in itertools.combinations(range(n), target):
        labels = set(ones)
        bits = [x in labels for x in range(n)]
        counts = costs(arrows, bits)
        if max(counts) <= quota:
            attainable.add(counts)
    return attainable


def qualify():
    cases = []
    for seed in range(28700, 28732):
        rng = random.Random(seed)
        n = 6 + seed % 5
        quota = 1 + seed % 5
        arrows = []
        for _ in range(9 + seed % 9):
            entry = (rng.randrange(n), rng.randrange(n), rng.randrange(2), rng.randrange(3))
            arrows.append(entry)
            if rng.randrange(5) == 0:
                a, b, odd, group = entry
                arrows.append((b, a, odd, group))
        target = (n + 1) // 2
        expected = exhaustive(arrows, n, target, quota)
        for alignment in (0, 1):
            got = frontier(arrows, n, target, quota, alignment, 5)
            assert got["complete"] and {unpack(code, quota) for code in got["codes"]} == expected
            check_witness(arrows, got, n, target, quota)
        independent = native("vectors", arrows, n, target, quota, 5)
        assert independent["complete"] and {unpack(code, quota) for code in independent["codes"]} == expected
        cases.append({"seed": seed, "n": n, "arrows": len(arrows), "quota": quota, "vectors": len(expected)})
    assert 0 < sum(case["vectors"] > 0 for case in cases) < len(cases)
    (RESULTS / "frontier_qualification.json").write_text(json.dumps(cases, indent=2) + "\n")
    print(f"Qualified {len(cases)} three-bucket cost vectors", flush=True)


def pareto(vectors):
    return sorted(item for item in vectors if not any(other != item and all(
        u <= v for u, v in zip(other, item)) for other in vectors))


def eye():
    legs, cells = physical.leg_pairs(), physical.physical_labels()
    calibration = json.loads((RESULTS / "calibration.json").read_text())
    for trim in (0, 4):
        base = json.loads((RESULTS / f"eye_trim{trim}.json").read_text())
        proof = json.loads((RESULTS / f"replay_trim{trim}.json").read_text())
        costs_table = json.loads((RESULTS / f"cut_trim{trim}.json").read_text())["cases"]
        endpoint = json.loads((RESULTS / "endpoints.json").read_text())["cpu_seconds"] if trim == 4 else 0
        calib_limit = 150
        calib_used = calib_limit - calibration["budgets_remaining"][str(trim)]["native"]
        calib_used += sum(row["cpu_seconds"] for row in calibration["independent_replays"] if row["trim"] == trim)
        initial = json.loads((RESULTS / f"frontier_first_trim{trim}.json").read_text())
        first_cpu = [sum(row["replays"][order]["cpu_seconds"] for row in initial) for order in (0, 1)]
        remaining_cpu = (900 - base["cpu_seconds"] - proof["cpu_seconds"] - follow_cpu(trim) - endpoint
                         - calib_used - sum(first_cpu))
        availability = [min(60 - spent, remaining_cpu / 2) for spent in first_cpu]
        buckets = physical_buckets(legs, cells, trim)
        table = []
        for sign_id, signs in enumerate(SIGN_MENU):
            arrows = [(*entry, bucket) for bucket, group in enumerate(quota_groups(buckets, signs)) for entry in group]
            row = []
            for alignment in (0, 1):
                result = frontier(arrows, 83, 42, 5, alignment, availability[alignment] / (4 - sign_id))
                availability[alignment] -= result["cpu_seconds"]
                check_witness(arrows, result, 83, 42, 5)
                previous = initial[sign_id]["replays"][alignment]
                if previous["complete"] and result["complete"]:
                    assert previous["codes"] == result["codes"]
                row.append(result)
            if all(result["complete"] for result in row):
                a, b = row
                assert a["codes"] == b["codes"]
                vectors = [unpack(code, 5) for code in a["codes"]]
                min_quota = min(map(max, vectors)) if vectors else None
                if vectors:
                    violations = witness_violations(buckets, signs, a["witness"])
                    assert tuple(map(len, violations)) == unpack(a["selected_code"], 5)
                    assert max(map(len, violations)) == min_quota
                    total = costs_table[sign_id]["minimum"].get("costs", [None] * 43)[42]
                    if total is not None:
                        assert total <= min(map(sum, vectors))
                else:
                    violations = []
                original_fit = sum(counts[2] for counts in base["census"][sign_id]["by_deletion_mask"])
                assert bool(vectors and min_quota <= 1) == bool(original_fit)
                summary = {"complete": True, "min_quota": min_quota, "pareto": pareto(vectors),
                           "selected_violations": violations, "count_vectors": len(vectors)}
            else:
                summary = {"complete": False}
            table.append({"signs": signs, "replays": row, **summary})
        (RESULTS / f"frontier_trim{trim}.json").write_text(json.dumps(table, separators=(",", ":")) + "\n")
        print(json.dumps({"trim": trim, "summary": [
            {"signs": row["signs"], "complete": row["complete"], "min_quota": row.get("min_quota"),
             "peaks": [run.get("peak") for run in row["replays"]], "different_orders":
                 row["replays"][0].get("order") != row["replays"][1].get("order"),
             "cpu_seconds": sum(run["cpu_seconds"] for run in row["replays"]),
             "pareto": row.get("pareto"), "count_vectors": row.get("count_vectors")} for row in table]}), flush=True)


def tree_replay():
    trim = 0
    legs, cells = physical.leg_pairs(), physical.physical_labels()
    buckets = physical_buckets(legs, cells, trim)
    resumed = json.loads((RESULTS / f"frontier_trim{trim}.json").read_text())
    first = json.loads((RESULTS / f"frontier_first_trim{trim}.json").read_text())
    left = 60 - sum(row["replays"][1]["cpu_seconds"] for attempt in (first, resumed) for row in attempt)
    cases = []
    for sign_id, record in enumerate(resumed):
        signs = record["signs"]
        arrows = [(*entry, bucket) for bucket, group in enumerate(quota_groups(buckets, signs)) for entry in group]
        checked = native("vectors", arrows, 83, 42, 5, max(0, left) / (4 - sign_id))
        left -= checked["cpu_seconds"]
        source = record["replays"][0]
        row = {"signs": signs, "verification": checked, "complete": False}
        if source["complete"] and checked["complete"]:
            assert source["codes"] == checked["codes"]
            vectors = [unpack(code, 5) for code in source["codes"]]
            row.update({"complete": True, "count_vectors": len(vectors), "pareto": pareto(vectors)})
            if vectors:
                check_witness(arrows, source, 83, 42, 5)
                violation = witness_violations(buckets, signs, source["witness"])
                assert tuple(map(len, violation)) == unpack(source["selected_code"], 5)
                quota = min(map(max, vectors))
                assert max(map(len, violation)) == quota
                row.update({"min_quota": quota, "selected_violations": violation})
        cases.append(row)
    (RESULTS / "frontier_tree_trim0.json").write_text(json.dumps(cases, separators=(",", ":")) + "\n")
    print(json.dumps([{k: v for k, v in row.items() if k != "selected_violations"} for row in cases]), flush=True)


if __name__ == "__main__":
    started = time.monotonic()
    {"controls": qualify, "eye": eye, "tree": tree_replay}[sys.argv[1]]()
    print(f"Elapsed seconds: {time.monotonic() - started:.3f}")
