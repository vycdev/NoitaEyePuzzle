"""Certify the union of all subsets of panels with one optional physical miss."""

import json
from itertools import product
from math import prod
from pathlib import Path
import random
import subprocess
import time

from multi import replay
from run import LENGTHS, OUT, ROOT, cpu, load_eyes, receipt, repeats, sha, utc

BINARY = ROOT / "generated/work_W112/optional_search"


def route(packet, period, cap, menus, reverse, allowance):
    rows = [[period, cap, len(packet), int(reverse), f"{allowance:.8f}"],
            *([len(body), len(menu), *body, *menu] for body, menu in zip(packet, menus))]
    payload = "\n".join(" ".join(map(str, row)) for row in rows)
    try:
        raw = subprocess.run([str(BINARY)], input=payload, text=True, capture_output=True, check=True,
                             timeout=max(8, 6 * allowance + 3)).stdout.splitlines()
    except subprocess.TimeoutExpired:
        return {"status": "unknown", "wall_watchdog": True}
    status, used, *statistics = raw[0].split()
    assert status in ("feasible", "absent", "unknown")
    keys = ("nodes", "placements", "domain_checks", "domain_failures", "memo_hits", "memo_states")
    result = {"status": status, "cpu_seconds": float(used), **dict(zip(keys, map(int, statistics)))}
    if status == "feasible":
        seams, origins = map(list, zip(*(map(int, row.split()) for row in raw[1:])))
        assert all(seam == 0 or seam in menu for seam, menu in zip(seams, menus))
        sets = replay(packet, period, origins, seams)
        assert max(map(len, sets)) <= cap
        result.update(seams=seams, origins=origins, phase_sets=sets,
                      slipped_panels=sum(seam > 0 for seam in seams))
    return result


def compare(packet, period, cap, menus, limit, deadline):
    trials = []
    for reverse in (False, True):
        allowance = min(limit, deadline - cpu() - 0.05)
        if allowance > 0.001:
            trials.append(route(packet, period, cap, menus, reverse, allowance))
    witnesses = [trial for trial in trials if trial["status"] == "feasible"]
    absences = sum(trial["status"] == "absent" for trial in trials)
    assert not witnesses or not absences
    result = {"status": "feasible" if witnesses else "absent" if absences == 2 else "unknown",
              "routes": trials}
    if witnesses:
        result["witness"] = min(witnesses, key=lambda row: max(map(len, row["phase_sets"])))
    return result


def small(packet, period, cap, menus):
    hits = 0
    states = 0
    for suffix in product(range(period), repeat=len(packet) - 1):
        origins = (0,) + suffix
        for seams in product(*((0,) + menu for menu in menus)):
            sets = [{glyph for body, seam, origin in zip(packet, seams, origins)
                     for t, glyph in enumerate(body)
                     if (t + origin - (0 < seam <= t)) % period == phase}
                    for phase in range(period)]
            hits += max(map(len, sets)) <= cap
            states += 1
    return hits, states


def qualify():
    cases = []
    for number in range(1, 49):
        rng = random.Random(f"W112|optional-tiny|{number}")
        period = 2 if number <= 24 else 3
        cap = rng.randint(1, 3)
        lengths = [rng.randint(3, 5) for _ in range(4)]
        menus = [tuple(range(1, length)) for length in lengths]
        if number % 2:
            packet = [tuple(rng.randrange(5) for _ in range(length)) for length in lengths]
        else:
            planted = [rng.choice((0,) + menu) for menu in menus]
            origins = (0, *(rng.randrange(period) for _ in lengths[1:]))
            charts = [rng.sample(range(5), cap) for _ in range(period)]
            packet = [tuple(charts[(t + origin - (0 < seam <= t)) % period][rng.randrange(cap)]
                            for t in range(length))
                      for length, origin, seam in zip(lengths, origins, planted)]
        feasible, total = small(packet, period, cap, menus)
        result = compare(packet, period, cap, menus, 2, float("inf"))
        assert all(row["status"] == ("feasible" if feasible else "absent") for row in result["routes"])
        cases.append({"case": number, "period": period, "cap": cap, "assignments": total,
                      "feasible_assignments": feasible})
    return cases


