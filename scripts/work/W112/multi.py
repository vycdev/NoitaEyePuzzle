"""Test exactly one missed advance in each of three different Eye panels."""

import json
from itertools import combinations, product
from math import prod
from pathlib import Path
import random
import subprocess
import time

from run import LENGTHS, OUT, ROOT, cpu, load_eyes, receipt, repeats, sha, utc

BINARY = ROOT / "generated/work_W112/multi_search"


def replay(packet, period, origins, seams):
    assert len(packet) == len(origins) == len(seams) and origins[0] == 0
    supports = [set() for _ in range(period)]
    for body, origin, seam in zip(packet, origins, seams):
        assert 0 <= origin < period and 0 <= seam < len(body)
        phase = origin
        for t, glyph in enumerate(body):
            if t > 0 and t == seam:
                phase = (phase - 1) % period
            supports[phase].add(glyph)
            phase = (phase + 1) % period
    return [sorted(phase) for phase in supports]


def route(packet, period, cap, menus, reverse, allowance):
    header = [period, cap, len(packet), int(reverse), f"{allowance:.8f}"]
    rows = [header, *([len(body), len(menu), *body, *menu] for body, menu in zip(packet, menus))]
    payload = "\n".join(" ".join(map(str, row)) for row in rows)
    try:
        raw = subprocess.run([str(BINARY)], input=payload, text=True, capture_output=True, check=True,
                             timeout=max(8, 6 * allowance + 3)).stdout.splitlines()
    except subprocess.TimeoutExpired:
        return {"status": "unknown", "wall_watchdog": True}
    status, used, *statistics = raw[0].split()
    assert status in ("feasible", "absent", "unknown")
    keys = ("nodes", "placements", "unchanged_states", "memo_hits", "memo_states")
    result = {"status": status, "cpu_seconds": float(used), **dict(zip(keys, map(int, statistics)))}
    if status == "feasible":
        seams, origins = map(list, zip(*(map(int, row.split()) for row in raw[1:])))
        assert all(seam in (menu or (0,)) for seam, menu in zip(seams, menus))
        sets = replay(packet, period, origins, seams)
        assert max(map(len, sets)) <= cap
        result.update(seams=seams, origins=origins, phase_sets=sets)
    return result


def compare(packet, period, cap, menus, deadline):
    trials = []
    for reverse in (False, True):
        allowance = min(2, deadline - cpu() - 0.03)
        if allowance > 0.001:
            trials.append(route(packet, period, cap, menus, reverse, allowance))
    witnesses = [trial for trial in trials if trial["status"] == "feasible"]
    absences = sum(trial["status"] == "absent" for trial in trials)
    assert not witnesses or not absences
    output = {"status": "feasible" if witnesses else "absent" if absences == 2 else "unknown",
              "routes": trials}
    if witnesses:
        output["witness"] = min(witnesses, key=lambda row: max(map(len, row["phase_sets"])))
    return output


