"""Certify one of the frozen formula's site collisions before building SAT."""

from functools import lru_cache

import bv2128_worker as original
from ctr2129_fast_worker import frozen_evaluate
from ctr2129_native import Closure
from ctr2129_protocol import RANGES, REFUTED
from ctr2129_tree import DEPTH, unpack

REASON = "Two readers in one offset component require the same site"
last_sheet = None


@lru_cache(maxsize=12)
def prefix_tree(openings):
    from mf1956_model import opening_tree

    return opening_tree(openings)


def contradicts(glyphs, pattern):
    from cm1959_model import Contradiction, trie_crib
    from jc1962_model import crib_geometry, crib_sites

    cells, paths, _ = prefix_tree(tuple(bytes(body[:DEPTH]) for body in glyphs))
    try:
        labels = trie_crib(dict(prefixes=unpack(pattern), sites=range(27)), paths)
        boards, _ = crib_geometry(cells, labels, 26)
        _, origin, delta, _ = crib_sites(dict(n=83, reader_count=27, space_site=0), boards)
    except Contradiction:
        # The earlier qualified closure handles these contradictions.
        return False
    # The archived site clauses enforce one position per label, a cyclic
    # offset from its component origin, and at most one label per position.
    # Equal offsets in one component therefore forbid every placement of it.
    return len({(origin[a], delta[a]) for a in origin}) != len(origin)


def evaluate(case, variant):
    global last_sheet
    if case["ciphertext"] is None:
        assert last_sheet is not None
        case["ciphertext"] = last_sheet
    else:
        last_sheet = case["ciphertext"]
    pattern = bytes.fromhex(case["pattern"])
    if case["n"] == 83 and case["reader_count"] == 27:
        glyphs = case["ciphertext"]
        reason = closure.reason(glyphs, pattern)
        if reason is None and contradicts(glyphs, pattern):
            reason = REASON
        if reason is not None:
            return dict(status=REFUTED, reason=reason, ranges={
                f"{lo}-{hi}": dict(status=REFUTED, reason=reason, proof_horizon=None)
                for lo, hi in RANGES[variant]})
    return frozen_evaluate(dict(case, pattern=unpack(pattern)), variant)


if __name__ == "__main__":
    closure = Closure()
    original.evaluate = evaluate
    original.main()
