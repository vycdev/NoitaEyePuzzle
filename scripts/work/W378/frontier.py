"""Exact enumeration and certificate compression for the six-column frontier."""

from collections import Counter
from itertools import combinations
from random import Random
from time import process_time

from model import RESULTS
from repair_audit import archive_eye, historical
from replay import direct_prefix
from solve import load, store
from split_start import BudgetReached


def as_mask(columns):
    return sum(1 << column for column in columns)


def as_columns(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def minimal_clauses(clauses):
    unique = sorted(set(clauses), key=lambda clause: (bin(clause).count("1"), clause))
    kept = []
    for clause in unique:
        if not any(clause & other == other for other in kept):
            kept.append(clause)
    return kept


def visit_covers(clauses, columns, degree, stop, record):
    """Split disjointly by the first chosen member of an uncovered clause."""
    nodes = 0

    def visit(remaining, allowed, selected, slots):
        nonlocal nodes
        nodes += 1
        if nodes % 128 == 1:
            stop()
        if not remaining:
            for supplement in combinations(tuple(as_columns(allowed)), slots):
                record(tuple(as_columns(selected | as_mask(supplement))))
            return
        if slots == 0:
            return

        available = [(clause & allowed) for clause in remaining]
        if 0 in available:
            return
        available.sort(key=lambda clause: (bin(clause).count("1"), clause))
        packing, union = 0, 0
        for clause in available:
            if clause & union == 0:
                packing += 1
                union |= clause
                if packing > slots:
                    return

        branch = available[0]
        frequency = Counter(column for clause in available for column in as_columns(clause))
        for column in sorted(as_columns(branch), key=lambda column: (-frequency[column], column)):
            bit = 1 << column
            allowed ^= bit
            visit([clause for clause in remaining if clause & bit == 0],
                  allowed, selected | bit, slots - 1)

    visit(clauses, as_mask(columns), 0, degree)
    return nodes


def controls():
    random = Random(378)
    total = 0
    for _ in range(32):
        universe = range(7)
        clauses = minimal_clauses(as_mask(random.sample(universe, random.randrange(1, 5)))
                                  for _ in range(random.randrange(1, 10)))
        for degree in range(len(universe) + 1):
            required = {mask for mask in combinations(universe, degree)
                        if all(as_mask(mask) & clause for clause in clauses)}
            found = []
            visit_covers(clauses, universe, degree, lambda: None, found.append)
            assert len(found) == len(set(found)) and set(found) == required
            total += 1
    return total


def census(entries, eligible, degree, deadline, limit):
    clauses = minimal_clauses(as_mask(entry["support"]) for entry in entries)
    found = []

    def record(mask):
        found.append(mask)
        if len(found) >= limit or process_time() >= deadline:
            raise BudgetReached

    def stop():
        if process_time() >= deadline:
            raise BudgetReached

    capped = False
    try:
        nodes = visit_covers(clauses, eligible, degree, stop, record)
    except BudgetReached:
        nodes, capped = None, True
    assert len(found) == len(set(found))
    return sorted(found), capped, nodes, len(clauses)


def main():
    began = process_time()
    count = controls()
    audit, keys = archive_eye()
    entries, _ = historical(load)
    proof_terms = sum(direct_prefix(audit, entry) for entry in entries)
    frontier, capped, nodes, clauses = census(entries, audit.eligible, 6, began + 45, 50_000)
    assert frontier
    common = set(frontier[0]).intersection(*map(set, frontier[1:]))
    used = set().union(*frontier)
    output = {"controls": count, "frontier_size": len(frontier), "capped": capped,
              "visited_nodes": nodes, "clauses": clauses, "old_terms": proof_terms,
              "common_columns_in_enumerated_masks": sorted(common), "used_columns": sorted(used),
              "cpu_seconds": process_time() - began}
    if not capped:
        assert len(frontier) == len(set(frontier))
    if len(frontier) <= 2000:
        output["masks"] = frontier
    store(RESULTS / "frontier.json", output)
    print({key: value for key, value in output.items() if key != "masks"})


if __name__ == "__main__":
    main()