def clocked_plaintext(charts, phases, rng):
    """Draw complete shuffled decks, advancing one deck per phase."""
    decks = [[] for _ in charts]
    source, packet = [], []
    for schedule in phases:
        letters, coded = [], []
        for phase in schedule:
            if not decks[phase]:
                decks[phase] = rng.sample(range(len(charts[phase])), len(charts[phase]))
            deck = decks[phase]
            for slot in range(len(deck) - 1, -1, -1):
                if not coded or charts[phase][deck[slot]] != coded[-1]:
                    letter = deck.pop(slot)
                    letters.append(letter)
                    coded.append(charts[phase][letter])
                    break
            else:
                return None
        source.append(letters)
        packet.append(coded)
    return source, packet


def full_control(number):
    rng = random.Random(f"W112|optional-plant|{number}")
    period = 15 if number <= 4 else 16
    cap = 30 if number % 2 else 32
    count = (0, 1, 3, 9)[(number - 1) % 4]
    affected = set(rng.sample(range(len(LENGTHS)), count))
    menus = [tuple(range(25, length, 26)) for length in LENGTHS]
    seams = [rng.choice(menu) if index in affected else 0 for index, menu in enumerate(menus)]
    origins = (0, *(rng.randrange(period) for _ in LENGTHS[1:]))
    phases = [[(t + origin - (0 < seam <= t)) % period for t in range(length)]
              for length, origin, seam in zip(LENGTHS, origins, seams)]
    for attempt in range(1, 129):
        charts = [rng.sample(range(83), cap) for _ in range(period)]
        result = clocked_plaintext(charts, phases, rng)
        if result is not None:
            source, packet = result
            break
    else:
        raise RuntimeError(f"No-double generation cap in case {number}")
    assert not any(map(repeats, packet))
    inverse = [{glyph: source for source, glyph in enumerate(chart)} for chart in charts]
    for body, letters, seam, origin in zip(packet, source, seams, origins):
        position = origin
        restored = []
        for t, glyph in enumerate(body):
            position -= 0 < seam == t
            restored.append(inverse[position % period][glyph])
            position += 1
        assert letters == restored
    assert max(map(len, replay(packet, period, origins, seams))) == cap
    result = compare(packet, period, cap, menus, 4, float("inf"))
    assert result["status"] == "feasible", number
    return {"case": number, "period": period, "cap": cap, "count": count, "attempt": attempt,
            "declared": {"origins": origins, "seams": seams}, "result": result,
            "packet_sha256": sha(json.dumps(packet).encode())}


def main():
    start = utc(), time.perf_counter(), cpu()
    tiny = qualify()
    plants = [full_control(number) for number in range(1, 9)]
    previous_eye = 0.0
    input_pins = None
    for name in ("eyes", "omissions", "frontier", "multi", "boundary"):
        previous = json.loads((OUT / f"{name}.json").read_text())
        previous_eye += previous.get("eye_cpu_seconds", previous["combined_cpu_seconds"])
        if input_pins is None:
            input_pins = previous["input_sha256"]
        else:
            assert input_pins == previous["input_sha256"]
    eye = cpu()
    deadline = eye + min(280, 899 - previous_eye)
    packet, seams, replayed_pins = load_eyes()
    assert input_pins == replayed_pins
    result = []
    for period in (15, 16):
        high = compare(packet, period, 32, seams, 50, deadline)
        result.append({"period": period, "cap": 32, "outcome": high})
        if high["status"] == "absent":
            low = {"status": "absent", "basis": "cap 32 absence"}
        elif high["status"] == "feasible" and max(map(len, high["witness"]["phase_sets"])) <= 30:
            low = {"status": "feasible", "basis": "cap 32 witness", "witness": high["witness"]}
        else:
            low = compare(packet, period, 30, seams, 18, deadline)
        result.append({"period": period, "cap": 30, "outcome": low})
        print(period, high["status"], low["status"], flush=True)
    used = cpu() - eye
    assert previous_eye + used < 900 and used < 280.5
    sources = [Path(__file__), Path(__file__).with_name("optional_search.cpp"), BINARY]
    receipt("optional.json", start, {"tiny": tiny, "plants": plants, "eye": result,
                                    "input_sha256": input_pins, "eye_cpu_seconds": used,
                                    "earlier_eye_cpu_seconds": previous_eye,
                                    "menu_per_period": prod(len(menu) + 1 for menu in seams),
                                    "pins": {str(path.relative_to(ROOT)): sha(path.read_bytes())
                                             for path in sources}})


if __name__ == "__main__":
    main()
