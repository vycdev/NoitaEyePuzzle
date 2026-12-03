"""Replay the remaining frontier decisions and compare nearby seam positions."""

import json
from pathlib import Path
import random
import time

from capacity import search_order, witness
from multi import BINARY, route
from run import OUT, brute_maxima, combine, cpu, load_eyes, receipt, sha, utc


def qualify():
    yes = 0
    for number in range(1, 33):
        rng = random.Random(f"W112|frontier-replay|{number}")
        period = 2 if number <= 16 else 3
        cap = rng.randint(1, 4)
        packet = [tuple(rng.randrange(5) for _ in range(rng.randint(3, 6))) for _ in range(4)]
        for slip in (False, True):
            affected = number % len(packet)
            seams = tuple(range(1, len(packet[affected]))) if slip else ()
            menus = [seams if index == affected else () for index in range(len(packet))]
            expected = min((brute_maxima(packet, period, affected, seam) for seam in seams),
                           default=brute_maxima(packet, period, -1, 0)) <= cap
            result = route(packet, period, cap, menus, False, 2)
            assert result["status"] == ("feasible" if expected else "absent")
            yes += expected
    return {"packets": 32, "cells": 64, "feasible": yes}


def frontier_replay(packet, seams, frontier):
    results = []
    for cap, law, affected in ((40, "fixed", 8), (39, "slip", 4)):
        b_row = next(row for row in frontier["rows"] if row["law"] == law and row["period"] == 16)
        group = next(row for row in b_row["cap_searches"][str(cap)]["groups"]
                     if row["body"] == affected)
        assert group["status"] == "unknown"
        assert all(cell["status"] == "absent" for cell in group["routes"]["natural"]["options"])
        menus = [positions if index == affected and law == "slip" else ()
                 for index, positions in enumerate(seams)]
        trial = route(packet, 16, cap, menus, False, 25)
        assert trial["status"] != "feasible", "The B certificate and D replay disagree"
        results.append({"law": law, "cap": cap, "affected": affected, "trial": trial,
                        "certified": trial["status"] == "absent"})
        print("D", law, cap, trial["status"], flush=True)
    return results


def nearby(packet, seams, deadline):
    cells = []
    for body, positions in enumerate(seams):
        candidates = sorted((seam + move, seam, move) for seam in positions for move in (-1, 0, 1))
        options = [(position, -1) for position, _, _ in candidates]
        assert len(set(options)) == len(options) and all(0 < pos < len(packet[body]) for pos, _ in options)
        trials = {}
        for direction in ("natural", "reversed"):
            remaining = min(12, deadline - cpu() - 0.03)
            if remaining > 0.001:
                trials[direction] = search_order(packet, 16, 40, body, options, direction, remaining)
        results = combine(trials, len(options))
        labeled = []
        for (position, base, move), option, result in zip(candidates, options, results):
            if result["status"] == "feasible":
                replayed = witness(packet, 16, result["origins"], body, option)
                assert replayed["maximum"] <= 40
                result = {**result, "phase_sets": replayed["phase_sets"]}
            labeled.append({"position": position, "physical_seam": base, "relative_to_seam": move,
                            "result": result})
        cells.append({"body": body, "cells": labeled, "routes": trials})
        print("E", body, [(x["position"], x["relative_to_seam"]) for x in labeled
                          if x["result"]["status"] == "feasible"], flush=True)
    return cells


def main():
    start = utc(), time.perf_counter(), cpu()
    tiny = qualify()
    frontier_path = OUT / "frontier.json"
    frontier = json.loads(frontier_path.read_text())
    eye = cpu()
    packet, seams, input_pins = load_eyes()
    assert frontier["input_sha256"] == input_pins
    replayed = frontier_replay(packet, seams, frontier)
    intermediate = cpu()
    cells = nearby(packet, seams, intermediate + 150)
    print("D/E combined Eye CPU", round(cpu() - eye, 3), flush=True)
    assert cpu() - intermediate < 150.5
    receipt("boundary.json", start, {"tiny": tiny, "frontier_replays": replayed, "nearby": cells,
                                    "input_sha256": input_pins, "eye_cpu_seconds": cpu() - eye,
                                    "frontier_sha256": sha(frontier_path.read_bytes()),
                                    "script_sha256": sha(Path(__file__).read_bytes()),
                                    "native_sha256": sha(BINARY.read_bytes())})


if __name__ == "__main__":
    main()
