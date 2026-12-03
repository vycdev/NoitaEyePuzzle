"""Bound every shared chart independently of all row rotations."""

import json
import os
import random
import signal
import subprocess
from itertools import combinations
from math import comb
from time import perf_counter

import gap_certificate
import trial

SIZES = tuple(range(3, 8))
SEED = 2026120319808
RECEIPT = trial.ROOT / "results/work/W198/orbit_counts.json"
BINARY = trial.ROOT / "generated/work_W198/orbit_counts"
CODE = trial.ROOT / "scripts/work/W198/orbit_counts.cpp"


def native(packets, representation):
    procedure = [str(len(packets))]
    for modulus, panels in packets:
        procedure.append(f"{modulus} {len(panels)}")
        for rows in panels:
            procedure.append(str(len(rows)))
            procedure.extend(" ".join(map(str, (len(row), *row))) for row in rows)
    data = ("\n".join(procedure) + "\n").encode("ascii")
    result = subprocess.run([str(BINARY), representation], input=data, stdout=subprocess.PIPE, check=True, timeout=300)
    values = [list(map(int, row.split())) for row in result.stdout.splitlines()]
    assert len(values) == len(packets) * len(SIZES)
    return [dict(zip(SIZES, values[i:i + len(SIZES)])) for i in range(0, len(values), len(SIZES))]


def direct_orbit(shape, modulus):
    return min(tuple(sorted((point + phase) % modulus for point in shape)) for phase in range(modulus))


def tiny(rng):
    packets = []
    reference = []
    checked = 0
    for case in range(64):
        modulus = (5, 7, 11)[case % 3]
        packet = tuple(tuple(tuple(sorted(rng.sample(range(modulus), rng.randrange(2, modulus))))
                             for _ in range(1 + rng.randrange(4))) for _ in range(3))
        packets.append((modulus, packet))
        exact = {}
        for k in SIZES:
            banks = []
            for rows in packet:
                bank = set()
                for row in rows:
                    for shape in combinations(row, k):
                        bank.add(direct_orbit(shape, modulus))
                        checked += 1
                banks.append(bank)
            exact[k] = [len(bank) for bank in banks] + [len(a | b) for a, b in combinations(banks, 2)] + [len(set.union(*banks))]
        reference.append(exact)
    assert native(packets, "gap") == reference == native(packets, "anchor")
    return checked


def controls(rng):
    original, rotated = [], []
    for _ in range(16):
        base = rng.sample(range(83), 30)
        panels, shifted = [], []
        for i in range(9):
            rows, offset = [], []
            for width in (24, 25, 25, 9 + i, 7 + i % 3):
                members = set(rng.choices(base, k=width))
                shift = rng.randrange(83)
                rows.append(sorted(members))
                offset.append(sorted((label + shift) % 83 for label in members))
            panels.append(rows)
            shifted.append(offset)
        original.append((83, panels))
        rotated.append((83, shifted))
    first = native(original, "gap")
    assert first == native(rotated, "gap") == native(rotated, "anchor")
    assert all(max(counts) <= comb(30, k) for packet in first for k, counts in packet.items())
    return {"full_width": 16, "tiny_subsets": tiny(rng)}


def extract(packet, placement):
    return [tuple(tuple(sorted(set(gap_certificate.values(row, placement)))) for row in trial.body_rows(packet[panel]))
            for panel in trial.PANELS]


def minimum(count, k):
    return next(m for m in range(84) if comb(m, k) >= count)


def pack_result(rows):
    names = list(trial.PANELS) + [f"{a}/{b}" for a, b in combinations(trial.PANELS, 2)] + ["packet"]
    assert all(len(line) == len(names) for line in rows.values())
    result = {}
    for i, label in enumerate(names):
        counts = {k: values[i] for k, values in rows.items()}
        minima = {k: minimum(count, k) for k, count in counts.items()}
        result[label] = {"counts": counts, "minima": minima, "lower_bound": max(minima.values())}
    return result


def main():
    signal.alarm(600)
    started = perf_counter()
    subprocess.run(["clang++", "-std=c++17", "-O3", str(CODE), "-o", str(BINARY)],
                   check=True, env=dict(os.environ, TMPDIR=str(BINARY.parent) + "/"), timeout=60)
    pass_counts = controls(random.Random(SEED))
    panels = trial.load_csv(trial.CSV.read_bytes())
    independent, _ = trial.replay.physical_input()
    assert panels == independent
    main_packets = [(83, extract(panels, marker)) for marker in (0, 1)]
    replay_packets = [(83, extract(independent, marker)) for marker in (0, 1)]
    table = native(main_packets, "gap")
    assert table == native(replay_packets, "anchor")
    results = {mode: pack_result(counts) for mode, counts in zip(("row", "late"), table)}
    receipt = {"seed": SEED, "controls": pass_counts, "results": results, "seconds": perf_counter() - started}
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"controls": pass_counts, "packet": {mode: x["packet"] for mode, x in results.items()},
                      "seconds": receipt["seconds"]}))


if __name__ == "__main__":
    main()
