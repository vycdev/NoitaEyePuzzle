"""W136 qualification, Eye census, and matched control runs."""

import argparse
import hashlib
import json
from pathlib import Path
import random
import subprocess
import time

from controls import (
    ALPHABET, LENGTHS, PERIOD, construct_synthetic, matched_null, no_doubles, plant, qualification,
)
from literal import Literal, describe, physical_bodies, supports
from roles import Packed, load_eyes
from search import Capped, grade_common, independent, pair_menu, primary

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W136"
NOTE = ROOT / "notes/work/WORK_W136.md"
STAGES = ("qualification", "plants", "eyes", "replay", "nulls")
CPU_LIMIT = 1800


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def pins():
    protocol = NOTE.read_text().split("## Test as fixed before running")[1].split("## What was run")[0]
    return {
        "protocol_sha256": digest(protocol.strip().encode()),
        "script_sha256": {
            path: digest((ROOT / path).read_bytes())
            for path in (
                "scripts/work/W136/run.py", "scripts/work/W136/roles.py", "scripts/work/W136/literal.py",
                "scripts/work/W136/controls.py", "scripts/work/W136/search.py",
                "scripts/work/W093/packed.py", "scripts/work/W093/screen.py",
                "scripts/work/W062/variable_clock.py", "scripts/work/W086/replay.py",
                "scripts/corpus.py",
            )
        },
    }


def read(name):
    return json.loads((OUT / f"{name}.json").read_text())


def earlier_cpu():
    return sum(read(stage)["cpu_seconds"] for stage in STAGES if (OUT / f"{stage}.json").exists())


def check_packet(packet):
    assert tuple(map(len, packet)) == LENGTHS
    assert all(map(no_doubles, packet))
    assert set().union(*packet) <= set(range(PERIOD))


def compare_witness(packet, engine, origins):
    description = describe(packet, PERIOD, origins, ALPHABET)
    observed = supports(packet, PERIOD, origins)
    word = 0
    for channel, origin in zip(engine.tables, origins):
        word |= channel[origin]
    assert engine.unpack(word) == tuple(sum(1 << x for x in channel) for channel in observed)
    assert engine.check(word) == description["status"]
    if description["status"] == "passes":
        assert PERIOD >= 3 * ALPHABET and max(description["support_sizes"]) <= ALPHABET - 3
        assert all(map(no_doubles, packet))
        description["completion"] = "unused reserved roles and fresh-label extension"
    return description


def run_packet(packet, allowance, aggregate_deadline, use_literal=False):
    check_packet(packet)
    start = time.process_time()
    deadline = min(start + allowance, aggregate_deadline)
    engine = (Literal if use_literal else Packed)(packet, PERIOD, ALPHABET)
    common = grade_common(engine)
    try:
        pairs = pair_menu(engine, deadline)
    except Capped:
        return {
            "common": common, "pairs": None, "tree": {"status": "capped", "survivors": []},
            "cpu_seconds": time.process_time() - start,
        }
    search = independent if use_literal else primary
    tree = search(engine, pairs, deadline)
    return {"common": common, "pairs": pairs, "tree": tree, "cpu_seconds": time.process_time() - start}


def run_plants(deadline):
    rows = []
    for number in range(1, 9):
        for kind in ("linked", "disjoint"):
            packet, origins, checked = plant(kind, number)
            engine = Packed(packet, PERIOD, ALPHABET)
            truth = compare_witness(packet, engine, origins)
            assert truth["status"] == ("passes" if kind == "linked" else "two_two")
            for phase in (0, 17, 39, 61):
                incoming, outgoing = truth["intersections"][phase - 1], truth["intersections"][phase]
                assert len(incoming) == len(outgoing) == 2
                assert len(set(incoming).intersection(outgoing)) == (kind == "linked")
            result = run_packet(packet, 30, deadline)
            rng = random.Random(f"W136|completion|{kind}|{number}")
            trials = result["tree"]["survivors"].copy()
            if kind == "linked":
                trials.insert(0, origins)
            completion_checks = 0
            for placement in trials:
                completion_checks += construct_synthetic(packet, PERIOD, placement, ALPHABET, PERIOD, rng)
            result.update(
                kind=kind, number=number, generating=truth, pair_encodings_checked=checked,
                completion_pairs_checked=completion_checks,
                packet_sha256=digest(b"".join(map(bytes, packet))),
            )
            rows.append(result)
            print(kind, number, result["tree"]["status"], len(result["tree"]["survivors"]),
                  round(result["cpu_seconds"], 3), flush=True)
    return {"rows": rows}


