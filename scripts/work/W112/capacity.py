"""Bracket the least alphabet compatible with each of W112's two clock laws."""

import json
from itertools import groupby
from pathlib import Path
import random
import time

from packed_search import Lanes, masks
from run import OUT, brute_maxima, cpu, load_eyes, pins, receipt, run_route, sha, utc


def physical_phase_sets(packet, period, origins, affected, option):
    seam, change = option
    return [
        sorted({glyph for body, (values, origin) in enumerate(zip(packet, origins))
                for t, glyph in enumerate(values)
                if (t + origin + (change if body == affected and t >= seam else 0)) % period == phase})
        for phase in range(period)
    ]


def search_order(packet, period, cap, affected, options, direction, seconds):
    order = tuple(range(len(packet)))
    if direction == "reversed":
        order = order[::-1]
    changed = order.index(affected)
    trial = run_route("reverse", [packet[body] for body in order], period, cap,
                      changed, options, seconds)
    for row in trial["options"]:
        if row["status"] == "feasible":
            mapped = dict(zip(order, row["origins"]))
            row["origins"] = [(mapped[body] - mapped[0]) % period for body in range(len(packet))]
    return trial


def witness(packet, period, origins, affected, option):
    supports = physical_phase_sets(packet, period, origins, affected, option)
    return {"body": affected, "option": option, "origins": origins, "phase_sets": supports,
            "maximum": max(map(len, supports))}


def coordinate_scout(packet, period, affected, option, parent, deadline, starts):
    lanes = Lanes(period)
    initial = [lanes.pack(masks(body, period, *(option if i == affected else (0, 0))))
               for i, body in enumerate(packet)]
    rotations = [[lanes.rotate(word, origin) for origin in range(period)] for word in initial]
    suffix = "fixed" if option == (0, 0) else f"{affected}|{option[0]}"
    rng = random.Random(f"W112|frontier|{period}|{suffix}")
    zero = (0,) * len(packet)

    def score(occupied):
        sizes = lanes.add_counts(occupied).to_bytes(16 * period, "little")[::16]
        return max(sizes), sum(size * size for size in sizes), sum(sizes)

    def union(origins):
        occupied = 0
        for word, origin in zip(rotations, origins):
            occupied |= word[origin]
        return occupied

    best = score(union(zero)), zero
    completed = 0
    for choice in range(starts):
        if cpu() >= deadline:
            break
        if choice == 0:
            origins = list(parent if parent is not None else zero)
        elif choice == 1 and parent is not None:
            origins = list(zero)
        else:
            origins = [0, *(rng.randrange(period) for _ in packet[1:])]
        order = rng.sample(range(1, len(packet)), len(packet) - 1)
        for _ in range(8):
            changed = False
            for body in order:
                context = 0
                for index, offset in enumerate(origins):
                    if index != body:
                        context |= rotations[index][offset]
                best_origin = min(range(period),
                                  key=lambda offset: (*score(context | rotations[body][offset]), offset))
                changed |= best_origin != origins[body]
                origins[body] = best_origin
            if not changed or cpu() >= deadline:
                break
        best = min(best, (score(union(origins)), tuple(origins)))
        completed += 1
    result = witness(packet, period, best[1], affected, option)
    assert result["maximum"] == best[0][0]
    return {**result, "scout_starts": completed, "score": best[0]}


def qualify():
    comparisons = 0
    for number in range(1, 49):
        rng = random.Random(f"W112|frontier-tiny|{number}")
        period = 2 if number <= 24 else 3
        packet = [tuple(rng.randrange(5) for _ in range(rng.randint(3, 5))) for _ in range(3)]
        for body, values in enumerate(packet):
            options = [(seam, -1) for seam in range(1, len(values))] + [(0, 0)]
            expected = [brute_maxima(packet, period, body, seam) if change else
                        brute_maxima(packet, period, -1, 0) for seam, change in options]
            for option, target in zip(options, expected):
                scout = coordinate_scout(packet, period, body, option, None, cpu() + 1, 3)
                assert scout["maximum"] >= target
            for cap in sorted({value + step for value in expected for step in (0, -1)}):
                for direction in ("natural", "reversed"):
                    raw = search_order(packet, period, cap, body, options, direction, 0.75)
                    for option, minimum, row in zip(options, expected, raw["options"]):
                        assert row["status"] == ("feasible" if minimum <= cap else "absent")
                        if row["status"] == "feasible":
                            result = witness(packet, period, row["origins"], body, option)
                            assert minimum <= result["maximum"] <= cap
                        comparisons += 1
    return {"packets": 48, "exact_route_checks": comparisons}


