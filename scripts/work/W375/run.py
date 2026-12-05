"""Exact shared-capacity branch-and-bound for W375's single clock-reset law."""

from array import array
from collections import defaultdict
import ctypes as C
from functools import lru_cache
from hashlib import file_digest
from itertools import combinations, permutations
import json
import os
from pathlib import Path
import random
from subprocess import check_output, run
import sys
import time

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[2]
RESULTS = ROOT / "results/work/W375"
BULK = ROOT / "generated/work_W375"
WORK = ROOT / "scripts/work"
sys.path.insert(0, str(WORK / "W348"))
sys.path.insert(0, str(WORK / "W348/depth"))

from independent import release_demands
from physical import (
    HOLD, PARTITION, coordinate_replay, demand_inverse, demand_literal, emit,
    hex_digest, read_eyes, require, selector_tape, verify_witness,
)

SEARCH_LIMIT = 2700
REPLAY_LIMIT = 600
PINS = {
    "clock_depth.json": "575698d441aaf7903ca35c395bb3dbf422a3e9140446593cbc1437cee2558a1d",
    "clock_resume.json": "769833c20b43485411a561445b33443e26c2c7d554f7eb876d7450a679abb19d",
}

INT, WORD, PATH, SECONDS = C.c_int, C.c_uint64, C.c_char_p, C.c_double
WORDS, INTS = C.POINTER(WORD), C.POINTER(INT)
BANK_FIELDS = ("nodes", "proof_records", "hall_records", "banks", "explicit_leaves")
JOIN_FIELDS = ("left_banks", "right_banks", "left_groups", "right_groups", "union_group_pairs",
               "union_bank_pairs", "full_group_pairs", "full_bank_pairs", "tree_nodes",
               "winning_left_support", "winning_right_support")


def utc():
    return check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def write(path, value):
    pending = path.with_suffix(".pending")
    pending.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
    pending.replace(path)


def source_pins():
    paths = [SOURCE / item for item in ("run.py", "banks.cpp", "join.cpp")]
    paths += [WORK / item for item in (
        "W315/matching.hpp", "W348/physical.py", "W348/allocation.py", "W348/depth/independent.py",
        "W348/depth/search.py", "W348/depth/resume.py", "W293/framing.py",
    )]
    return {str(path.relative_to(ROOT)): digest(path) for path in paths}


def compile_library():
    run(["c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror", "-dynamiclib",
         str(SOURCE / "banks.cpp"), str(SOURCE / "join.cpp"), "-o", str(BULK / "w375.dylib")],
        check=True, env={**os.environ, "TMPDIR": str(BULK)})


def words(ticks, period):
    return (WORD * len(ticks))(*(sum(1 << r for r in {t % period for t in values})
                                 for _, values in sorted(ticks.items())))


class Native:
    def __init__(self):
        self.lib = C.CDLL(str(BULK / "w375.dylib"))
        self.lib.enumerate_banks.argtypes = [INT, INT, INT, WORDS, PATH, SECONDS, WORDS]
        self.lib.replay_banks.argtypes = [INT, INT, INT, WORDS, PATH, PATH, INT, SECONDS, WORDS]
        self.lib.join_banks.argtypes = [INT, INT, INT, INT, INT, WORDS, WORDS, PATH, PATH,
                                       INT, SECONDS, WORDS, INTS]

    def enumerate(self, ticks, p, cap, proof, seconds):
        stats = (WORD * len(BANK_FIELDS))()
        status = self.lib.enumerate_banks(p, len(ticks), p - cap, words(ticks, p),
                                          bytes(proof), seconds, stats)
        require(status in (0, -1), f"Catalog producer failed ({status}, {p}, {cap})")
        return status, dict(zip(BANK_FIELDS, stats, strict=True))

    def replay(self, ticks, p, cap, proof, out, complete, seconds):
        stats = (WORD * len(BANK_FIELDS))()
        status = self.lib.replay_banks(p, len(ticks), p - cap, words(ticks, p),
                                       bytes(proof), bytes(out), int(complete), seconds, stats)
        return status, dict(zip(BANK_FIELDS, stats, strict=True))

    def join(self, ticks, p, q, caps, paths, audit, seconds):
        stats = (WORD * len(JOIN_FIELDS))()
        matched = (INT * (p + q))()
        status = self.lib.join_banks(p, q, len(ticks), *caps, words(ticks, p), words(ticks, q),
                                     *map(bytes, paths), int(audit), seconds, stats, matched)
        require(status in (0, 1, -1), f"Group join failed ({status}, {p}, {q}, {caps}, {audit})")
        order = [sorted(ticks)[i] for i in matched] if status == 1 else None
        return status, dict(zip(JOIN_FIELDS, stats, strict=True)), order


