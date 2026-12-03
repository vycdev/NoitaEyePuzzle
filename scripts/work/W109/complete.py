"""Exact completion projection and physical replay for the precision screen."""

from itertools import product
import sys
from time import process_time

from check import difference_audit
from common import ORDER, ROOT

sys.path.insert(0, str(ROOT / "scripts/work/W077"))
from repair import independent_completion, orthomorphism_completion, replays


CLEAN_NODE_LIMIT = 100_000
CLEAN_SOLUTION_LIMIT = 10_000


def verify_key(rows, key):
    assert replays(rows, key)
    assert all(t == (s + key[(b - s) % ORDER]) % ORDER for s, b, t in rows)


def exact_decision(rows, partial, deadline):
    if process_time() >= deadline:
        return "UNKNOWN", None, (0, 0)
    status, key, nodes = orthomorphism_completion(partial, ORDER)
    if status == "SAT":
        verify_key(rows, key)
        return status, key, (nodes, 0)
    if process_time() >= deadline:
        return "UNKNOWN", None, (nodes, 0)
    other, key, reverse_nodes = independent_completion(partial)
    if other == "SAT":
        assert status != "UNSAT"
        verify_key(rows, key)
        return "SAT", key, (nodes, reverse_nodes)
    return ("UNSAT" if status == other == "UNSAT" else "UNKNOWN"), None, (nodes, reverse_nodes)


def set_bits(mask):
    while mask:
        lowbit = mask & -mask
        yield lowbit.bit_length() - 1
        mask ^= lowbit


class ProjectionLimit(Exception):
    """Stop the independent complete enumeration without certifying a domain."""


def free_values(partial):
    used = (set(partial), set(partial.values()), {(y - d) % ORDER for d, y in partial.items()})
    return tuple(set(range(ORDER)) - values for values in used)


def project_full(partial, deadline):
    unused_d, unused_y, unused_z = free_values(partial)
    all_values = (1 << ORDER) - 1
    free_y_bits = sum(1 << y for y in unused_y)
    free_z_bits = sum(1 << z for z in unused_z)
    domains = {d: 1 << y for d, y in partial.items()}
    domains.update(dict.fromkeys(unused_d, 0))
    assigned = {}
    solutions, nodes = 0, 0

    def search(remaining, free_y, free_z):
        nonlocal solutions, nodes
        if nodes >= CLEAN_NODE_LIMIT or solutions >= CLEAN_SOLUTION_LIMIT or process_time() >= deadline:
            raise ProjectionLimit
        nodes += 1
        if not remaining:
            solutions += 1
            for d, y in assigned.items():
                domains[d] |= 1 << y
            return
        best_d, best_size, best_mask = None, ORDER + 1, 0
        reach_y = reach_z = 0
        for d in remaining:
            allowed = free_y & (((free_z << d) | (free_z >> (ORDER - d))) & all_values)
            if not allowed:
                return
            reach_y |= allowed
            reach_z |= ((allowed >> d) | (allowed << (ORDER - d))) & all_values
            size = bin(allowed).count("1")
            if size < best_size:
                best_d, best_size, best_mask = d, size, allowed
        if reach_y != free_y or reach_z != free_z:
            return

        next_rows = tuple(d for d in remaining if d != best_d)
        for y in set_bits(best_mask):
            assigned[best_d] = y
            search(next_rows, free_y ^ (1 << y), free_z ^ (1 << ((y - best_d) % ORDER)))
        assigned.pop(best_d, None)

    try:
        search(tuple(sorted(unused_d)), free_y_bits, free_z_bits)
    except ProjectionLimit:
        return None, solutions, nodes
    return {d: list(set_bits(mask)) for d, mask in domains.items()}, solutions, nodes


def crosscheck_projection(rows, partial, domains, deadline):
    if domains is None:
        return False, 0, 0
    missing, free_y, free_z = free_values(partial)
    tested = unknown = 0
    for d, y in product(sorted(missing), sorted(free_y)):
        if (y - d) % ORDER not in free_z:
            assert y not in domains[d]
            continue
        if process_time() >= deadline:
            return False, tested, unknown
        status, key, _ = orthomorphism_completion({**partial, d: y}, ORDER)
        tested += 1
        if status == "UNKNOWN":
            unknown += 1
        else:
            assert (status == "SAT") == (y in domains[d])
            if status == "SAT":
                assert key[d] == y
                verify_key(rows, key)
    return not unknown, tested, unknown


def project_prefix(rows, deadline):
    partial, report = difference_audit(rows, ORDER)
    assert all(not issue["count"] for issue in report.values())
    domains, solutions, nodes = project_full(partial, deadline)
    verified, tests, capped = crosscheck_projection(rows, partial, domains, deadline)
    if verified:
        assert solutions > 0 and all(domains.values())
    return {
        "known": partial, "complete_domains": domains if verified else None, "solutions_visited": solutions,
        "enumeration_closed": domains is not None, "nodes": nodes, "queries": tests, "capped_queries": capped,
    }
