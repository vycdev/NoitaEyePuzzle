"""W112 input checks, exact search receipts, and synthetic calibration."""

import argparse
import hashlib
from itertools import groupby, product
import json
from pathlib import Path
import random
import resource
import subprocess
import sys
import time

from packed_search import search as packed_search

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W086"))
from replay import physical_panels
from terminal import NAMES, load_csv
from corpus import load, triangles

HERE = Path(__file__).resolve().parent
NOTE = ROOT / "notes/work/WORK_W112.md"
OUT = ROOT / "results/work/W112"
BINARY = ROOT / "generated/work_W112/reverse_search"
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
ROUTES = ("packed", "reverse")
STATS = ("nodes", "placements", "leaves", "memo_hits", "memo_states", "final_trials")


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + children.ru_utime + children.ru_stime


def sha(content):
    return hashlib.sha256(content).hexdigest()


def pins():
    protocol = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("\n## What was run\n", 1)[0].strip()
    files = (
        HERE / "run.py",
        HERE / "packed_search.py",
        HERE / "reverse_search.cpp",
        ROOT / "scripts/work/W093/packed.py",
        ROOT / "scripts/work/W086/replay.py",
        ROOT / "scripts/work/W086/terminal.py",
        ROOT / "scripts/work/W086/geometry.py",
        ROOT / "scripts/corpus.py",
    )
    return {
        "protocol_sha256": sha(protocol.encode()),
        "source_sha256": {str(path.relative_to(ROOT)): sha(path.read_bytes()) for path in files},
        "native_sha256": sha(BINARY.read_bytes()),
    }


def receipt(filename, start, data):
    utc_start, wall_start, cpu_start = start
    data.update(start_utc=utc_start, end_utc=utc(), wall_seconds=time.perf_counter() - wall_start,
                combined_cpu_seconds=cpu() - cpu_start)
    path = OUT / filename
    blob = json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n"
    assert len(blob.encode()) < 2**20
    path.write_text(blob)
    print(path.relative_to(ROOT), data["start_utc"], data["end_utc"],
          round(data["wall_seconds"], 3), round(data["combined_cpu_seconds"], 3), flush=True)


def load_eyes():
    built = load()
    csv = load_csv()
    independent = physical_panels()
    packet, seams = [], []
    assert tuple(built) == tuple(csv) == tuple(independent) == NAMES
    for name in NAMES:
        message = built[name]
        rows = message["rows"]
        walked = triangles(rows)
        assert walked == message["trigrams"]
        assert message["glyphs"] == [
            {"row": row, "col": col, "x2": 2 * col + row % 2, "orientation": value}
            for row, values in enumerate(rows) for col, value in enumerate(values)
        ]
        from_walk = [entry["index"] - 1 for entry in walked
                     if entry["row_pair"] and walked[entry["index"] - 1]["row_pair"] != entry["row_pair"]]
        from_independent = [index - 1 for index, cell in enumerate(independent[name])
                            if index and independent[name][index - 1][0] != cell[0]]
        pairs = [next(group).index - 1 for _, group in groupby(csv[name], lambda cell: cell.pair)]
        assert pairs == [-1] + from_walk == [-1] + from_independent
        values = [cell[3] for cell in independent[name]]
        assert values == [cell.value for cell in csv[name]] == [entry["value"] for entry in walked]
        assert values == message["values"] and values[1] == 66
        packet.append(tuple(values[1:]))
        seams.append(tuple(from_walk))
    assert tuple(map(len, packet)) == LENGTHS
    assert set().union(*packet) == set(range(83))
    assert all(not repeats(body) for body in packet)
    assert sum(map(len, seams)) == 34
    assert all(0 < seam < len(body) for body, positions in zip(packet, seams) for seam in positions)
    return tuple(packet), tuple(seams), {
        f"data/derived/{filename}": sha((ROOT / "data/derived" / filename).read_bytes())
        for filename in ("messages.json", "trigrams.csv")
    }


def repeats(body):
    return any(left == right for left, right in zip(body, body[1:]))


def literal(packet, period, origins, affected, option):
    """Replay the clock one advance per physical cell, with one optional seam event."""
    assert len(origins) == len(packet) and origins[0] == 0
    assert all(0 <= origin < period for origin in origins)
    seam, change = option
    support = [set() for _ in range(period)]
    for body_index, body in enumerate(packet):
        if body_index == affected and seam < 0:
            continue
        phase = origins[body_index]
        for t, glyph in enumerate(body):
            if body_index == affected and t == seam:
                phase = (phase + change) % period
            support[phase].add(glyph)
            phase = (phase + 1) % period
    return [sorted(phase) for phase in support]


def brute_maxima(packet, period, affected, seam):
    """Small oracle, directly partitioning time indices for each candidate origin."""
    return min(
        max(len({glyph for i, body in enumerate(packet) for t, glyph in enumerate(body)
                 if (t + origins[i] - (i == affected and t >= seam)) % period == phase})
            for phase in range(period))
        for suffix in product(range(period), repeat=len(packet) - 1)
        for origins in ((0,) + suffix,)
    )


