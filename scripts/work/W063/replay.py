"""Replay W063 by positional CSV extraction and two-literal equivalences."""

import csv
import hashlib
import itertools
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
CSV_PATH = ROOT / "data/derived/trigrams.csv"
WINDOWS = (
    (8, "east4", 71, "west4", 74, 26),
    (10, "east4", 60, "east5", 61, 25),
    (14, "west4", 71, "east5", 69, 25),
    (17, "west4", 37, "east5", 36, 25),
)


def extract(chart):
    stored = {}
    with CSV_PATH.open(newline="") as source:
        for row in csv.DictReader(source):
            digits = row["digits_base5"]
            value = int(row["value"])
            assert len(digits) == 3 and value == int(digits, 5)
            key = row["message"], int(row["index"])
            assert key not in stored
            stored[key] = value
    rank = {label: index for index, label in enumerate(chart)}
    packet, rows = [], []
    for _, left, start, right, dest, length in WINDOWS:
        row = tuple((rank[stored[left, start + tick + 1]],
                     rank[stored[right, dest + tick + 1]])
                    for tick in range(length))
        rows.append(row)
        packet.append(tuple(dict.fromkeys(row)))
    return tuple(packet), tuple(rows), hashlib.sha256(CSV_PATH.read_bytes()).hexdigest()


class Equivalences:
    def __init__(self, size):
        self.parent = list(range(size))

    def root(self, literal):
        while literal != self.parent[literal]:
            self.parent[literal] = self.parent[self.parent[literal]]
            literal = self.parent[literal]
        return literal

    def merge(self, left, right):
        self.parent[self.root(left)] = self.root(right)


def group_literals(order, packet, zero, mode):
    relations = Equivalences(2 * order)
    for arrow, bit in zip(packet, mode):
        for x, y in arrow:
            if x == zero:
                continue
            relations.merge(2 * x, 2 * y + bit)
            relations.merge(2 * x + 1, 2 * y + (1 - bit))
    literals = {}
    for label in range(order):
        if label == zero:
            continue
        left, right = relations.root(2 * label), relations.root(2 * label + 1)
        if left == right:
            return None
        roots = tuple(sorted((left, right)))
        sides = literals.setdefault(roots, ([], []))
        sides[left > right].append(label)
    return tuple(literals.values())


def count_and_replay_balance(groups, order, want_witness):
    # Coefficients of prod(t**a + t**b) fit into base 2**order without carries.
    half = order // 2
    polynomial = 1
    for left, right in groups:
        polynomial *= (1 << (order * len(left))) + (1 << (order * len(right)))
    count = (polynomial >> (order * half)) & ((1 << order) - 1)
    side = None
    if count and want_witness:
        # Backtrack through prefix reachability bitsets rather than the count.
        reach = [1]
        for left, right in groups:
            reach.append((reach[-1] << len(left)) | (reach[-1] << len(right)))
        side = set()
        remaining = half
        for (left, right), prefix in zip(reversed(groups), reversed(reach[:-1])):
            possible_left = remaining - len(left)
            chosen = left if possible_left >= 0 and (prefix >> possible_left) & 1 else right
            side.update(chosen)
            remaining -= len(chosen)
        assert remaining == 0
    return count, side


def solve(order, packet, want_witness=False):
    cells = {}
    witnesses = {}
    for zero in range(order):
        blocked = any((x == zero) != (y == zero) for arrow in packet for x, y in arrow)
        for mode in itertools.product((0, 1), repeat=len(packet)):
            key = zero, mode
            if blocked:
                cells[key] = "singleton", 0
                continue
            groups = group_literals(order, packet, zero, mode)
            if groups is None:
                cells[key] = "parity", 0
                continue
            count, side = count_and_replay_balance(groups, order, want_witness)
            cells[key] = ("pass" if count else "balance"), count
            if side is not None:
                assert len(side) == order // 2 and zero not in side
                assert all(x == zero == y or zero not in (x, y)
                           and int((x in side) != (y in side)) == bit
                           for arrow, bit in zip(packet, mode) for x, y in arrow)
                witnesses[key] = sorted(side)
    return cells, witnesses


def brute_namings(order, packet):
    """Enumerate all oriented balanced namings and the modes they admit."""
    counts = {}
    for zero in range(order):
        nonzero = [x for x in range(order) if x != zero]
        for subset in itertools.combinations(nonzero, order // 2):
            side = set(subset)
            options = []
            for arrow in packet:
                if any((x == zero) != (y == zero) for x, y in arrow):
                    break
                bits = {int((x in side) != (y in side)) for x, y in arrow if x != zero}
                if len(bits) > 1:
                    break
                options.append(tuple(bits) if bits else (0, 1))
            else:
                for mode in itertools.product(*options):
                    key = zero, mode
                    counts[key] = counts.get(key, 0) + 1
    return counts
