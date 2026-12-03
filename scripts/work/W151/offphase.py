"""Sentinel coverage and clock discrimination two cells off the alias."""

import argparse
from collections import Counter, defaultdict
from dataclasses import replace
from hashlib import sha256
from itertools import combinations, product, zip_longest
import json
from pathlib import Path
import random
from time import perf_counter

from primary import BULK, CLOCK_ARM, KEYS, NOTE, OUT, context, digest, rows, utc, write, write_row
from experiment import ARMS, CAP, choose_donors, overlay, uniform_carrier
from phase import SPLIT, at_least, non_double, positions
from observable17 import build
from conditional import evaluate_packet
from native_null import replay_native
from sentinels import candidates, encoded, expand, register


PREFIX = "W151|offphase|"
DISPLACEMENTS = (0, 2)
MODES = ("alias_only", "nearby")


def protocol():
    text = NOTE.read_text().split("### Follow-up G", 1)[1].split("### Follow-up G results", 1)[0].split("## Limits", 1)[0]
    return sha256(text.encode()).hexdigest()


def design():
    start, clock = utc(), perf_counter()
    maxmask = (1 << 17) - 1
    chosen = None
    size = 18
    quotas = Counter()
    four = [sum(1 << ((r + i) % 17) for i in range(4)) for r in range(17)]
    counts = [bin(bits).count("1") for bits in range(maxmask + 1)]
    for bits, n in enumerate(counts):
        both = bits & ((bits >> 2) | ((bits << 15) & maxmask))
        if all(counts[both & window] >= 2 for window in four):
            quotas[n] += 1
            if n <= size:
                seen = tuple(r for r in range(17) if bits & 1 << r)
                chosen = seen if n < size else min(chosen, seen)
                size = n
    independently = Counter()
    best = None
    for n in range(size + 1):
        for reserved in combinations(range(17), n):
            group = set(reserved)
            allowed = all(sum((t + i) % 17 in group and (t + i + d) % 17 in group for i in range(4)) >= 2
                          for t in range(17) for d in (0, 2, -2))
            if allowed:
                independently[n] += 1
                best = reserved if best is None else best
    assert independently[size] == quotas[size] and best == chosen
    write(OUT / "offphase_design.json", {"start_utc": start, "end_utc": utc(),
          "elapsed_seconds": perf_counter() - clock, "protocol_sha256": protocol(),
          "designs_tested": 1 << 17, "independent_designs_tested": sum(counts.count(i) for i in range(size + 1)),
          "sentinels": chosen, "size": size, "feasible_by_size": dict(quotas)})
    print(f"Sealed {size} sentinel residues: {chosen}", flush=True)


def shifted(donors, cells):
    moved = []
    for donor in donors:
        reg = donor.registration
        t = reg.receiving_start
        target = t + 2
        if not all(x in cells[reg.body] for x in range(target, target + reg.length)):
            return None
        if t < SPLIT and target + reg.length > SPLIT:
            return None
        moved.append(donor.moved(replace(reg, receiving_start=target)))
    sites = [(s, len(d.glyphs)) for d in moved for s in d.sites]
    for (a, an), (b, bn) in combinations(sites, 2):
        if a.body == b.body and not (a.start + an < b.start or b.start + bn < a.start):
            return None
    return tuple(moved)


def two_layouts(index, proposals, sources, cells):
    rng = random.Random(f"{PREFIX}{index}|donors")
    for _ in range(CAP):
        aligned = choose_donors(True, proposals, sources, rng)
        if not any(any(a == b for a, b in zip(d.glyphs, d.glyphs[2:])) for d in aligned):
            continue
        moved = shifted(aligned, cells)
        if moved is not None:
            return aligned, moved
    raise TimeoutError("Offphase donor registration cap")


def planted(arm, index, donors):
    stem = f"{PREFIX}{index}"
    if arm == "neither":
        return uniform_carrier((), random.Random(stem + "|uniform"))
    rng = random.Random(stem + ("|uniform" if arm == "copy_only" else "|clock"))
    for _ in range(CAP):
        if arm == "copy_only":
            packet = uniform_carrier(donors, rng)
        else:
            packet = overlay(build(CLOCK_ARM[arm], .70, rng), donors)
        if all(map(non_double, packet)):
            return packet
    raise TimeoutError("Offphase donor-edge cap")