def run_route(route, packet, period, cap, affected, options, seconds):
    if route == "packed":
        started = time.process_time()
        result = packed_search(packet, period, cap, affected, options, started, started + seconds)
    else:
        header = [period, cap, affected, f"{seconds:.8f}", len(packet), len(options)]
        tokens = [header, *([len(body), *body] for body in packet), *options]
        payload = "\n".join(" ".join(map(str, row)) for row in tokens)
        raw = subprocess.run([str(BINARY)], input=payload, text=True, capture_output=True, check=True,
                             timeout=max(5.0, 6 * seconds + 3)).stdout.splitlines()
        cpu_seconds, *stats = raw[0].split()
        result = {
            "cpu_seconds": float(cpu_seconds),
            "stats": dict(zip(STATS, map(int, stats))),
            "options": [],
        }
        for line in raw[1:]:
            status, *origins = line.split()
            trial = {"status": status}
            if origins:
                trial["origins"] = list(map(int, origins))
            result["options"].append(trial)
    assert len(options) == len(result["options"])
    for option, row in zip(options, result["options"]):
        assert row["status"] in ("feasible", "absent", "unknown")
        if row["status"] == "feasible":
            supports = literal(packet, period, row["origins"], affected, option)
            row["counts"] = list(map(len, supports))
            assert max(row["counts"]) <= cap
    return result


def combine(results, count):
    cells = []
    for index in range(count):
        trials = [result["options"][index] for result in results.values()]
        witnesses = [trial for trial in trials if trial["status"] == "feasible"]
        absences = sum(trial["status"] == "absent" for trial in trials)
        assert not witnesses or not absences
        cells.append(witnesses[0] if witnesses else
                     {"status": "absent" if absences == len(ROUTES) else "unknown"})
    return cells


def tiny_controls():
    table = []
    for number in range(1, 97):
        rng = random.Random(f"W112|tiny|{number}")
        period = (number - 1) // 32 + 2
        cap = rng.randint(1, 3)
        lengths = [rng.randint(4, 8) for _ in range(rng.randint(3, 4))]
        if number % 2:
            packet = [tuple(rng.randrange(5) for _ in range(length)) for length in lengths]
        else:
            affected = rng.randrange(len(lengths))
            seam = rng.randrange(1, lengths[affected])
            charts = [rng.sample(range(5), cap) for _ in range(period)]
            origins = (0, *(rng.randrange(period) for _ in lengths[1:]))
            packet = [
                tuple(charts[(t + origins[i] - (i == affected and t >= seam)) % period][rng.randrange(cap)]
                      for t in range(length))
                for i, length in enumerate(lengths)
            ]
        expected, found = 0, 0
        for affected, body in enumerate(packet):
            options = [(seam, -1) for seam in range(1, len(body))]
            oracle = [brute_maxima(packet, period, affected, seam) <= cap for seam, _ in options]
            expected += sum(oracle)
            found += len(options)
            for route in ROUTES:
                trial = run_route(route, packet, period, cap, affected, options, 5)
                assert [row["status"] for row in trial["options"]] == [
                    "feasible" if feasible else "absent" for feasible in oracle
                ]
        table.append({"case": number, "period": period, "cap": cap, "cells": found, "feasible": expected})
    return table


def seam_fixture():
    packet = ((0, 2, 1, 3, 0, 2), (2, 0, 3, 1, 2, 0), (0, 2, 1, 0, 3, 1))
    origins = (0, 1, 0)
    maxima = [[max(map(len, literal(packet, 2, origins, affected, (seam, -1))))
               for seam in range(1, len(body))] for affected, body in enumerate(packet)]
    legal = [(body, seam) for body, row in enumerate(maxima) for seam, size in enumerate(row, 1)
             if size <= 2]
    assert legal == [(2, 3)]
    pruned = [(body, seam) for body, seam in legal if (body, seam) != (2, 3)]
    assert not pruned
    return {"packet": packet, "origins": origins, "maxima": maxima, "legal": legal,
            "off_seam_menu_legal": pruned}