def tiny():
    cases = []
    for number in range(1, 41):
        rng = random.Random(f"W112|multi-tiny|{number}")
        period = 2 if number <= 20 else 3
        cap = rng.randint(1, 3)
        lengths = [rng.randint(3, 5) for _ in range(rng.randint(4, 5))]
        affected = rng.sample(range(len(lengths)), 2 + (number // 2) % 2)
        menus = [tuple(sorted(rng.sample(range(1, length), rng.randint(2, length - 1))))
                 if index in affected else () for index, length in enumerate(lengths)]
        if number % 2:
            packet = [tuple(rng.randrange(5) for _ in range(length)) for length in lengths]
        else:
            known = [rng.choice(menu) if menu else 0 for menu in menus]
            origins = (0, *(rng.randrange(period) for _ in lengths[1:]))
            charts = [rng.sample(range(5), cap) for _ in range(period)]
            packet = [
                tuple(charts[(t + origin - (0 < known[i] <= t)) % period][rng.randrange(cap)]
                      for t in range(length))
                for i, (length, origin) in enumerate(zip(lengths, origins))
            ]
        feasible = 0
        total = 0
        for seams in product(*(menu or (0,) for menu in menus)):
            for suffix in product(range(period), repeat=len(packet) - 1):
                origins = (0,) + suffix
                phase_sets = [{glyph for body, origin, seam in zip(packet, origins, seams)
                               for t, glyph in enumerate(body)
                               if (t + origin - (0 < seam <= t)) % period == phase}
                              for phase in range(period)]
                feasible += max(map(len, phase_sets)) <= cap
                total += 1
        trial = compare(packet, period, cap, menus, float("inf"))
        assert all(row["status"] == ("feasible" if feasible else "absent") for row in trial["routes"])
        cases.append({"case": number, "period": period, "cap": cap, "placements": total,
                      "feasible": feasible})
    return cases


def full_plant(number):
    rng = random.Random(f"W112|multi-plant|{number}")
    period = 15 if number <= 4 else 16
    cap = 30 if number % 2 else 32
    affected = sorted(rng.sample(range(len(LENGTHS)), 3))
    menus = [tuple(range(25, length, 26)) if i in affected else () for i, length in enumerate(LENGTHS)]
    seams = [rng.choice(menu) if menu else 0 for menu in menus]
    origins = (0, *(rng.randrange(period) for _ in LENGTHS[1:]))
    phases = [[(t + origin - (0 < seam <= t)) % period for t in range(length)]
              for length, origin, seam in zip(LENGTHS, origins, seams)]
    for attempt in range(1, 129):
        charts = [rng.sample(range(83), cap) for _ in range(period)]
        decks = [[] for _ in range(period)]
        source, packet = [], []
        exhausted = False
        for body in phases:
            symbols, coded = [], []
            for phase in body:
                if not decks[phase]:
                    decks[phase] = rng.sample(range(cap), cap)
                deck = decks[phase]
                slot = len(deck) - 1
                while slot >= 0 and coded and charts[phase][deck[slot]] == coded[-1]:
                    slot -= 1
                if slot < 0:
                    exhausted = True
                    break
                symbol = deck.pop(slot)
                symbols.append(symbol)
                coded.append(charts[phase][symbol])
            if exhausted:
                break
            source.append(symbols)
            packet.append(coded)
        if not exhausted:
            break
    else:
        raise RuntimeError(f"No-double generation cap in case {number}")
    assert not any(map(repeats, packet))
    inverse = [{glyph: source for source, glyph in enumerate(chart)} for chart in charts]
    for body, source_body, origin, seam in zip(packet, source, origins, seams):
        clock = origin
        recovered = []
        for index, glyph in enumerate(body):
            if seam > 0 and index == seam:
                clock -= 1
            recovered.append(inverse[clock % period][glyph])
            clock += 1
        assert recovered == source_body
    assert max(map(len, replay(packet, period, origins, seams))) == cap
    result = compare(packet, period, cap, menus, float("inf"))
    assert result["status"] == "feasible", number
    return {"case": number, "period": period, "cap": cap, "affected": affected,
            "attempt": attempt, "declared": {"origins": origins, "seams": seams},
            "packet_sha256": sha(json.dumps(packet).encode()), "result": result}


def eye_triples(omissions, packet, seams, deadline):
    known = {(row["period"], row["cap"], tuple(row["omitted"])): row["verdict"]
             for row in omissions["subsets"]}
    results = []
    higher = {}
    for cap in (32, 30):
        for period in (15, 16):
            for affected in combinations(range(len(packet)), 3):
                omitted = known.get((period, cap, affected))
                reused = higher.get((period, affected), {})
                menus = [positions if i in affected else () for i, positions in enumerate(seams)]
                if omitted is not None and omitted["status"] == "absent":
                    outcome = {"status": "absent", "basis": "A certified unchanged subset absent"}
                elif reused.get("status") == "absent":
                    outcome = {"status": "absent", "basis": "cap 32 absent"}
                elif reused.get("status") == "feasible" and max(
                        map(len, reused["witness"]["phase_sets"])) <= cap:
                    witness = reused["witness"]
                    assert replay(packet, period, witness["origins"], witness["seams"]) == witness["phase_sets"]
                    outcome = {"status": "feasible", "basis": "cap 32 witness", "witness": witness}
                else:
                    outcome = compare(packet, period, cap, menus, deadline)
                if cap == 32:
                    higher[(period, affected)] = outcome
                results.append({"period": period, "cap": cap, "affected": affected,
                                "seam_combinations": prod(len(seams[body]) for body in affected),
                                "outcome": outcome})
    return results


def main():
    start = utc(), time.perf_counter(), cpu()
    oracle = tiny()
    controls = [full_plant(number) for number in range(1, 9)]
    path = OUT / "omissions.json"
    omissions = json.loads(path.read_text())
    eye_started = cpu()
    packet, seams, eye_pins = load_eyes()
    assert omissions["input_sha256"] == eye_pins
    results = eye_triples(omissions, packet, seams, eye_started + 240)
    used = cpu() - eye_started
    assert used < 240.5
    scripts = [Path(__file__), Path(__file__).with_name("multi_search.cpp"), BINARY]
    receipt("multi.json", start, {"tiny": oracle, "controls": controls, "triples": results,
                                 "input_sha256": eye_pins, "eye_cpu_seconds": used,
                                 "omission_sha256": sha(path.read_bytes()),
                                 "pins": {str(path.relative_to(ROOT)): sha(path.read_bytes())
                                          for path in scripts}})


if __name__ == "__main__":
    main()
