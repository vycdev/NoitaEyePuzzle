"""One omitted physical alignment per row, tested without assigning a key."""

from collections import defaultdict
from hashlib import sha256
import itertools
import json
import random
import time

from copy_transport import ORDERS, checked_obstruction, copied_plant, union_check
from model import MENU, OUT, load_atlas
from palette_bound import PALETTES
from run import canonical_eyes, exact_order, no_doubles

SEED = 20261204024671
CAP = 1_000_000


class Exhausted(RuntimeError):
    pass


def same_source_constraints(packet, windows):
    edges = {}
    membership = defaultdict(int)
    by_row = []
    for row, (_, i, a, j, b, length) in enumerate(windows):
        pairs = []
        for offset in range(length):
            pair = tuple(sorted(((i, a + offset), (j, b + offset))))
            ((first, u), (second, v)) = pair
            edges[pair] = packet[first][u], packet[second][v], v - u, pair
            membership[pair] |= 1 << row
            pairs.append(pair)
        by_row.append(pairs)
    return edges, membership, by_row


class Tolerance:
    def __init__(self, packet, windows, order):
        self.edges, self.membership, self.by_row = same_source_constraints(packet, windows)
        self.order = order
        self.nodes = 0

    def test(self, rows):
        selected = sum(1 << row for row in rows)
        edges = [self.edges[key] for key, membership in self.membership.items() if membership & selected]
        failed = set()

        def recurse(active, spent, deleted):
            self.nodes += 1
            if self.nodes > CAP:
                raise Exhausted
            deletion_set = frozenset(deleted)
            if deletion_set in failed:
                return None
            contradiction = checked_obstruction(active, self.order)
            if contradiction is None:
                return sorted(deletion_set)
            for _, _, _, key in contradiction["edges"]:
                charge = selected & self.membership[key]
                if charge & spent:
                    continue
                remaining = [edge for edge in active if edge[-1] != key]
                result = recurse(remaining, spent | charge, (*deleted, key))
                if result is not None:
                    return result
            failed.add(deletion_set)
            return None

        return recurse(edges, 0, ())

    def brute_pair(self, first, second):
        selected = (1 << first) | (1 << second)
        edges = [self.edges[key] for key, membership in self.membership.items() if membership & selected]
        for a in [None, *self.by_row[first]]:
            for b in [None, *self.by_row[second]]:
                if a is not None and b is not None and a != b:
                    if self.membership[a] & self.membership[b] & selected:
                        continue
                if union_check([edge for edge in edges if edge[-1] not in (a, b)], self.order):
                    return True
        return False

    def valid_witness(self, rows, omitted):
        selected = sum(1 << row for row in rows)
        spent = 0
        for key in omitted:
            charge = self.membership[key] & selected
            assert charge and not spent & charge
            spent |= charge
        return union_check([
            self.edges[key] for key, membership in self.membership.items()
            if key not in omitted and membership & selected
        ], self.order)


def changed_p01(packet, row, count):
    label, i, a, j, b, length = row
    assert label == "P01"
    left, right = packet[i], packet[j]
    for choices in itertools.combinations(range(length), count):
        images = [right[b + k] for k in choices]
        if len(set(images)) != count or any(left[a + k] == right[b + k] for k in choices):
            continue
        changed = bytearray(left)
        for k, glyph in zip(choices, images):
            changed[a + k] = glyph
        if no_doubles(changed):
            rows = packet.copy()
            rows[i] = bytes(changed)
            return rows, [(i, a + k) for k in choices]
    raise RuntimeError("Predeclared P01 corruption unavailable")


def controls(rng, windows, order):
    clocks = [clock for clock, rotation, *_ in MENU if rotation == 0 and exact_order(clock.count) == order]
    rows = tuple(range(len(windows)))
    outputs = []
    for case in range(12):
        clock = clocks[case % len(clocks)]
        palette = PALETTES["EN" if case % 2 == 0 else "FI"]
        clean = copied_plant(rng, windows, clock, palette)
        positive, edited = changed_p01(clean, windows[0], 1)
        negative, corrupted = changed_p01(clean, windows[0], 3)
        exact = Tolerance(positive, windows, order)
        witness = exact.test(rows)
        assert witness is not None and exact.valid_witness(rows, witness)
        decoy = Tolerance(negative, windows, order)
        assert decoy.test((0,)) is None
        outputs.append({
            "clock": clock.label, "positive_changed_cells": edited, "negative_changed_cells": corrupted,
            "positive_omissions": witness, "positive_nodes": exact.nodes,
            "negative_nodes": decoy.nodes, "positive_sha": sha256(b"".join(positive)).hexdigest(),
            "negative_sha": sha256(b"".join(negative)).hexdigest(),
        })
    return outputs


def scan_eye(eyes, windows, order):
    tester = Tolerance(eyes, windows, order)
    pairs = {}
    passing = [0] * (len(windows) + 1)
    maximum = {}
    labels = [row[0] for row in windows]
    status = "complete"
    passed_pairs = set()
    tested_larger = 0
    maximum_size = 0

    def grow(selected):
        nonlocal tested_larger, maximum_size
        for index in range(selected[-1] + 1 if selected else 0, len(windows)):
            if not all((i, index) in passed_pairs for i in selected):
                continue
            current = selected + (index,)
            if len(current) == 1:
                result = tester.test(current)
            elif len(current) == 2:
                result = pairs[current]
            else:
                tested_larger += 1
                result = tester.test(current)
            if result is None:
                continue
            assert tester.valid_witness(current, result)
            passing[len(current)] += 1
            label = "+".join(labels[i] for i in current)
            if len(current) > maximum_size:
                maximum_size = len(current)
                maximum.clear()
            if len(current) == maximum_size:
                maximum[label] = result
            grow(current)

    try:
        for i, j in itertools.combinations(range(len(windows)), 2):
            witness = tester.test((i, j))
            assert (witness is not None) == tester.brute_pair(i, j)
            pairs[i, j] = witness
            if witness is not None:
                passed_pairs.add((i, j))
        passing[0] = 1
        grow(())
    except Exhausted:
        status = "UNKNOWN_cap"
    return {
        "status": status, "deduplicated_pair_count": len(tester.edges), "passing_by_size": passing,
        "pair_screened": len(pairs), "larger_subsets_considered": tested_larger,
        "nodes": min(tester.nodes, CAP), "largest_passing_subsets_and_omissions": maximum,
    }


def main():
    start = time.perf_counter()
    rng = random.Random(SEED)
    windows = load_atlas()
    control_results = {order: controls(rng, windows, order) for order in ORDERS}
    eyes, chart, _ = canonical_eyes()
    assert chart == list(range(83))
    values = {order: scan_eye(eyes, windows, order) for order in ORDERS}
    receipt = {
        "seed": SEED, "node_cap": CAP, "controls": control_results, "eye": values,
        "runtime_seconds": time.perf_counter() - start,
    }
    destination = OUT / "copy_tolerance.json"
    destination.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"{destination.name}  {receipt['runtime_seconds']:.3f}s")


if __name__ == "__main__":
    main()