def full_case(arm, number, count):
    rng = random.Random(f"W112|{arm}|{number}")
    period = 15 if number <= count // 2 else 16
    cap = 30 if number % 2 else 32
    seams = [tuple(range(25, length, 26)) for length in LENGTHS]
    origins = (0, *(rng.randrange(period) for _ in LENGTHS[1:]))
    affected = 0 if arm == "plant" and number == 1 else rng.randrange(len(LENGTHS))
    seam = rng.choice(seams[affected])
    option = {"plant": (seam, -1), "no-slip": (0, 0), "off-seam": (seam + 1, -1)}[arm]
    phases = [
        [(t + origins[index] + (option[1] if index == affected and t >= option[0] else 0)) % period
         for t in range(length)]
        for index, length in enumerate(LENGTHS)
    ]
    for attempt in range(1, 129):
        charts = [rng.sample(range(83), cap) for _ in range(period)]
        decks = [[] for _ in range(period)]
        plaintext, packet = [], []
        exhausted = False
        for body_phases in phases:
            source, coded = [], []
            for phase in body_phases:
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
                source.append(symbol)
                coded.append(charts[phase][symbol])
            if exhausted:
                break
            plaintext.append(source)
            packet.append(tuple(coded))
        if not exhausted:
            break
    else:
        raise RuntimeError(f"Generation cap: {arm} {number}")
    assert not any(map(repeats, packet))
    inverse = [{glyph: source for source, glyph in enumerate(chart)} for chart in charts]
    for index, body in enumerate(packet):
        step = origins[index]
        replayed = []
        for pos, glyph in enumerate(body):
            if index == affected and pos == option[0]:
                step += option[1]
            replayed.append(inverse[step % period][glyph])
            step += 1
        assert replayed == plaintext[index]
    assert max(map(len, literal(packet, period, origins, affected, option))) == cap
    return packet, seams, {"case": number, "arm": arm, "period": period, "cap": cap, "affected": affected,
                           "generating_option": option, "origins": origins, "attempt": attempt,
                           "packet_sha256": sha(json.dumps(packet).encode())}


def calibrate(start):
    hand = seam_fixture()
    tiny = tiny_controls()
    print("tiny", len(tiny), sum(row["cells"] for row in tiny), flush=True)
    cases = []
    for arm, count in (("plant", 8), ("no-slip", 4), ("off-seam", 4)):
        for number in range(1, count + 1):
            packet, seams, entry = full_case(arm, number, count)
            period, cap, target = entry["period"], entry["cap"], entry["affected"]
            options_by_body = [[(seam, -1) for seam in group] for group in seams]
            route_trials = {}
            for route in ROUTES:
                order = (target, *(body for body in range(len(packet)) if body != target))
                deadline = cpu() + 6
                for body in order:
                    options = options_by_body[body]
                    remaining = min(1.5, deadline - cpu())
                    bucket = route_trials.setdefault(body, {})
                    if remaining > 0.001:
                        bucket[route] = run_route(route, packet, period, cap, body, options, remaining)
            entry["bodies"] = [
                {"body": body, "seams": list(seams[body]),
                 "cells": combine(route_trials.get(body, {}), len(options)),
                 "routes": route_trials.get(body, {})}
                for body, options in enumerate(options_by_body)
            ]
            if arm == "plant":
                index = seams[target].index(entry["generating_option"][0])
                assert entry["bodies"][target]["cells"][index]["status"] == "feasible", entry
            cases.append(entry)
            print(arm, number, period, cap, "done", flush=True)
    receipt("controls.json", start, {"pins": pins(), "qualified": True, "tiny": tiny, "fixture": hand,
                                    "full_size": cases})


def primary(start):
    controls = json.loads((OUT / "controls.json").read_text())
    assert controls["qualified"] and controls["pins"] == pins()
    packet, seams, sources = load_eyes()
    cells = []
    for period in (15, 16):
        for affected, positions in enumerate(seams):
            options = [(seam, -1) for seam in positions]
            high_routes = {route: run_route(route, packet, period, 32, affected, options, 12)
                           for route in ROUTES}
            high = combine(high_routes, len(options))
            low = [dict(row) if row["status"] == "absent" or
                   (row["status"] == "feasible" and max(row["counts"]) <= 30)
                   else {"status": "unknown"} for row in high]
            unresolved = [index for index, row in enumerate(low) if row["status"] == "unknown"]
            low_routes = {}
            if unresolved:
                remaining = [options[index] for index in unresolved]
                low_routes = {route: run_route(route, packet, period, 30, affected, remaining, 5)
                              for route in ROUTES}
                for index, row in zip(unresolved, combine(low_routes, len(remaining))):
                    low[index] = row
                    if row["status"] == "feasible" and high[index]["status"] == "unknown":
                        high[index] = row
            for cap, rows in ((32, high), (30, low)):
                for option, row in zip(options, rows):
                    if row["status"] == "feasible":
                        row["phase_sets"] = literal(packet, period, row["origins"], affected, option)
                        assert list(map(len, row["phase_sets"])) == row["counts"]
                        assert max(row["counts"]) <= cap
            cells.append({"period": period, "body": affected, "seams": positions, "at_32": high,
                          "at_30": low, "routes_32": high_routes, "routes_30": low_routes,
                          "routes_30_option_indices": unresolved})
            print(period, NAMES[affected], [row["status"] for row in high],
                  [row["status"] for row in low], flush=True)
    assert cpu() - start[2] < 900
    receipt("eyes.json", start, {"pins": pins(), "input_sha256": sources, "body_names": NAMES,
                                "body_lengths": LENGTHS, "cells": cells})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes"))
    stage = parser.parse_args().stage
    start = utc(), time.perf_counter(), cpu()
    (calibrate if stage == "controls" else primary)(start)


if __name__ == "__main__":
    main()
