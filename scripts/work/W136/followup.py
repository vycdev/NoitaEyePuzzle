"""Witness search for lexical caps, with the original decisions kept intact."""

import json
from pathlib import Path
import random
import time

from controls import ALPHABET, PERIOD, construct_synthetic, matched_null, plant
from literal import physical_bodies
from roles import Packed, load_eyes
from run import CPU_LIMIT, NOTE, OUT, compare_witness, digest, earlier_cpu, pins, read, utc
from search import Capped, pair_menu


def rank(engine, word, origins, route):
    joins = word & engine.lanes.rotate(word, engine.period - 1)
    counts = engine.lanes.multiply_counts(joins)
    double = bin((counts + engine.two_or_more) & engine.lanes.high_count_bits).count("1")
    shared = bin(joins).count("1")
    occupied = bin(word).count("1")
    if route == 1:
        return 6 * double + shared, occupied, origins
    return occupied, double, shared, origins


def beam_search(packet, pairs, engine, route, deadline):
    offsets = {tuple(row["bodies"]): set(row["passed"]) for row in pairs}
    period = engine.period
    width = 24 if route == 1 else 48
    order = list(range(1, len(packet)))
    if route == 1:
        order.sort(key=lambda i: (-len(packet[i]), i))
    empty = (0, *([-1] * (len(packet) - 1)))
    beam = [(empty, engine.tables[0][0])]
    steps = []
    if engine.check(beam[0][1]) != "passes":
        return "no witness", steps, None

    def compatible(origins, body, origin):
        for i, earlier in enumerate(origins):
            if earlier == -1:
                continue
            if i < body:
                if (origin - earlier) % period not in offsets[i, body]:
                    return False
            elif (earlier - origin) % period not in offsets[body, i]:
                return False
        return True

    for depth, body in enumerate(order, 1):
        ready = {}
        attempted = 0
        for old, word in beam:
            for origin in range(period):
                if time.process_time() >= deadline:
                    steps.append({"body": body, "attempted": attempted, "legal_unions": len(ready)})
                    return "capped", steps, None
                attempted += 1
                if not compatible(old, body, origin):
                    continue
                grown = word | engine.tables[body][origin]
                if engine.check(grown) != "passes":
                    continue
                placed = (*old[:body], origin, *old[body + 1:])
                if depth == len(order):
                    steps.append({"body": body, "attempted": attempted, "legal_unions": 1})
                    return "witness", steps, placed
                if grown not in ready or placed < ready[grown]:
                    ready[grown] = placed
        steps.append({"body": body, "attempted": attempted, "legal_unions": len(ready)})
        if not ready:
            return "no witness", steps, None
        survivors = sorted(ready.items(), key=lambda item: rank(engine, *item, route))[:width]
        beam = [(origins, word) for word, origins in survivors]
    return "no witness", steps, None


def needs_witness(row):
    tree = row.get("tree", {})
    return tree.get("status") == "capped" and not tree["survivors"]


def run_one(packet, original, case, number, limit):
    if "packet_sha256" in original:
        assert original["packet_sha256"] == digest(b"".join(map(bytes, packet)))
    details = []
    witness = None
    for route in (1, 2):
        start = time.process_time()
        deadline = min(start + 4, limit)
        if start >= deadline:
            details.append({"route": route, "status": "aggregate cap"})
            break
        engine = Packed(packet, PERIOD, ALPHABET)
        try:
            pairs = pair_menu(engine, deadline)
            assert pairs == original["pairs"]
            status, steps, origins = beam_search(packet, pairs, engine, route, deadline)
        except Capped:
            status, steps, origins = "capped", [], None
        details.append({"route": route, "status": status, "steps": steps,
                        "cpu_seconds": time.process_time() - start})
        if origins is not None:
            replay = physical_bodies() if case == "eyes" else packet
            assert replay == packet
            witness = compare_witness(replay, engine, origins)
            assert witness["status"] == "passes"
            if case in ("linked", "disjoint"):
                rng = random.Random(f"W136|beam-completion|{case}|{number}")
                witness["pair_encodings_checked"] = construct_synthetic(
                    packet, PERIOD, origins, ALPHABET, PERIOD, rng
                )
            break
    return {"case": case, "number": number, "routes": details, "witness": witness}


def main():
    begin = time.process_time()
    start_utc = utc()
    wall = time.perf_counter()
    previous_cpu = earlier_cpu()
    deadline = begin + CPU_LIMIT - previous_cpu - 1
    assert previous_cpu + 1 < CPU_LIMIT
    eye = read("eyes")
    assert eye["pins"] == pins()
    packet, inputs = load_eyes()
    assert inputs == eye["inputs_sha256"]
    cases = []
    if needs_witness(eye):
        cases.append(("eyes", 1, packet, eye))
    plants = read("plants")["rows"]
    for kind in ("linked", "disjoint"):
        for row in plants:
            if row["kind"] == kind and needs_witness(row):
                number = row["number"]
                cases.append((kind, number, plant(kind, number)[0], row))
    for row in read("nulls")["rows"]:
        if needs_witness(row):
            null, attempts = matched_null(packet, row["number"])
            assert attempts == row["attempts"]
            cases.append(("null", row["number"], null, row))
    rows = []
    for kind, number, text, original in cases:
        row = run_one(text, original, kind, number, deadline)
        rows.append(row)
        print(kind, number, [item["status"] for item in row["routes"]], flush=True)
    protocol = NOTE.read_text().split("### Follow-up A")[1].split("\n##", 1)[0].strip()
    cpu = time.process_time() - begin
    data = {
        "rows": rows, "inputs_sha256": inputs, "previous_cpu_seconds": previous_cpu,
        "cpu_seconds": cpu, "wall_seconds": time.perf_counter() - wall,
        "start_utc": start_utc, "end_utc": utc(),
        "protocol_sha256": digest(protocol.encode()),
        "script_sha256": digest(Path(__file__).read_bytes()),
    }
    assert previous_cpu + cpu < CPU_LIMIT
    raw = json.dumps(data, separators=(",", ":"), sort_keys=True) + "\n"
    assert len(raw.encode()) < 2**20
    path = OUT / "beam.json"
    assert not path.exists()
    path.write_text(raw)
    print("beam", data["start_utc"], data["end_utc"], round(cpu, 3), flush=True)


if __name__ == "__main__":
    main()
