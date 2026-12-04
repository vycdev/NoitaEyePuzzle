"""Batched support certificates and checked disjoint matching."""

from array import array
import ctypes
from dataclasses import dataclass, field
from hashlib import file_digest, sha256
from math import comb
import subprocess
import sys
import time

from frames import BULK, SOURCE

U64 = ctypes.c_uint64
INT = ctypes.c_int
WORDS = ctypes.POINTER(U64)
INTS = ctypes.POINTER(INT)
DOUBLE = ctypes.c_double
PATH = ctypes.c_char_p
PTYPES = [INT, INT, INT, WORDS, U64, U64, INT, DOUBLE, WORDS, PATH]


def pin(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


class Entry(ctypes.Structure):
    _fields_ = [("support", U64), ("rank", U64)]


class Native:
    def __init__(self, build=False):
        if sys.byteorder != "little":
            raise ValueError("Support certificate words use little-endian order")
        for stem in ("catalog", "audit", "pairs"):
            binary = BULK / f"{stem}.dylib"
            if build:
                subprocess.run(
                    ["c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror",
                     "-dynamiclib", str(SOURCE / f"{stem}.cpp"), "-o", str(binary)],
                    check=True,
                )
            setattr(self, stem, ctypes.CDLL(str(binary)))
        self.make = self.catalog.catalog_search
        self.make.argtypes = PTYPES
        self.make.restype = INT
        self.check = self.audit.audit_catalog
        self.check.argtypes = [*PTYPES, PATH]
        self.check.restype = INT
        self.pair = self.pairs.join_supports
        self.pair.argtypes = [INT, INT, INT, WORDS, WORDS, INTS, INTS,
                              ctypes.POINTER(Entry), INT, ctypes.POINTER(Entry), INT,
                              DOUBLE, WORDS, INTS]
        self.pair.restype = INT


class Model:
    def __init__(self, times, period):
        self.period = period
        self.labels = sorted(times)
        self.bits = [sum(1 << residue for residue in {t % period for t in times[label]})
                     for label in self.labels]
        self.order = sorted(range(len(times)), key=lambda i: (-self.bits[i].bit_count(), i))
        self.anchors = len(times) - period + 1
        self.native_bits = (U64 * len(times))(*self.bits)
        self.native_order = (INT * len(times))(*self.order)

    def menu(self, rank, cap):
        width = self.bits[self.order[rank]].bit_count()
        return comb(self.period - width, cap - width) if width <= cap else 0

    def params(self, rank, cap):
        later = [self.bits[i] for i in self.order[rank + 1:]]
        return (self.period, len(later), cap, (U64 * len(later))(*later),
                self.bits[self.order[rank]])

    def anchor_label(self, rank):
        return self.labels[self.order[rank]]


@dataclass
class Anchor:
    menu: int
    rank: int
    label: int
    covered: int = 0
    proofs: int = 0
    chunks: int = 0
    survived: int = 0
    nodes: int = 0
    hall_repairs: int = 0
    pin_chain: str = "0" * 64
    replay: list = field(default_factory=list)


def census_chunk(native, primary, independent, cap, row, stem, seconds):
    rank = row.rank
    if row.menu != independent.menu(rank, cap) or primary.order != independent.order:
        raise ValueError("Independent anchor orders or support menus disagree")
    if row.covered >= row.menu:
        return []
    started = time.process_time()
    proof = BULK / f"{stem}.proof"
    output = BULK / f"{stem}.supports"
    stats = (U64 * 5)()
    code = native.make(*primary.params(rank, cap), row.covered, 350000,
                       max(0.001, seconds * 0.63), stats, bytes(proof))
    if code not in (0, -1):
        raise ValueError(f"Native support census failed ({code})")
    verified = (U64 * 3)()
    available = seconds - (time.process_time() - started)
    if available <= 0:
        return []
    audit = native.check(*independent.params(rank, cap), row.covered, int(code == 0),
                         available, verified, bytes(proof), bytes(output))
    if audit == -1:
        return []
    if audit != 0:
        raise ValueError(f"Certificate replay failed ({audit})")
    covered, records, candidates = verified
    if (covered, records, candidates) != (row.covered + stats[1], stats[2], stats[3]):
        raise ValueError("Producer and certificate counts differ")
    supports = array("Q")
    with output.open("rb") as stream:
        supports.frombytes(stream.read())
    if len(supports) != candidates or (code == 0 and covered != row.menu):
        raise ValueError("Missing or incomplete catalog output")
    proof_hash = pin(proof)
    if records:
        row.replay.append([row.covered, covered, records, candidates, proof_hash])
    row.covered = covered
    row.proofs += records
    row.chunks += 1
    row.survived += candidates
    row.nodes += stats[0]
    row.hall_repairs += stats[4]
    if records:
        row.pin_chain = sha256(bytes.fromhex(row.pin_chain) + bytes.fromhex(proof_hash)).hexdigest()
    proof.unlink()
    output.unlink()
    return [(support, rank) for support in supports]


@dataclass
class Catalog:
    primary: Model
    independent: Model
    cap: int
    tag: str
    supports: list = field(default_factory=list)
    index: int = 0
    cpu: float = 0
    attempts: int = 0

    def __post_init__(self):
        self.anchors = [Anchor(self.primary.menu(rank, self.cap), rank,
                               self.primary.anchor_label(rank))
                        for rank in range(self.primary.anchors)]
        self.skip_finished()

    def skip_finished(self):
        while self.index < len(self.anchors):
            row = self.anchors[self.index]
            if row.covered < row.menu:
                break
            self.index += 1

    def complete(self):
        return self.index == len(self.anchors)

    def advance(self, native, seconds):
        started = time.process_time()
        deadline = started + seconds
        before = self.index, self.anchors[self.index].covered
        while not self.complete():
            remaining = deadline - time.process_time()
            if remaining < 0.08:
                break
            row = self.anchors[self.index]
            previous = row.covered
            self.supports.extend(census_chunk(native, self.primary, self.independent, self.cap,
                                              row, self.tag, remaining * 0.95))
            self.skip_finished()
            if row.covered == previous:
                break
        self.cpu += time.process_time() - started
        self.attempts += 1
        return self.complete() or before != (self.index, self.anchors[self.index].covered)


class Join:
    """Visit support pairs in deterministic tile order after both catalogs close."""

    GRID = 96

    def __init__(self):
        self.i = self.j = 0
        self.cursor = 0
        self.counts = [0] * 5
        self.complete = False

    def advance(self, native, left, right, seconds):
        deadline = time.process_time() + seconds
        solution = (INT * (left.primary.period + right.primary.period))()
        while self.i < len(left.supports):
            if deadline - time.process_time() < 0.01:
                break
            slab = left.supports[self.i:self.i + self.GRID]
            stripe = right.supports[self.j:self.j + self.GRID]
            # After a cap, finish a partial row before resuming the full tile.
            row, col = divmod(self.cursor, len(stripe))
            sub_left = slab[row:row + 1] if col else slab[row:]
            sub_right = stripe[col:]
            first = (Entry * len(sub_left))(*(Entry(*entry) for entry in sub_left))
            second = (Entry * len(sub_right))(*(Entry(*entry) for entry in sub_right))
            stats = (U64 * 5)()
            p, q = left.primary, right.primary
            code = native.pair(p.period, q.period, len(p.labels), p.native_bits, q.native_bits,
                               p.native_order, q.native_order,
                               first, len(first), second, len(second),
                               max(0.001, deadline - time.process_time() - 0.003), stats,
                               solution)
            if code not in (0, 1, -1):
                raise ValueError(f"Disjoint completion check failed ({code})")
            if sum(stats[1:]) != stats[0]:
                raise ValueError("Disjoint pair coverage does not reconcile")
            self.counts = [a + b for a, b in zip(self.counts, stats, strict=True)]
            self.cursor += stats[0]
            if code == 1:
                return [p.labels[i] for i in solution]
            if code == -1:
                break
            if self.cursor == len(slab) * len(stripe):
                self.cursor = 0
                self.j += len(stripe)
                if self.j == len(right.supports):
                    self.i += len(slab)
                    self.j = 0
        self.complete = self.i == len(left.supports)
        if self.complete and self.counts[0] != len(left.supports) * len(right.supports):
            raise ValueError("Disjoint tile enumeration skipped pairs")
        return None