def run_eyes(deadline):
    packet, inputs = load_eyes()
    assert tuple(map(len, packet)) == LENGTHS
    result = run_packet(packet, 420, deadline)
    engine = Packed(packet, PERIOD, ALPHABET)
    common = compare_witness(packet, engine, (0,) * len(packet))
    assert common["status"] == result["common"]
    surviving = [compare_witness(packet, engine, origins) for origins in result["tree"]["survivors"]]
    assert all(row["status"] == "passes" for row in surviving)
    return dict(result, inputs_sha256=inputs, common_detail=common, survivors_detail=surviving)


def run_replay(deadline):
    previous = read("eyes")
    packet = physical_bodies()
    assert packet == load_eyes()[0]
    result = run_packet(packet, 460, deadline, use_literal=True)
    assert result["common"] == previous["common"]
    assert result["pairs"] == previous["pairs"]
    a = result["tree"]
    b = previous["tree"]
    count = min(len(a["survivors"]), len(b["survivors"]))
    assert a["survivors"][:count] == b["survivors"][:count]
    if "capped" not in (a["status"], b["status"]):
        assert a["status"] == b["status"] and a["survivors"] == b["survivors"]
    engine = Packed(packet, PERIOD, ALPHABET)
    for origins in a["survivors"]:
        assert compare_witness(packet, engine, origins)["status"] == "passes"
    return dict(result, physical_cells=sum(map(len, packet)), prefix_matches=count)


def run_nulls(deadline):
    packet, inputs = load_eyes()
    rows = []
    for number in range(1, 9):
        null, attempts = matched_null(packet, number)
        if null is None:
            rows.append({"number": number, "attempts": attempts, "generation_capped": True})
            continue
        result = run_packet(null, 30, deadline)
        result.update(number=number, attempts=attempts, packet_sha256=digest(b"".join(map(bytes, null))))
        engine = Packed(null, PERIOD, ALPHABET)
        for origins in result["tree"]["survivors"]:
            assert compare_witness(null, engine, origins)["status"] == "passes"
        rows.append(result)
        print("null", number, result["tree"]["status"], len(result["tree"]["survivors"]),
              round(result["cpu_seconds"], 3), flush=True)
    return {"rows": rows, "inputs_sha256": inputs}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=STAGES)
    stage = parser.parse_args().stage
    start_utc = utc()
    wall = time.perf_counter()
    start = time.process_time()
    previous_cpu = earlier_cpu()
    deadline = start + CPU_LIMIT - previous_cpu
    path = OUT / f"{stage}.json"
    assert not path.exists(), path
    frozen = pins()
    if stage != "qualification":
        assert read("qualification")["pins"] == frozen
    if stage == "eyes":
        assert len(read("plants")["rows"]) == 16
    stage_fns = {
        "qualification": lambda _: qualification(), "plants": run_plants, "eyes": run_eyes,
        "replay": run_replay, "nulls": run_nulls,
    }
    data = stage_fns[stage](deadline)
    elapsed = time.process_time() - start
    data.update(
        pins=frozen, start_utc=start_utc, end_utc=utc(), wall_seconds=time.perf_counter() - wall,
        cpu_seconds=elapsed, previous_cpu_seconds=previous_cpu,
    )
    assert previous_cpu + elapsed < CPU_LIMIT
    raw = json.dumps(data, separators=(",", ":"), sort_keys=True) + "\n"
    assert len(raw.encode()) < 2**20
    path.write_text(raw)
    print(stage, data["start_utc"], data["end_utc"], round(elapsed, 3), flush=True)


if __name__ == "__main__":
    main()