class Registry:
    def __init__(self, cells, all_windows, sentinels):
        self.by_phase = defaultdict(list)
        self.sentinel = frozenset(sentinels)
        self.fixed = {(b, t) for b, row in enumerate(cells) for t in row if t % 17 in sentinels}
        for site in all_windows:
            _, t, size = site
            self.by_phase[size, t % 17].append(site)
        self.groups = []
        for (size, origin), first in self.by_phase.items():
            for d in DISPLACEMENTS:
                second = self.by_phase.get((size, (origin + d) % 17))
                if second:
                    offsets = tuple(k for k in range(size) if (origin + k) % 17 in self.sentinel
                                    and (origin + d + k) % 17 in self.sentinel)
                    assert len(offsets) >= 2
                    self.groups.append((first, second, offsets))

    def register(self, packet):
        tracts = set()

        def fingerprint(group, offsets):
            hashed = defaultdict(list)
            for b, t, n in group:
                hashed[tuple(packet[b][t + k] for k in offsets)].append((b, t, n))
            return hashed

        for first, second, offsets in self.groups:
            left = fingerprint(first, offsets)
            if first is second:
                pairs = (pair for group in left.values() for pair in combinations(group, 2))
            else:
                right = fingerprint(second, offsets)
                pairs = (pair for key in left.keys() & right.keys() for pair in product(left[key], right[key]))
            for a, b in pairs:
                if a[0] != b[0] or abs(a[1] - b[1]) > a[2]:
                    tracts.update((a, b))
        return expand(tracts), self.fixed, len(tracts)


def literal_registry(packet, geometry, sentinels, displacements):
    words = defaultdict(list)
    for site in geometry:
        words[site[2], site[1] % 17].append(site)
    matched = set()
    for (length, phase), group in words.items():
        for d in displacements:
            partner = words.get((length, (phase + d) % 17), [])
            candidates = combinations(group, 2) if d == 0 else product(group, partner)
            for first, second in candidates:
                b, a, _ = first
                c, z, _ = second
                if b == c and abs(a - z) <= length:
                    continue
                count = 0
                for i in range(length):
                    if (a + i) % 17 in sentinels and (z + i) % 17 in sentinels:
                        if packet[b][a + i] != packet[c][z + i]:
                            break
                        count += 1
                else:
                    assert count >= 2
                    matched.update((first, second))
    return expand(matched), len(matched)


def generate():
    before, clock = utc(), perf_counter()
    design = json.loads((OUT / "offphase_design.json").read_text())
    assert design["protocol_sha256"] == protocol()
    _, source, _, runs, proposals, _ = context()
    cells = positions(runs)
    written = 0
    with ((BULK / "offphase_packets.jsonl").open("x") as packets,
          (BULK / "offphase_truth.jsonl").open("x") as truth):
        for index in range(KEYS):
            aligned, near = two_layouts(index, proposals, source, cells)
            for offset, donors in ((0, aligned), (2, near)):
                order = list(ARMS)
                random.Random(f"{PREFIX}{index}|{offset}|order").shuffle(order)
                for arm in order:
                    present = donors if arm != "neither" else ()
                    packet = planted(arm, index, present)
                    key = sha256(f"{PREFIX}{index}|{offset}|{arm}".encode()).hexdigest()[:20]
                    bits = encoded({cell for d in present for cell, _ in d.cells()})
                    write_row(packets, {"case": key, "packet": packet, "audit": index < 8})
                    write_row(truth, {"case": key, "index": index, "offset": offset, "arm": arm, "donor_cells": bits})
                    written += 1
    write(OUT / "offphase_generation.json", {"start_utc": before, "end_utc": utc(), "duration": perf_counter() - clock,
          "protocol_sha256": protocol(), "cases": written, "sentinels": design["sentinels"],
          "sha256": {name: digest(BULK / f"offphase_{name}.jsonl") for name in ("packets", "truth")}})
    print(f"Registered {written} offphase cases", flush=True)


