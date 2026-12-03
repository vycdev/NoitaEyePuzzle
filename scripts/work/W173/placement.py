"""Exact local placements and a literal residue-set replay."""

import ctypes as ct
import hashlib
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "results/work/W173"
BULK = ROOT / "generated/work_W173"
W157 = ROOT / "scripts/work/W157"
MENU = ((15, 19), (19, 15))
LENGTHS = (35, 37)
QUAD = ct.c_int * 4
sys.path.insert(0, str(W157))


def load_native():
    lib = ct.CDLL(str(BULK / "offsets.dylib"))
    lib.orbit_new.argtypes = [ct.c_int, ct.c_int, ct.POINTER(ct.c_uint64)]
    lib.orbit_new.restype = ct.c_void_p
    lib.orbit_delete.argtypes = [ct.c_void_p]
    lib.orbit_delete.restype = None
    lib.orbit_pair.argtypes = [ct.c_void_p, ct.c_int, ct.c_int]
    lib.orbit_pair.restype = ct.c_int
    lib.orbit_triple.argtypes = [ct.c_void_p, ct.c_int, ct.c_int, ct.c_int]
    lib.orbit_triple.restype = ct.c_int
    lib.orbit_quartet.argtypes = [ct.c_void_p, QUAD, ct.c_int, QUAD]
    lib.orbit_quartet.restype = ct.c_int
    return lib


class BitOrbit:
    def __init__(self, ticks, length, library):
        if not 4 <= length < 63:
            raise ValueError(f"Unsupported cycle length: {length}")
        self.library = library
        bits = [sum(1 << r for r in {t % length for t in values}) for values in ticks]
        self.handle = library.orbit_new(length, len(bits), (ct.c_uint64 * len(bits))(*bits))
        self.sizes = tuple(value.bit_count() for value in bits)
        self.result = QUAD()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.library.orbit_delete(self.handle)
        self.handle = None

    def pair_min(self, labels):
        return self.library.orbit_pair(self.handle, *sorted(labels))

    def triple_min(self, labels):
        return self.library.orbit_triple(self.handle, *sorted(labels))

    def fits(self, labels, budget):
        count = self.library.orbit_quartet(self.handle, QUAD(*labels), budget, self.result)
        return None if count < 0 else (count, tuple(self.result))


class LiteralOrbit:
    def __init__(self, ticks, length):
        self.length = length
        self.residues = tuple(frozenset(t % length for t in values) for values in ticks)
        self.placed = tuple(
            tuple(frozenset((r + shift) % length for r in values) for shift in range(length))
            for values in self.residues
        )

    def measure(self, labels, origins):
        if len(labels) != len(origins) or len(set(origins)) != len(labels):
            raise ValueError("Placement does not use distinct origins")
        if any(not 0 <= origin < self.length for origin in origins):
            raise ValueError("Placement origin outside the cycle")
        return len(set().union(*(self.placed[x][a] for x, a in zip(labels, origins))))

    def replay(self, labels, budget, proposed):
        if proposed is None:
            if self.exhaust(labels, budget) is not None:
                raise ValueError(f"Literal residue replay found a placement: {labels}")
        else:
            count, origins = proposed
            if origins[0] != 0 or self.measure(labels, origins) != count or count > budget:
                raise ValueError(f"Invalid bitset placement: {labels}, {proposed}")

    def exhaust(self, labels, budget):
        """Independent check, anchoring the last label and using literal sets."""
        a, b, c, d = reversed(labels)
        fixed = self.residues[a]
        second, third, fourth = (self.placed[x] for x in (b, c, d))
        for s in range(1, self.length):
            first_two = fixed | second[s]
            if len(first_two) > budget:
                continue
            for t in range(1, self.length):
                if t == s:
                    continue
                first_three = first_two | third[t]
                if len(first_three) > budget:
                    continue
                for u in range(1, self.length):
                    if u != s and u != t and len(first_three | fourth[u]) <= budget:
                        return (u, t, s, 0)
        return None


def stamp():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, data):
    with path.open("x", encoding="utf-8") as file:
        json.dump(data, file, separators=(",", ":"))
        file.write("\n")


def eye_inputs():
    from audit import Access, csv_times
    import screen

    standard, times, _ = screen.eye_inputs()
    hold, independent, lens = csv_times()
    if (hold, independent, lens) != (66, times, standard["suffix_lengths"]):
        raise ValueError("Independent suffix framing disagrees")
    source = ROOT / "results/work/W157/full_triples.json"
    full = json.loads(source.read_text())
    if (full["lower"], full["upper"]) != (44, 44):
        raise ValueError("Previous triple frontier is not 44")
    rows = full["rows"]
    if [tuple(row["budgets"]) for row in rows] != list(MENU):
        raise ValueError("Unexpected saved ceiling splits")
    instances = []
    for row in rows:
        if row["status"] != "FEASIBLE_PROJECTION":
            raise ValueError("Saved row lacks a verified projection")
        budgets = tuple(row["budgets"])
        groups = [tuple(sorted(group)) for group in row["witness"]]
        pair_triples = Access(times, sorted(times), budgets).witness(groups)
        instances.append((budgets, groups, pair_triples))
    return standard, times, instances


def inspect_membership(native, literal, group, budget, deadline):
    conflicts = []
    digest = hashlib.sha256()
    examined = 0
    max_union = 0
    for chosen in combinations(group, 4):
        examined += 1
        if examined % 128 == 0 and time.process_time() >= deadline:
            raise TimeoutError("placement replay CPU cap")
        proposed = native.fits(chosen, budget)
        literal.replay(chosen, budget, proposed)
        if proposed is None:
            conflicts.append(chosen)
            digest.update(b"\xff" * 4)
        else:
            max_union = max(max_union, proposed[0])
            digest.update(bytes((proposed[0], *proposed[1][1:])))
    return {"quartets": examined, "passing": examined - len(conflicts), "conflicts": conflicts,
            "max_seen_witness_union": max_union, "placement_sha256": digest.hexdigest()}