def cap_search(packet, period, cap, order, options, deadline):
    rows = []
    for affected in order:
        group = options[affected]
        trials = {}
        found = []
        for direction in ("natural", "reversed"):
            remaining = min(6, deadline - cpu() - 0.04)
            if remaining <= 0.001:
                break
            trial = search_order(packet, period, cap, affected, group, direction, remaining)
            trials[direction] = trial
            for option, row in zip(group, trial["options"]):
                if row["status"] == "feasible":
                    found.append(witness(packet, period, row["origins"], affected, option))
            if found:
                break
        if found:
            hit = min(found, key=lambda row: row["maximum"])
            assert hit["maximum"] <= cap
            rows.append({"body": affected, "status": "feasible", "routes": trials})
            return {"status": "feasible", "witness": hit, "groups": rows}
        complete = len(trials) == 2 and all(row["status"] == "absent" for trial in trials.values()
                                             for row in trial["options"])
        rows.append({"body": affected, "status": "absent" if complete else "unknown", "routes": trials})
    return {"status": "absent" if all(row["status"] == "absent" for row in rows) else "unknown",
            "groups": rows}


def next_cap(lower, upper, used):
    candidates = [cap for cap in range(lower, upper) if cap not in used]
    if not candidates:
        return None
    runs = [[cap for _, cap in group] for _, group in groupby(enumerate(candidates),
                                                             key=lambda row: row[1] - row[0])]
    widest = max(runs, key=len)
    return (widest[0] + widest[-1]) // 2


def search_floor(packet, period, name, options, scouts, deadline):
    best = min(scouts, key=lambda row: (row["maximum"], row["score"]))
    candidates = sorted(options, key=lambda body: (min(row["maximum"] for row in scouts
                                                       if row["body"] == body), body))
    lower, upper = 33, best["maximum"]
    trials = {}
    while cpu() < deadline - 0.05:
        cap = next_cap(lower, upper, trials)
        if cap is None:
            break
        result = cap_search(packet, period, cap, candidates, options, deadline)
        trials[cap] = result
        if result["status"] == "absent":
            lower = cap + 1
        if result["status"] == "feasible":
            best = result["witness"]
            upper = best["maximum"]
        print(period, name, cap, result["status"], [lower, upper], flush=True)
    assert lower <= upper
    return {"period": period, "law": name, "lower": lower, "upper": upper, "witness": best,
            "scouts": scouts, "candidate_order": candidates, "cap_searches": trials}


def main():
    start = utc(), time.perf_counter(), cpu()
    tiny = qualify()
    baseline = json.loads((OUT / "eyes.json").read_text())
    eye_started = cpu()
    packet, seams, eye_pins = load_eyes()
    assert baseline["input_sha256"] == eye_pins and baseline["pins"] == pins()
    results = []
    for period in (15, 16):
        fixed_started = cpu()
        fixed = {len(packet) - 1: [(0, 0)]}
        body = next(iter(fixed))
        scout = coordinate_scout(packet, period, body, (0, 0), None, fixed_started + 20, 48)
        fixed_scout_cpu = cpu() - fixed_started
        print(period, "fixed scout", scout["maximum"], scout["scout_starts"], flush=True)
        row = search_floor(packet, period, "fixed", fixed, [scout], fixed_started + 70)
        row["eye_cpu_seconds"] = cpu() - fixed_started
        results.append(row)

        slip_started = cpu()
        slip = {body: [(seam, -1) for seam in group] for body, group in enumerate(seams)}
        scout_deadline = slip_started + max(0, 20 - fixed_scout_cpu)
        scouts = [coordinate_scout(packet, period, body, option, scout["origins"],
                                   scout_deadline, 16)
                  for body, group in slip.items() for option in group]
        print(period, "slip scout", min(row["maximum"] for row in scouts),
              sum(row["scout_starts"] for row in scouts), flush=True)
        row = search_floor(packet, period, "slip", slip, scouts, slip_started + 150)
        row["eye_cpu_seconds"] = cpu() - slip_started
        results.append(row)
    used = cpu() - eye_started
    assert used < 441
    receipt("frontier.json", start, {"tiny": tiny, "rows": results, "eye_cpu_seconds": used,
                                     "input_sha256": eye_pins,
                                     "script_sha256": sha(Path(__file__).read_bytes())})


if __name__ == "__main__":
    main()
