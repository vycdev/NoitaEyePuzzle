"""Apply exact displaced-site clues to the stock full-text practice formula."""
import ctypes
from pathlib import Path
import sys
from unittest.mock import patch

import cf1583_worker as prefix
from cl1466_engine import load_case
from fm1577_common import read, write
from fm1577_encoding import build, opening_root
from fm1577_worker import limit_reads
from wf1635_search import move_width


def support(row):
    return tuple(site for site, old in enumerate(row) if site != old)


def clues(rows, letters, ordered=False):
    supports = [[letter, list(support(rows[letter]))] for letter in letters]
    endpoints = [[letter, [[site, rows[letter][site]] for site in sites]]
                 for letter, sites in supports] if ordered else []
    return dict(supports=supports, endpoints=endpoints)


def matches(rows, hint):
    return (all(list(support(rows[letter])) == sites for letter, sites in hint["supports"])
            and all(rows[letter][site] == old
                    for letter, pairs in hint["endpoints"] for site, old in pairs))


def constrained_root(case, hint):
    root = opening_root(case, "W5")
    if root["status"] == "UNSAT" or hint is None:
        return root
    n = case.n
    domains = root["root_domains"]
    supports = dict(hint["supports"])
    endpoints = dict(hint["endpoints"])
    assert len(supports) == len(hint["supports"]) and endpoints.keys() <= supports.keys()
    assert len(endpoints) == len(hint["endpoints"])
    for letter, sites in supports.items():
        assert 0 <= letter < case.a and len(sites) in (0, 2, 3, 4, 5)
        assert sites == sorted(set(sites)) and all(0 <= site < n for site in sites)
        ordered = dict(endpoints[letter]) if letter in endpoints else None
        if ordered is not None:
            assert len(ordered) == len(endpoints[letter]) == len(sites)
            assert set(ordered) == set(ordered.values()) == set(sites)
            assert all(site != old for site, old in ordered.items())
        moved = sum(1 << ((site + 1) % n) for site in sites)
        available = 0
        for site in range(n):
            baseline = 1 << ((site + 1) % n)
            if site not in sites:
                allowed = baseline
            elif ordered is not None:
                allowed = 1 << ((ordered[site] + 1) % n)
            else:
                allowed = moved & ~baseline
            index = letter * n + site
            domains[index] &= allowed
            if not domains[index]:
                return {"status": "UNSAT"}
            available |= domains[index]
        if available != (1 << n) - 1:
            return {"status": "UNSAT"}
    return root


def build_with_clues(solver, case, hint=None):
    return build(solver, case, "W5", constrained_root(case, hint))


def main(output, deadline, packet, clues_path):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads([packet, clues_path, output, output.with_suffix(".json.tmp")])
    data, case = read(packet), load_case(packet)
    hint = read(clues_path) if clues_path else None
    assert not case.names and not case.moves
    assert all(None not in line for line in case.crib)

    def publish(result):
        if result["certificate"] is not None and hint is not None:
            assert matches(result["certificate"]["T"], hint)
        write(output, result)

    with move_width(5), patch.object(prefix, "build",
                                    lambda solver, case, _law: build_with_clues(solver, case, hint)):
        prefix.search("prefix", data, case, deadline=deadline, publish=publish)


if __name__ == "__main__":
    output, stop, packet, hints = sys.argv[1:]
    main(Path(output), float(stop), Path(packet), None if hints == "-" else Path(hints))