def bank_rows(path):
    raw = array("Q")
    with path.open("rb") as stream:
        raw.fromfile(stream, path.stat().st_size // 8)
    return [(raw[i], raw[i + 1] | (raw[i + 2] << 64)) for i in range(0, len(raw), 3)]


def literal_domains(ticks, p, support):
    sites = {site for site in range(p) if support & (1 << site)}
    return [{label for label, residues in ticks.items()
             if {(t + origin) % p for t in residues} <= sites} for origin in range(p)]


def graph_possible(domains, labels):
    if not domains:
        return True
    bits = {label: 1 << pos for pos, label in enumerate(labels)}
    rows = tuple(sum(bits[label] for label in row)
                 for row in sorted(domains, key=len))

    @lru_cache(maxsize=None)
    def visit(row, used):
        if row == len(rows):
            return True
        free = rows[row] & ~used
        while free:
            bit = free & -free
            if visit(row + 1, used | bit):
                return True
            free ^= bit
        return False

    return visit(0, 0)


def bank_file(path, banks):
    blob = array("Q")
    for support, eligible in banks:
        blob.extend([support, eligible & ((1 << 64) - 1), eligible >> 64])
    with path.open("wb") as stream:
        blob.tofile(stream)


def catalog_cases(native, seed):
    rng = random.Random(seed)
    proof, banks = BULK / "tiny.proof", BULK / "tiny.banks"
    count, all_orbits, surviving = 0, 0, 0
    for p in range(2, 10):
        for trial in range(3):
            ticks = {label: ({rng.randrange(p) for _ in range(rng.randrange(4))} if trial else set())
                     for label in range(p)}
            for cap in range(p):
                status, produced = native.enumerate(ticks, p, cap, proof, 5)
                require(status == 0, "Tiny catalog capped")
                status, audit = native.replay(ticks, p, cap, proof, banks, True, 5)
                require(status == 0 and {k: v for k, v in produced.items() if k != "nodes"} ==
                        {k: v for k, v in audit.items() if k != "nodes"}, "Tiny independent replay differs")
                orbit_masks = set()
                for sites in combinations(range(p), cap):
                    words_in_orbit = [tuple(int((i + rotate) % p in sites) for i in range(p))
                                      for rotate in range(p)]
                    orbit_masks.add(sum(value << i for i, value in enumerate(min(words_in_orbit))))
                all_orbits += len(orbit_masks)
                expected = []
                for mask in orbit_masks:
                    rows = literal_domains(ticks, p, mask)
                    if set().union(*rows) == set(ticks) and graph_possible(rows, ticks):
                        expected.append((mask, (1 << p) - 1))
                require(sorted(expected) == sorted(bank_rows(banks)), f"Tiny catalog differs at {p}/{cap}")
                count += 1
                surviving += len(expected)
    # Force invalid Hall evidence at a fully unconstrained root, plus remove
    # a real terminal record from a complete certificate.
    ticks = {label: set() for label in range(5)}
    with proof.open("wb") as fh:
        array("Q", [1, 1]).tofile(fh)
    require(native.replay(ticks, 5, 3, proof, banks, True, 5)[0] == -4, "False Hall proof accepted")
    native.enumerate(ticks, 5, 3, proof, 5)
    proof.write_bytes(proof.read_bytes()[:-16])
    require(native.replay(ticks, 5, 3, proof, banks, True, 5)[0] == -3, "Missing proof accepted")
    return {"period_cap_cases": count, "canonical_masks": all_orbits,
            "surviving_banks": surviving, "corrupt_proofs_rejected": 2}


def pair_cases(native, seed):
    rng = random.Random(seed)
    one, two = BULK / "tiny-left.banks", BULK / "tiny-right.banks"
    tested = 0
    for p, q in ((2, 3), (3, 4), (4, 4)):
        labels = list(range(p + q))
        for _ in range(5):
            ticks = {label: {rng.randrange(max(p, q)) for _ in range(rng.randrange(4))}
                     for label in labels}
            costs = set()
            for order in permutations(labels):
                width = lambda cycle: len({(i + t) % len(cycle) for i, label in enumerate(cycle)
                                            for t in ticks[label]})
                costs.add((width(order[:p]), width(order[p:])))
            for a in range(p):
                for b in range(q):
                    for period, cap, path in ((p, a, one), (q, b, two)):
                        proof = BULK / "tiny-pairs.proof"
                        require(native.enumerate(ticks, period, cap, proof, 5)[0] == 0, "Tiny group catalog capped")
                        require(native.replay(ticks, period, cap, proof, path, True, 5)[0] == 0,
                                "Tiny group catalog failed replay")
                    target = int(any(x <= a and y <= b for x, y in costs))
                    for audit in (False, True):
                        status, _, _ = native.join(ticks, p, q, (a, b), (one, two), audit, 5)
                        require(status == target, f"Tiny join differs at {p}+{q}, {a}+{b}")
                    tested += 1
    return tested


def same_union_cases(native, seed):
    """Find a physical demand fixture where equal union masks hide a failing join."""
    rng = random.Random(seed)
    p, q, a, b = 4, 5, 2, 3
    labels = list(range(p + q))
    left_file, right_file = BULK / "same-left.banks", BULK / "same-right.banks"
    for draw in range(500):
        ticks = {label: {rng.randrange(5) for _ in range(rng.randrange(3))} for label in labels}
        groups = [defaultdict(list), defaultdict(list)]
        for period, cap, side in ((p, a, groups[0]), (q, b, groups[1])):
            for coords in combinations(range(period), cap):
                bank = sum(1 << i for i in coords)
                rows = literal_domains(ticks, period, bank)
                if graph_possible(rows, labels):
                    pool = sum(1 << i for i in set().union(*rows))
                    side[pool].append((bank, rows))
        for u, left in groups[0].items():
            for v, right in groups[1].items():
                if (u | v).bit_count() != len(labels):
                    continue
                truth = {graph_possible(ar + br, labels): (am, bm)
                         for am, ar in left for bm, br in right}
                if len(truth) < 2:
                    continue
                for expected, (am, bm) in truth.items():
                    origins = literal_domains(ticks, p, am) + literal_domains(ticks, q, bm)
                    exhaustive = any(all(label in row for label, row in zip(order, origins, strict=True))
                                     for order in permutations(labels))
                    require(exhaustive == expected, "Exhaustive grouped-control oracle differs")
                    bank_file(left_file, [(am, u)])
                    bank_file(right_file, [(bm, v)])
                    for audit in (False, True):
                        state, _, _ = native.join(ticks, p, q, (a, b), (left_file, right_file), audit, 5)
                        require(state == expected, "Union grouping erased exact origin constraints")
                bank_file(left_file, [(mask, u) for mask, _ in left])
                bank_file(right_file, [(mask, v) for mask, _ in right])
                for audit in (False, True):
                    state, stats, _ = native.join(ticks, p, q, (a, b), (left_file, right_file), audit, 5)
                    require(state == 1 and stats["left_groups"] == stats["right_groups"] == 1,
                            "One union group lost its feasible bank pair")
                return {"draw": draw, "demands": {k: sorted(v) for k, v in ticks.items()},
                        "union_masks": [u, v], "opposite_disjoint_cases": {int(k): v for k, v in truth.items()},
                        "group_bank_widths": [len(left), len(right)]}
    raise ValueError("Same-union control fixture not found")


def corrupt_site_case():
    cycles = [[0, 1], [2, 3, 4], [5, 6, 7, 8]]
    tape = (((0, 2, 5, 3), (1, 7, 0), (6,)), ((4, 1, 7), (0, 5)))
    wire = emit(tape, cycles, "clock", 9)
    _, trace, bad = demand_literal(wire, "clock", 9, 10)
    require(not bad and selector_tape(cycles, trace) == tape, "Legal ragged witness differs")
    changed = (((1, *tape[0][0][1:]), *tape[0][1:]), tape[1])
    require(emit(changed, cycles, "clock", 9) != wire, "Corrupted read-site witness accepted")
    return {"events": sum(len(row) for panel in tape for row in panel), "corrupted_site_rejected": True}


def controls():
    start = time.process_time()
    compile_library()
    native = Native()
    receipt = {"seed": 37520261205, "start_utc": utc(),
               "catalog": catalog_cases(native, 37520261205),
               "coupled_thresholds": pair_cases(native, 37520261206),
               "same_union": same_union_cases(native, 37520261207),
               "physical": corrupt_site_case(), "source_pins": source_pins()}
    receipt.update(cpu_seconds=time.process_time() - start, end_utc=utc())
    write(RESULTS / "controls.json", receipt)
    print(json.dumps(receipt), flush=True)


class Optimizer:
    def __init__(self):
        self.native = Native()
        self.start = utc()
        self.wall = time.monotonic()
        self.search_cpu = 0.0
        self.replay_cpu = 0.0
        self.catalogs = {}
        self.joins = {}
        self.incumbents = []
        self.ready = set()
        self.closed = set()
        self.lower, self.upper = 57, 61
        self.wire, cross, self.coordinates = read_eyes()
        self.ticks, self.traces, conflicts = demand_literal(self.wire, "clock", HOLD, 83)
        inverse, second_trace, second_conflicts = demand_inverse(cross, "clock", HOLD, 83)
        self.cross = release_demands(cross, "clock", HOLD, 83)
        require(not conflicts and not second_conflicts and self.traces == second_trace
                and self.ticks == self.cross == inverse, "Three demand routes disagree")
        require(all(any(t % 2 for t in residue) for residue in inverse.values()), "Short-cycle floor fails")
        past = {}
        for name, pin in PINS.items():
            path = ROOT / "results/work/W348" / name
            require(digest(path) == pin, "W348 input receipt changed")
            past[name] = json.loads(path.read_bytes())
        depth, previous = past["clock_depth.json"], past["clock_resume.json"]
        require(depth["marginal_floors"] == {"35": 23, "37": 24}
                and [previous["floor"], previous["upper"]] == [58, 61]
                and [23, 24] in [caps for caps, closed, _, _ in previous["joins"] if closed],
                "Archived certified bounds differ")
        original = previous["improvements"][-1]
        new = self.seal(original["cycle_orders"], 61, "W348 replay")
        for key in ("selector_sha256", "total", "events"):
            require(new[key] == original[key], f"Archived physical receipt changed for {key}")
        require(list(new["sites_by_cycle"]) == original["sites_by_cycle"], "Archived support split changed")

    def seal(self, cycles, cap, source):
        require(tuple(map(len, cycles)) == PARTITION, "Wrong cycle partition")
        found = verify_witness(self.wire, self.traces, cycles, "clock", HOLD, cap)
        tape = selector_tape(cycles, self.traces)
        coordinate_replay(self.coordinates, emit(tape, cycles, "clock", HOLD))
        require(found["total"] >= self.lower, "Witness fell below checked floor")
        if not self.incumbents or found["total"] < self.upper:
            self.upper = found["total"]
            self.incumbents.append(dict(found, source=source))
        return found

    def snapshot(self):
        menu = [(a, total - 10 - a) for total in range(self.lower, self.upper)
                for a in range(23, total - 33)]
        unresolved = [split for split in menu if split not in self.closed]
        status = "EXACT" if self.lower == self.upper else "UNKNOWN"
        return dict(start_utc=self.start, last_utc=utc(), status=status, floor=self.lower,
                    upper=self.upper, unresolved=unresolved, incumbents=self.incumbents,
                    catalog_results=self.catalogs, joint_results=self.joins, input_receipts=PINS,
                    search_cpu_seconds=self.search_cpu, replay_cpu_seconds=self.replay_cpu,
                    wall_seconds=time.monotonic() - self.wall,
                    complete_splits=sorted(self.closed), source_pins=source_pins(),
                    demands_sha256=hex_digest({k: sorted(v) for k, v in self.ticks.items()}))

    def save(self):
        value = self.snapshot()
        write(RESULTS / "decision.json", value)
        return value

    def catalog(self, period, cap):
        key = f"{period}/{cap}"
        if key in self.catalogs:
            return key in self.ready
        proof = BULK / f"p{period}_{cap}.proof"
        output = self.bank_path(period, cap)
        seconds = SEARCH_LIMIT - self.search_cpu - 1
        if seconds < 0.1:
            return False
        start = time.process_time()
        status, counts = self.native.enumerate(self.ticks, period, cap, proof, seconds)
        used = time.process_time() - start
        self.search_cpu += used
        detail = {"producer_status": status, "producer_counts": counts, "search_cpu_seconds": used,
                  "proof_bytes": proof.stat().st_size, "proof_sha256": digest(proof)}
        self.catalogs[key] = detail
        available = REPLAY_LIMIT - self.replay_cpu - 1
        if available > 0.1:
            start = time.process_time()
            audited, replay = self.native.replay(self.cross, period, cap, proof, output, status == 0, available)
            require(audited in (0, -1), f"Catalog independent replay error ({period}, {cap}, {audited})")
            used = time.process_time() - start
            self.replay_cpu += used
            detail.update(replay_cpu_seconds=used, replay_status=audited, replay_counts=replay)
            if audited == 0:
                require(all(counts[field] == replay[field] for field in BANK_FIELDS[1:]),
                        "Independent proof counts disagree")
                detail["bank_sha256"] = digest(output)
                if status == 0:
                    self.ready.add(key)
        print(f"catalog {key}: {json.dumps(detail)}", flush=True)
        self.save()
        return key in self.ready

    @staticmethod
    def bank_path(period, cap):
        return BULK / f"p{period}_{cap}.banks"

    def split(self, a, b):
        left = self.catalog(35, a)
        right = self.catalog(37, b)
        if not (left and right):
            return False
        paths = (self.bank_path(35, a), self.bank_path(37, b))
        allowed = SEARCH_LIMIT - self.search_cpu - 1
        if allowed < 0.1:
            return False
        start = time.process_time()
        status, stats, cycle = self.native.join(self.ticks, 35, 37, (a, b), paths, False, allowed)
        used = time.process_time() - start
        self.search_cpu += used
        detail = {"status": status, "search_counts": stats, "search_cpu_seconds": used}
        self.joins[f"{a}/{b}"] = detail
        if status == 1:
            require(len(set(cycle)) == 72, "Exact origin match reused a label")
            spare = sorted(set(self.ticks) - set(cycle))
            cycles = [spare[i:i + 2] for i in range(0, 10, 2)] + [cycle[:35], cycle[35:]]
            self.seal(cycles, 10 + a + b, f"group match {a}/{b}")
        elif status == 0 and REPLAY_LIMIT - self.replay_cpu > 1:
            start = time.process_time()
            audited, replay, _ = self.native.join(self.cross, 35, 37, (a, b), paths, True,
                                                  REPLAY_LIMIT - self.replay_cpu - 1)
            used = time.process_time() - start
            self.replay_cpu += used
            detail.update(replay_status=audited, replay_counts=replay, replay_cpu_seconds=used)
            if audited == 0:
                require(replay == stats, "Independent group coverage differs")
                self.closed.add((a, b))
            else:
                require(audited == -1, "Independent replay found a missing feasible placement")
        print(f"join {a}/{b}: {json.dumps(detail)}", flush=True)
        self.save()
        return (a, b) in self.closed or status == 1

    def search(self):
        self.save()
        for p, cap in ((35, 22), (37, 23)):
            if not self.catalog(p, cap):
                return
            require(self.catalogs[f"{p}/{cap}"]["replay_counts"]["banks"] == 0,
                    "An inherited marginal floor fell under independent replay")
        while self.lower < self.upper:
            complete = True
            for a in range(23, self.lower - 33):
                b = self.lower - 10 - a
                if not self.split(a, b):
                    complete = False
                if self.lower == self.upper:
                    break
            if complete and self.lower < self.upper:
                self.lower += 1
                self.save()
            else:
                break


def eyes():
    saved = json.loads((RESULTS / "controls.json").read_bytes())
    require(saved["source_pins"] == source_pins(), "Sources changed after controls")
    test = Optimizer()
    test.search()
    receipt = test.save()
    print({k: receipt[k] for k in ("status", "floor", "upper", "search_cpu_seconds",
                                  "replay_cpu_seconds", "wall_seconds", "unresolved")}, flush=True)


if __name__ == "__main__":
    {"controls": controls, "eyes": eyes}[sys.argv[1]]()