def score():
    start, clock = utc(), perf_counter()
    _, _, _, runs, _, _ = context()
    cells = positions(runs)
    all_windows = candidates(cells, None)
    recv = json.loads((OUT / "offphase_generation.json").read_text())
    assert recv["protocol_sha256"] == protocol()
    assert digest(BULK / "offphase_packets.jsonl") == recv["sha256"]["packets"]
    registry = Registry(cells, all_windows, recv["sentinels"])
    native = replay_native()
    complete = 0
    with (BULK / "offphase_predictions.jsonl").open("x") as output:
        for record in rows(BULK / "offphase_packets.jsonl"):
            if complete % (len(ARMS) * 2) == 0 and perf_counter() - clock + recv["duration"] >= 1200:
                break
            key, packet = record["case"], record["packet"]
            masks = {
                "alias_only": register(packet, cells, all_windows, 2),
                "nearby": registry.register(packet),
            }
            result = {}
            for mode, (protected, fixed, registered) in masks.items():
                if record["audit"]:
                    sentinel = tuple(range(0, 17, 2)) if mode == "alias_only" else recv["sentinels"]
                    allowed = (0,) if mode == "alias_only" else DISPLACEMENTS
                    assert (protected, registered) == literal_registry(packet, all_windows, sentinel, allowed)
                    changed = [[glyph if t % 17 in sentinel else 0 for t, glyph in enumerate(body)] for body in packet]
                    rebuilt = register(changed, cells, all_windows, 2) if mode == "alias_only" else registry.register(changed)
                    assert rebuilt == (protected, fixed, registered)
                eligible = tuple(tuple(t for t in row if (b, t) not in fixed and (b, t) not in protected)
                                 for b, row in enumerate(cells))
                try:
                    item = evaluate_packet(packet, eligible, (), f"{PREFIX}{key}|{mode}")
                except TimeoutError as error:
                    item = {"call": None, "unknown": str(error)}
                result[mode] = dict(item, protected=encoded(protected), fixed=encoded(protected | fixed),
                                    registered=registered)
            write_row(output, {"case": key, "tests": result})
            complete += 1
            if complete % 40 == 0:
                print(f"Offphase scoring and replay {complete}/{recv['cases']}", flush=True)
    write(OUT / "offphase_seal.json", {"start_utc": start, "end_utc": utc(), "elapsed_seconds": perf_counter() - clock,
          "scored": complete, "native_replay": native, "script_sha256": digest(Path(__file__)),
          "predictions_sha256": digest(BULK / "offphase_predictions.jsonl")})


def evaluate():
    g = json.loads((OUT / "offphase_generation.json").read_text())
    s = json.loads((OUT / "offphase_seal.json").read_text())
    assert digest(BULK / "offphase_truth.jsonl") == g["sha256"]["truth"]
    assert digest(BULK / "offphase_predictions.jsonl") == s["predictions_sha256"]
    truth = {row["case"]: row for row in rows(BULK / "offphase_truth.jsonl")}
    joined = []
    for observation in rows(BULK / "offphase_predictions.jsonl"):
        actual = dict(truth[observation["case"]])
        sites = int(actual.pop("donor_cells"), 16)
        evidence = {}
        for mode, measured in observation["tests"].items():
            protected = int(measured["protected"], 16)
            assert mode != "nearby" or sites & ~protected == 0
            assert mode != "alias_only" or actual["offset"] != 0 or sites & ~protected == 0
            evidence[mode] = {"call": measured["call"], "unknown": "unknown" in measured,
                              "covered": bin(sites & protected).count("1"), "tract_cells": bin(sites).count("1"),
                              "zero_pairs": measured.get("degenerate", False), "total": measured.get("total_eligible")}
        joined.append(dict(actual, tests=evidence))
    assert len(joined) == s["scored"]
    result = {}
    for offset in DISPLACEMENTS:
        result[offset] = {}
        for mode in MODES:
            summary = {}
            passes = True
            for arm in ARMS:
                group = [r["tests"][mode] for r in joined if r["offset"] == offset and r["arm"] == arm]
                n = Counter(r["call"] for r in group)
                unseen = sum(r["unknown"] for r in group)
                passes &= len(group) == KEYS and not unseen and (
                    n[CLOCK_ARM[arm]] >= 30 if arm in CLOCK_ARM else n[None] >= 37)
                summary[arm] = {"calls": [n[17], n[34], n[None]], "unknown": unseen,
                                "fully_covered": sum(r["covered"] == r["tract_cells"] for r in group),
                                "no_pairs": sum(r["zero_pairs"] for r in group)}
            result[offset][mode] = {"qualified": passes, "summary": summary}
            print(offset, mode, result[offset][mode], flush=True)
    write(OUT / "offphase.json", {"summary": result, "rows": joined})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("design", "generate", "score", "evaluate"))
    {"design": design, "generate": generate, "score": score, "evaluate": evaluate}[parser.parse_args().stage]()


if __name__ == "__main__":
    main()
