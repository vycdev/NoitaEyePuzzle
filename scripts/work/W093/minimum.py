"""Bracket the minimum source alphabet at every short period."""

from itertools import groupby
import json
from pathlib import Path
import random
import time

from frontier import actual_min, compare, protocol, random_packet, scout
from phase import literal_support
from screen import OUT, PERIODS, body_masks, load_eyes, record, sha, utc


def check_multiples():
    rng = random.Random("W093|multiple-oracle")
    checks = []
    for coarse, fine in ((2, 4), (2, 6), (3, 6)):
        strict = 0
        for _ in range(24):
            packet = random_packet(rng, 4, 10)
            wide, narrow = actual_min(packet, coarse), actual_min(packet, fine)
            assert narrow <= wide
            strict += narrow < wide
        checks.append({"periods": (coarse, fine), "cases": 24, "strict": strict})
    return checks


def transfer(packet, rows):
    for coarse in PERIODS:
        left = rows[coarse]
        for fine in range(2 * coarse, max(PERIODS) + 1, coarse):
            right = rows[fine]
            if left["upper"] < right["upper"]:
                origins = left["witness"]["origins"]
                support = literal_support(packet, fine, origins)
                assert max(support) <= left["upper"]
                right["upper"] = max(support)
                right["witness"] = {"origins": origins, "support": support, "inherited_from": coarse}
            if right["lower"] > left["lower"]:
                left["lower"] = right["lower"]
                left["lower_inherited_from"] = fine
    assert all(row["lower"] <= row["upper"] for row in rows.values())


def widest_run(lower, upper, used):
    candidates = [cap for cap in range(lower, upper) if cap not in used]
    runs = [list(group) for _, group in groupby(candidates, lambda cap: cap - candidates.index(cap))]
    if not runs:
        return None
    longest = max(runs, key=len)
    return (longest[0] + longest[-1]) // 2


def main():
    start, clock = utc(), time.perf_counter()
    controls = check_multiples()
    baseline = json.loads((OUT / "eyes.json").read_text())
    pooling = json.loads((OUT / "pooling.json").read_text())
    packet, inputs = load_eyes()
    assert baseline["inputs_sha256"] == pooling["inputs_sha256"] == inputs
    ancestry = {row["period"]: row["total_cpu_seconds"] for row in baseline["rows"]}
    for row in pooling["rows"]:
        ancestry[row["period"]] += row["cpu_seconds"]
    cpu = {}
    rows = {}
    masks_by_period = {}
    for period in PERIODS:
        init = time.process_time()
        masks = masks_by_period[period] = body_masks(packet, period)
        witness = scout(packet, period, masks, init + 5)
        rows[period] = {"period": period, "lower": 33, "upper": witness["maximum"],
                        "scout": witness, "witness": {"origins": witness["origins"],
                                                     "support": witness["support"]},
                        "trials": {}}
        cpu[period] = time.process_time() - init
    transfer(packet, rows)
    for period in reversed(PERIODS):
        row = rows[period]
        init = time.process_time()
        allowance = min(60, 89.5 - ancestry[period])
        deadline = init + allowance - cpu[period]
        checked = row["trials"]
        while time.process_time() < deadline:
            bound = widest_run(row["lower"], row["upper"], checked)
            if bound is None:
                break
            result = compare(packet, period, masks_by_period[period], bound, deadline, (4, 4))
            checked[bound] = result
            if result["status"] == "feasible":
                best = min(result["witnesses"], key=lambda item: max(item["support"]))
                row["upper"] = max(best["support"])
                row["witness"] = best
            if result["status"] == "absent":
                row["lower"] = bound + 1
                row.pop("lower_inherited_from", None)
        cpu[period] += time.process_time() - init
        row["cpu_seconds"] = cpu[period]
        row["baseline_and_pooling_cpu_seconds"] = ancestry[period]
        assert cpu[period] + ancestry[period] < 90
        transfer(packet, rows)
        print(period, [row["lower"], row["upper"]], list(checked),
              round(row["cpu_seconds"], 3), flush=True)
    data = {"inputs_sha256": inputs, "controls": controls, "rows": [rows[p] for p in PERIODS],
            "protocol_sha256": protocol("C"), "script_sha256": sha(Path(__file__).read_bytes()),
            "frontier_sha256": sha(Path(__file__).with_name("frontier.py").read_bytes())}
    record(OUT / "minimum.json", data, start, clock)


if __name__ == "__main__":
    main()
